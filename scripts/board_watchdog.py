#!/usr/bin/env python3
"""灶灵 ZaoLing · 板端 App 看门狗（W6 崩溃自恢复 / 退避 / 清理陈旧 busy 锁）。

背景：
- 板端 `launcher.service` 的 `Restart=no`，`zaoling` App 进程退出后不会自动拉起；
- App 单实例依赖 `/maixapp/modelbest/run/busy` 锁，若进程被 kill -9，锁文件可能残留；
- 本看门狗作为独立 systemd 服务运行，周期检查 App 进程：
  1. 进程存活 → 重置失败计数；
  2. `launcher.service` 非 active → 跳过（尊重 power_bench/维护态，避免抢屏抢相机）；
  3. 连续 `--dead-threshold` 次发现 App 不在 → 先清理 PID 已死的陈旧 busy 锁，
     写 `/tmp/run_app.txt`（launcher 启动时据此立即拉起 zaoling），优先调用
     `maix.app.switch_app('zaoling')` 拉起（不重启 launcher，避免 launcher 的
     VO/AX_POOL 泄漏）；只有 switch_app 无效时才回退到重启 `launcher.service`；
  4. 启动前检查 `/proc/ax_proc/pool`：AX_POOL 接近 64 上限时不再反复拉起，
     进入 media_fault 冷却，避免耗尽后 App/SSH/8770 一起卡死；
  5. 连续失败按 `--backoff-base` 指数退避，上限 `--backoff-max`；成功后清零；
  6. 状态写入 JSON，事件写 JSONL，便于 soak/评审复算。

用法（板端 systemd）：
  python3 scripts/board_watchdog.py --loop --interval 15 \
      --out /maixapp/zaoling/data/board_watchdog.json \
      --event-log /maixapp/zaoling/data/board_watchdog.jsonl
一次检查（部署验收）：
  python3 scripts/board_watchdog.py --once
注意：默认用 `systemctl is-active launcher.service` 识别维护态；本脚本不操作相机/音频/UI。
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BUSY_LOCK = "/maixapp/modelbest/run/busy"
DEFAULT_APP_ID = "zaoling"
DEFAULT_APP_ENTRY = "/maixapp/apps/zaoling/main.py"
DEFAULT_RUN_APP_FILE = "/tmp/run_app.txt"
DEFAULT_MEDIA_LOG = "/maixapp/tmp/last_run.log"


def media_init_fault_recent(log_path: Path | str = DEFAULT_MEDIA_LOG,
                            window_sec: float = 120.0) -> bool:
    """最近一轮日志是否以媒体初始化失败告终（VO/VI/AudioIn）。

    这种失败通常是 AX_POOL 已耗尽；继续每 5s 重启只会让驱动池泄漏更多
    （实测池 id 从 0 涨到 63、load 5+，最终 SSH/8770 一起卡死）。
    """
    try:
        p = Path(log_path)
        st = p.stat()
        if time.time() - st.st_mtime > window_sec:
            return False
        with p.open("rb") as f:
            f.seek(max(0, st.st_size - 16000))
            tail = f.read().decode("utf-8", "replace")
        return ("VO init failed" in tail
                or "AX_VIN_SetPoolAttr fail" in tail
                or "initializing AudioIn failed" in tail)
    except Exception:  # noqa: BLE001
        return False


DEFAULT_AX_POOL_PROC = "/proc/ax_proc/pool"
DEFAULT_POOL_PRESSURE_THRESHOLD = 48  # 正常常驻约 17 个；64 为驱动上限


def ax_pool_usage(pool_proc: Path | str = DEFAULT_AX_POOL_PROC) -> dict:
    """解析 `/proc/ax_proc/pool`，返回当前已占用的 AX_POOL id 列表与数量。

    历史故障：kill -9 或反复重启 launcher 时，旧进程创建的 VO/VI pool 不会
    被释放，PoolId 从 0 一路涨到 63；新进程再 init 就报 `PrivPoolInit fail`
    / `AX_POOL_CreatePool failed` / `VO init failed`。看门狗在拉起前先看这个
    指标，接近阈值时停止重启，保留 SSH/8770 可用并提示人工断电。
    """
    try:
        text = Path(pool_proc).read_text(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        return {"used": None, "ids": [], "max_id": None, "error": "unreadable"}
    ids: list[int] = []
    expect_counts = False
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("PoolId"):
            expect_counts = True
            continue
        if not expect_counts or not line:
            continue
        expect_counts = False
        parts = line.split()
        if parts and parts[0].isdigit():
            ids.append(int(parts[0]))
    ids = sorted(set(ids))
    return {"used": len(ids), "ids": ids, "max_id": (ids[-1] if ids else None)}


def pool_pressure_reached(usage: dict | None, threshold: int) -> bool:
    try:
        used = (usage or {}).get("used")
        return used is not None and int(used) >= max(1, int(threshold))
    except Exception:  # noqa: BLE001
        return False


DEFAULT_MEM_CMM = "/proc/ax_proc/mem_cmm_info"
DEFAULT_AX_SYS_LIB = "/opt/lib/libax_sys.so"


def reclaim_orphan_ax_pools(*, proc_root: Path = Path("/proc"),
                            mem_info: Path | str = DEFAULT_MEM_CMM,
                            lib_path: Path | str = DEFAULT_AX_SYS_LIB) -> dict:
    """回收已退出进程遗留的 AX_POOL（无需断电重启）。

    真板实测：App/launcher 强退后 `/proc/ax_proc/mem_cmm_info` 会保留
    `python3_<pid>_pool_<id>` / `launcher_<pid>_pool_<id>`；Owner PID 已不存在
    时可从独立进程调用 `AX_POOL_DestroyPool(id)` 回收（部分被 VO/USER 引用
    仍占用的池会返回 0x800B0111，保留不破坏）。这是防止 PoolId 涨到 64
    导致 `PrivPoolInit fail` / `VO init failed` 的兜底；正常退出路径由
    `KitchenUI.close()` 同进程回收，不再产生新的孤儿池。
    """
    import ctypes
    import re
    p = Path(mem_info)
    if not p.exists():
        return {"freed": [], "failed": [], "orphans": [], "supported": False}
    try:
        txt = p.read_text(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        return {"freed": [], "failed": [], "orphans": [], "supported": False}
    orphans = sorted({
        (int(m.group(2)), int(m.group(1)))  # (pool_id, owner_pid)
        for m in re.finditer(r'name="(?:python3|launcher)_(\d+)_pool_(\d+)"', txt)
        if not (Path(proc_root) / m.group(1)).exists()
    })
    if not orphans:
        return {"freed": [], "failed": [], "orphans": [], "supported": True}
    try:
        lib = ctypes.CDLL(str(lib_path))
        sys_init = getattr(lib, "AX_SYS_Init", None)
        pool_init = getattr(lib, "AX_POOL_Init", None)
        for fn in (sys_init, pool_init):
            if fn is not None:
                fn.argtypes = []
                fn.restype = ctypes.c_int
                fn()
        destroy = lib.AX_POOL_DestroyPool
        destroy.argtypes = [ctypes.c_int]
        destroy.restype = ctypes.c_int
    except Exception:  # noqa: BLE001
        return {"freed": [], "failed": [], "orphans": orphans, "supported": False}
    freed: list[int] = []
    failed: list[int] = []
    for pool_id, _owner in orphans:
        try:
            (freed if destroy(pool_id) == 0 else failed).append(pool_id)
        except Exception:  # noqa: BLE001
            failed.append(pool_id)
    return {"freed": freed, "failed": failed, "orphans": orphans, "supported": True}


DEFAULT_APP_POOL_DIR = "/maixapp/zaoling/data/app_owned_pools"


def _live_pool_ids(pool_proc: Path | str = DEFAULT_AX_POOL_PROC) -> set[int]:
    try:
        text = Path(pool_proc).read_text(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        return set()
    out = set()
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.strip().startswith("PoolId") and i + 1 < len(lines):
            parts = lines[i + 1].split()
            if parts and parts[0].isdigit():
                out.add(int(parts[0]))
    return out


def reclaim_app_owned_pools(*, pool_dir: Path | str = DEFAULT_APP_POOL_DIR,
                            proc_root: Path = Path("/proc"),
                            lib_path: Path | str = DEFAULT_AX_SYS_LIB,
                            pool_proc: Path | str = DEFAULT_AX_POOL_PROC) -> dict:
    """回收已退出 App 自己登记过的 AX_POOL（覆盖 SIGKILL/崩溃场景）。

    板端 App 启动时记录基线 pool ids，运行中把「当前 ids - 基线」写入
    `data/app_owned_pools/<pid>.json`（包含 libmaix 分配的无名相机池）。
    App 被 kill -9 时同进程 UI.close 来不及跑；看门狗发现对应 pid 不存在后，
    按登记表用 AX_POOL_DestroyPool 回收剩余池并删除登记文件。
    安全约束：只回收仍存活且不属于任何存活 App 登记表的 pool id，避免
    pool id 被新 App 复用后误杀；正常退出时 App 会自行删除登记文件。
    """
    import ctypes
    import json
    d = Path(pool_dir)
    if not d.is_dir():
        return {"freed": [], "failed": [], "files": [], "supported": False}
    files = sorted(d.glob("*.json"))
    if not files:
        return {"freed": [], "failed": [], "files": [], "supported": True}
    records = []
    live_owned: set[int] = set()
    for f in files:
        try:
            obj = json.loads(f.read_text(encoding="utf-8"))
            pid = int(obj.get("pid"))
            ids = {int(x) for x in (obj.get("ids") or [])}
        except Exception:  # noqa: BLE001
            continue
        alive = (Path(proc_root) / str(pid)).exists()
        records.append((f, pid, ids, alive))
        if alive:
            live_owned |= ids
    lib = None
    freed: list[int] = []
    failed: list[int] = []
    live_pool_ids = _live_pool_ids(pool_proc)
    for f, pid, ids, alive in records:
        if alive:
            continue
        if lib is None:
            try:
                lib = ctypes.CDLL(str(lib_path))
                for name in ("AX_SYS_Init", "AX_POOL_Init"):
                    fn = getattr(lib, name, None)
                    if fn is not None:
                        fn.argtypes = []
                        fn.restype = ctypes.c_int
                        fn()
                destroy = lib.AX_POOL_DestroyPool
                destroy.argtypes = [ctypes.c_int]
                destroy.restype = ctypes.c_int
                lib._zl_destroy = destroy  # type: ignore[attr-defined]
            except Exception:  # noqa: BLE001
                return {"freed": freed, "failed": failed, "files": [],
                        "supported": False}
        destroy = lib._zl_destroy  # type: ignore[attr-defined]
        bad = []
        for pool_id in sorted(ids):
            if pool_id not in live_pool_ids or pool_id in live_owned:
                continue
            try:
                if destroy(pool_id) == 0:
                    freed.append(pool_id)
                    live_pool_ids.discard(pool_id)
                else:
                    bad.append(pool_id)
            except Exception:  # noqa: BLE001
                bad.append(pool_id)
        failed.extend(bad)
        # 只尝试一次：池 id 被销毁后可能被新 App 立刻复用，保留旧登记文件重试
        # 会误杀新 App 刚分配的池。失败项多为仍被 VO 引用的历史池，跳过即可。
        try:
            f.unlink()
        except Exception:  # noqa: BLE001
            pass
    return {"freed": freed, "failed": failed,
            "files": [f.name for f in files], "supported": True}


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        return ""


def find_pids(proc_root: Path, pattern: str) -> list[int]:
    out: list[int] = []
    try:
        entries = list(proc_root.iterdir())
    except Exception:  # noqa: BLE001
        return out
    pat = str(pattern).strip().strip("/")
    for ent in entries:
        if not ent.name.isdigit():
            continue
        try:
            raw = (ent / "cmdline").read_bytes()
        except Exception:  # noqa: BLE001
            continue
        args = [a.decode("utf-8", "replace").strip()
                for a in raw.split(b"\x00") if a]
        if len(args) < 2:
            continue
        # 只认 python 进程的脚本 argv：避免把 `ssh bash -c "...zaoling/main.py..."`
        # 或 pgrep/deploy/echo 命令误判成 App 进程（真板实测曾让看门狗误以为 App 还在）。
        exe = os.path.basename(args[0]).lower()
        if not ("python" in exe or exe == "env"):
            continue
        if any(a == pat or a.endswith("/" + pat) for a in args[1:]):
            out.append(int(ent.name))
    return sorted(out)


def clean_stale_busy_lock(lock_path: Path, proc_root: Path = Path("/proc")) -> dict:
    """仅当锁文件里 PID 明确且进程不存在时删除；解析不了/不明确不删（安全保守）。"""
    if not lock_path.exists():
        return {"stale": False, "removed": False, "pid": None}
    raw = _read(lock_path).strip()
    digits = "".join(ch if ch.isdigit() else " " for ch in raw).split()
    pid = int(digits[0]) if digits else None
    if pid is None or pid <= 1:
        return {"stale": False, "removed": False, "pid": pid, "reason": "unparsable_pid"}
    if (proc_root / str(pid)).exists():
        return {"stale": False, "removed": False, "pid": pid, "reason": "pid_alive"}
    try:
        lock_path.unlink()
        return {"stale": True, "removed": True, "pid": pid, "reason": "pid_dead"}
    except Exception as e:  # noqa: BLE001
        return {"stale": True, "removed": False, "pid": pid,
                "reason": f"unlink_failed:{type(e).__name__}"}


def _systemctl_active(service: str) -> bool:
    try:
        r = subprocess.run(["systemctl", "is-active", "--quiet", service],
                           timeout=5)
        return r.returncode == 0
    except Exception:  # noqa: BLE001
        # 非 systemd 环境：不阻止检查
        return True

def read_uptime_sec(path: str | Path = "/proc/uptime") -> float:
    """系统启动时长（秒）；非板端/不可读时返回大值，不触发启动宽限。"""
    try:
        return float(Path(path).read_text(encoding="utf-8").split()[0])
    except Exception:  # noqa: BLE001
        return 1e9


BOARD_LD_LIBRARY_PATH = "/usr/local/lib:/usr/lib:/opt/lib:/opt/usr/lib:/soc/lib"


def _board_env() -> dict:
    """systemd 服务默认没有登录 shell 的 LD_LIBRARY_PATH；maix 包依赖
    /usr/local/lib/libonnxruntime.so.1。缺它时 `from maix import app` 会 ImportError。"""
    env = os.environ.copy()
    cur = env.get("LD_LIBRARY_PATH", "")
    parts = [x for x in cur.split(":") if x]
    for x in BOARD_LD_LIBRARY_PATH.split(":"):
        if x not in parts:
            parts.insert(0, x)
    env["LD_LIBRARY_PATH"] = ":".join(parts)
    path = env.get("PATH", "")
    for x in ("/usr/local/sbin", "/usr/local/bin", "/usr/sbin", "/usr/bin", "/sbin", "/bin"):
        if x not in path.split(":"):
            path = (path + ":" + x) if path else x
    env["PATH"] = path
    return env


def write_run_app(path: Path = Path(DEFAULT_RUN_APP_FILE),
                  app_id: str = DEFAULT_APP_ID,
                  entry: str = DEFAULT_APP_ENTRY) -> dict:
    """写 launcher 的 `/tmp/run_app.txt`（三行：入口路径 / app_id / start_param）。
    launcher 启动时读取它并立即拉起 App；实测配合 restart launcher 约 0.7s 恢复。"""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text(f"{entry}\n{app_id}\n\n", encoding="utf-8")
        tmp.replace(path)
        return {"written": True, "path": str(path), "app_id": app_id}
    except Exception as e:  # noqa: BLE001
        return {"written": False, "path": str(path),
                "error": f"{type(e).__name__}: {e}"[:200]}


def _switch_app(app_id: str = DEFAULT_APP_ID) -> dict:
    cmd = [sys.executable, "-c",
           f"from maix import app; app.switch_app({app_id!r})"]
    try:
        r = subprocess.run(cmd, timeout=15, capture_output=True, text=True,
                           env=_board_env())
        return {"rc": r.returncode, "out": (r.stdout or "")[-200:],
                "err": (r.stderr or "")[-200:]}
    except Exception as e:  # noqa: BLE001
        return {"rc": -1, "err": f"{type(e).__name__}: {e}"[:200]}


def _restart_launcher(service: str) -> dict:
    try:
        r = subprocess.run(["systemctl", "restart", service],
                           timeout=20, capture_output=True, text=True)
        return {"rc": r.returncode, "err": (r.stderr or "")[-200:]}
    except Exception as e:  # noqa: BLE001
        return {"rc": -1, "err": f"{type(e).__name__}: {e}"[:200]}


def _wait_app(proc_root: Path, pattern: str, timeout: float, sleep_fn) -> list[int]:
    deadline = time.monotonic() + max(0.0, timeout)
    while True:
        pids = find_pids(proc_root, pattern)
        if pids or time.monotonic() >= deadline:
            return pids
        sleep_fn(0.5)


def default_restart_fn(*, proc_root: Path = Path("/proc"),
                       app_pattern: str = "zaoling/main.py",
                       launcher_service: str = "launcher.service",
                       sleep_fn=time.sleep,
                       run_app_path: Path = Path(DEFAULT_RUN_APP_FILE),
                       run_app_fn=None,
                       restart_launcher_fn=None):
    """App 消失后拉起：靠常驻 `/tmp/run_app.txt` 让 launcher_daemon 直接起 App。

    真板实测：launcher_daemon 在 App 退出时会读 `/tmp/run_app.txt`，文件存在就
    直接 fork/exec `zaoling/main.py`，**不会启动 launcher 桌面 GUI**（也就不再
    每组泄漏 3 个 launcher AX_POOL）。看门狗平时持续重写该文件（App 启动时
    daemon 会删除一次），App 意外退出后 daemon 通常已自动把新 App 拉起；只有
    等不到进程时（例如文件缺失时 daemon 已进入桌面）才回退重启 launcher.service。
    """
    steps = []
    writer = run_app_fn or (lambda: write_run_app(run_app_path))
    steps.append({"method": "prepare_run_app", "result": writer()})
    pids = _wait_app(proc_root, app_pattern, 3.0, sleep_fn)
    if pids:
        return {"ok": True, "method": "run_app_daemon_relaunch", "steps": steps}
    restarter = restart_launcher_fn or _restart_launcher
    steps.append({"method": "restart_launcher_fallback",
                  "result": restarter(launcher_service)})
    pids = _wait_app(proc_root, app_pattern, 8.0, sleep_fn)
    if pids:
        return {"ok": True, "method": "run_app_restart_launcher_fallback",
                "steps": steps}
    steps.append({"method": "write_run_app_retry", "result": writer()})
    pids = _wait_app(proc_root, app_pattern, 3.0, sleep_fn)
    if pids:
        return {"ok": True, "method": "run_app_retry_fallback", "steps": steps}
    return {"ok": False, "method": "failed", "steps": steps}


class Watchdog:
    def __init__(self, *, out_path: Path | None = None, event_log: Path | None = None,
                 app_pattern: str = "zaoling/main.py",
                 proc_root: Path = Path("/proc"),
                 busy_lock: Path = Path(DEFAULT_BUSY_LOCK),
                 launcher_service: str = "launcher.service",
                 dry_run: bool = False, dead_threshold: int = 1,
                 backoff_base: float = 5.0, backoff_max: float = 60.0,
                 app_pids_fn=None, launcher_active_fn=None, restart_fn=None,
                 clean_lock_fn=None, clock=time.time, sleep_fn=time.sleep,
                 check_launcher: bool = True, media_log: str | Path = DEFAULT_MEDIA_LOG,
                 media_fault_fn=None, media_fault_window: float = 120.0,
                 media_fault_cooldown: float = 300.0,
                 pool_status_fn=None,
                 pool_pressure_threshold: int = DEFAULT_POOL_PRESSURE_THRESHOLD,
                 run_app_path: Path | str | None = None,
                 run_app_writer=None,
                 orphan_cleanup_fn=None,
                 cleanup_orphans: bool = True,
                 boot_grace_sec: float = 45.0,
                 uptime_fn=None,
                 app_pool_dir: Path | str | None = None,
                 app_pool_cleanup_fn=None):
        self.out_path = out_path
        self.event_log = event_log
        self.app_pattern = app_pattern
        self.proc_root = proc_root
        self.busy_lock = busy_lock
        self.launcher_service = launcher_service
        self.dry_run = dry_run
        self.dead_threshold = max(1, int(dead_threshold))
        self.backoff_base = max(0.1, float(backoff_base))
        self.backoff_max = max(self.backoff_base, float(backoff_max))
        self.app_pids_fn = app_pids_fn or (lambda: find_pids(self.proc_root, self.app_pattern))
        self.launcher_active_fn = launcher_active_fn or (
            lambda: _systemctl_active(self.launcher_service))
        self.restart_fn = restart_fn or (
            lambda: default_restart_fn(proc_root=self.proc_root,
                                       app_pattern=self.app_pattern,
                                       launcher_service=self.launcher_service,
                                       sleep_fn=self.sleep_fn))
        self.clean_lock_fn = clean_lock_fn or (
            lambda: clean_stale_busy_lock(self.busy_lock, self.proc_root))
        self.clock = clock
        self.sleep_fn = sleep_fn
        self.check_launcher = check_launcher
        self.media_log = media_log
        self.media_fault_window = float(media_fault_window)
        self.media_fault_fn = media_fault_fn or (
            lambda: media_init_fault_recent(self.media_log, self.media_fault_window))
        self.media_fault_cooldown = max(30.0, float(media_fault_cooldown))
        self.media_fault_skips = 0
        self.pool_status_fn = pool_status_fn or ax_pool_usage
        self.pool_pressure_threshold = max(1, int(pool_pressure_threshold))
        self.pool_skips = 0
        self.run_app_path = Path(run_app_path) if run_app_path else None
        self.run_app_writer = run_app_writer or write_run_app
        self.cleanup_orphans = bool(cleanup_orphans)
        self.boot_grace_sec = max(0.0, float(boot_grace_sec))
        self.uptime_fn = uptime_fn or read_uptime_sec
        self.orphan_cleanup_fn = orphan_cleanup_fn or reclaim_orphan_ax_pools
        self.orphan_cleanup: dict = {}
        self.orphan_freed_total = 0
        self.app_pool_dir = Path(app_pool_dir) if app_pool_dir else None
        self.app_pool_cleanup_fn = app_pool_cleanup_fn or reclaim_app_owned_pools
        env_dir = os.environ.get("KITCHEN_APP_POOL_DIR", "")
        if self.app_pool_dir is None and env_dir:
            self.app_pool_dir = Path(env_dir)
        self.started_at = self.clock()
        self.checks = 0
        self.restarts = 0
        self.failures = 0
        self.stale_lock_cleanups = 0
        self.consecutive_dead = 0
        self.backoff_sec = 0.0
        self.next_attempt_ts = 0.0
        self.last_action = "init"
        self.last_check: dict | None = None
        self.history: list[dict] = []

    def snapshot(self) -> dict:
        return {
            "schema": 1,
            "generated_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
            "started_at": self.started_at,
            "updated_at": self.clock(),
            "checks": self.checks,
            "restarts": self.restarts,
            "failures": self.failures,
            "stale_lock_cleanups": self.stale_lock_cleanups,
            "consecutive_dead": self.consecutive_dead,
            "backoff_sec": round(self.backoff_sec, 1),
            "next_attempt_in_sec": max(0.0, round(self.next_attempt_ts - self.clock(), 1)),
            "last_action": self.last_action,
            "media_fault_skips": self.media_fault_skips,
            "pool_skips": self.pool_skips,
            "pool_pressure_threshold": self.pool_pressure_threshold,
            "boot_grace_sec": self.boot_grace_sec,
            "orphan_freed_total": self.orphan_freed_total,
            "orphan_cleanup": self.orphan_cleanup,
            "run_app_path": str(self.run_app_path) if self.run_app_path else None,
            "last_check": self.last_check,
            "restart_history": self.history[-10:],
            "mode": "loop",
            "interval_hint": None,
        }

    def _persist(self, event: dict | None = None) -> None:
        snap = self.snapshot()
        if self.out_path:
            try:
                self.out_path.parent.mkdir(parents=True, exist_ok=True)
                tmp = self.out_path.with_suffix(self.out_path.suffix + ".tmp")
                tmp.write_text(json.dumps(snap, ensure_ascii=False, indent=2),
                               encoding="utf-8")
                tmp.replace(self.out_path)
            except Exception:  # noqa: BLE001
                pass
        if event and self.event_log:
            try:
                if str(ROOT) not in sys.path:
                    sys.path.insert(0, str(ROOT))
                from kitchen import log_health  # noqa: PLC0415
                log_health.append_jsonl(self.event_log, event, chain=False, fsync=True)
            except Exception:  # noqa: BLE001
                pass

    def check_once(self) -> dict:
        ts = float(self.clock())
        self.checks += 1
        if self.run_app_path is not None and not self.run_app_path.exists():
            try:
                self.run_app_writer(self.run_app_path)
            except Exception:  # noqa: BLE001
                pass
        if self.cleanup_orphans:
            try:
                oc = self.orphan_cleanup_fn()
            except Exception as e:  # noqa: BLE001
                oc = {"freed": [], "failed": [], "error": f"{type(e).__name__}: {e}"}
            freed = list(oc.get("freed") or [])
            if freed:
                self.orphan_freed_total += len(freed)
                self.orphan_cleanup = {k: oc.get(k) for k in
                                       ("freed", "failed", "orphans", "supported")}
                self._persist(event={"ts": ts, "event": "cleanup_orphan_pools",
                                     "freed": freed, "failed": oc.get("failed"),
                                     "pool_used": self.pool_status_fn().get("used")})
            elif not self.orphan_cleanup and oc.get("orphans"):
                self.orphan_cleanup = {k: oc.get(k) for k in
                                       ("freed", "failed", "orphans", "supported")}
        if self.app_pool_dir is not None:
            try:
                ac = self.app_pool_cleanup_fn(pool_dir=self.app_pool_dir)
            except Exception as e:  # noqa: BLE001
                ac = {"freed": [], "failed": [], "error": f"{type(e).__name__}: {e}"}
            afreed = list(ac.get("freed") or [])
            if afreed:
                self.orphan_freed_total += len(afreed)
                self.orphan_cleanup = {**(self.orphan_cleanup or {}),
                                       "app_owned_freed": (self.orphan_cleanup.get("app_owned_freed") or []) + afreed}
                self._persist(event={"ts": ts, "event": "cleanup_app_owned_pools",
                                     "freed": afreed, "failed": ac.get("failed"),
                                     "pool_used": self.pool_status_fn().get("used")})
        pids = self.app_pids_fn()
        pool = self.pool_status_fn()
        state = {"ts": ts, "check": self.checks, "app_pids": pids,
                 "ax_pool": pool,
                 "action": "running" if pids else "dead", "restarted": False}
        boot_uptime = self.uptime_fn()
        if not pids and boot_uptime < self.boot_grace_sec:
            # 开机竞态：watchdog 常比 launcher_daemon 先就绪，此时 App 尚未
            # 被拉起；立即 restart 会走 launcher fallback，泄漏 VO/AX_POOL
            # 并让 App 之后每次 render 都 VO init failed。开机宽限内只补
            # run_app.txt（上方已写）并观察，不重启。
            self.last_action = "observe_boot_grace"
            state["action"] = self.last_action
            state["boot_uptime_sec"] = round(boot_uptime, 1)
            self.last_check = state
            self._persist()
            return state
        if pids:
            self.consecutive_dead = 0
            self.backoff_sec = 0.0
            self.next_attempt_ts = 0.0
            self.last_action = "running"
            self.last_check = state
            self._persist()
            return state

        launcher_active = self.launcher_active_fn() if self.check_launcher else True
        state["launcher_active"] = launcher_active
        if not launcher_active:
            # 维护态：power_bench/deploy 有意停掉 launcher，不抢着拉起
            self.consecutive_dead = 0
            self.last_action = "skip_launcher_inactive"
            state["action"] = self.last_action
            self.last_check = state
            self._persist(event={"ts": ts, "event": self.last_action})
            return state

        self.consecutive_dead += 1
        if self.consecutive_dead < self.dead_threshold:
            self.last_action = "observe_dead"
            state["action"] = self.last_action
            self.last_check = state
            self._persist()
            return state
        if self.media_fault_fn():
            # 媒体池耗尽的崩溃循环：不要再拉起 App（每拉一次泄漏一组 AX_POOL，
            # 最终 load 5+、8770/SSH 卡死）。冷却后最多再试一次；根治靠断电重启。
            self.media_fault_skips += 1
            self.next_attempt_ts = ts + self.media_fault_cooldown
            self.last_action = "skip_media_fault"
            state["action"] = self.last_action
            state["retry_in_sec"] = round(self.media_fault_cooldown, 1)
            state["media_fault"] = True
            self.last_check = state
            self._persist(event={"ts": ts, "event": self.last_action,
                                 "retry_in_sec": round(self.media_fault_cooldown, 1)})
            return state
        if pool_pressure_reached(pool, self.pool_pressure_threshold):
            # 历史 kill -9 / launcher 重启遗留 pool 接近 64：继续拉起只会把
            # 最后一个 pool id 也耗掉，导致 SSH/8770 卡死；停止拉起并告警，
            # 等人工断电重启（重启后 watchdog 会立即恢复正常自启）。
            self.pool_skips += 1
            self.media_fault_skips += 1
            self.next_attempt_ts = ts + self.media_fault_cooldown
            self.last_action = "skip_pool_pressure"
            state["action"] = self.last_action
            state["retry_in_sec"] = round(self.media_fault_cooldown, 1)
            state["media_fault"] = True
            state["pool_pressure"] = True
            self.last_check = state
            self._persist(event={"ts": ts, "event": self.last_action,
                                 "pool_used": pool.get("used"),
                                 "pool_max_id": pool.get("max_id"),
                                 "threshold": self.pool_pressure_threshold,
                                 "retry_in_sec": round(self.media_fault_cooldown, 1)})
            return state
        if ts < self.next_attempt_ts:
            self.last_action = "skip_backoff"
            state["action"] = self.last_action
            state["retry_in_sec"] = round(self.next_attempt_ts - ts, 1)
            self.last_check = state
            self._persist()
            return state

        if self.dry_run:
            self.last_action = "would_restart"
            state["action"] = self.last_action
            self.last_check = state
            self._persist()
            return state

        lock = self.clean_lock_fn()
        state["stale_lock"] = lock
        if lock.get("removed"):
            self.stale_lock_cleanups += 1
        try:
            res = self.restart_fn() or {}
        except Exception as e:  # noqa: BLE001
            res = {"ok": False, "method": "exception",
                   "error": f"{type(e).__name__}: {e}"[:200]}
        state["restart_result"] = res
        now_pids = self.app_pids_fn()
        ok = bool(res.get("ok")) and bool(now_pids)
        if not res.get("ok") and now_pids:
            ok = True
        state["app_pids_after"] = now_pids
        state["restarted"] = ok
        if ok:
            self.restarts += 1
            self.consecutive_dead = 0
            self.backoff_sec = 0.0
            self.next_attempt_ts = 0.0
            self.last_action = "restarted"
        else:
            self.failures += 1
            self.backoff_sec = (self.backoff_base if self.backoff_sec <= 0
                                else min(self.backoff_max, self.backoff_sec * 2))
            self.next_attempt_ts = ts + self.backoff_sec
            self.last_action = "restart_failed"
            state["backoff_sec"] = self.backoff_sec
        state["action"] = self.last_action
        rec = {"ts": ts, "action": self.last_action, "ok": ok,
               "method": res.get("method"), "pids_after": now_pids,
               "stale_lock_removed": bool(lock.get("removed")),
               "backoff_sec": self.backoff_sec}
        self.history.append(rec)
        self.last_check = state
        self._persist(event={"event": "watchdog", **rec})
        return state


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="灶灵板端 App 看门狗")
    ap.add_argument("--loop", action="store_true", help="持续运行（systemd 用）")
    ap.add_argument("--once", action="store_true", help="检查一次（默认）")
    ap.add_argument("--interval", type=float, default=15.0)
    ap.add_argument("--max-checks", type=int, default=0)
    ap.add_argument("--out", default=str(ROOT / "data" / "board_watchdog.json"))
    ap.add_argument("--event-log", default=str(ROOT / "data" / "board_watchdog.jsonl"))
    ap.add_argument("--app-pattern", default="zaoling/main.py")
    ap.add_argument("--proc-root", default="/proc")
    ap.add_argument("--busy-lock", default=DEFAULT_BUSY_LOCK)
    ap.add_argument("--launcher-service", default="launcher.service")
    ap.add_argument("--dead-threshold", type=int, default=1)
    ap.add_argument("--boot-grace-sec", type=float, default=45.0,
                    help="开机后 App 尚未来得及拉起时的只观察宽限秒数（防重启 launcher 泄漏 VO/AX_POOL）")
    ap.add_argument("--backoff-base", type=float, default=5.0)
    ap.add_argument("--backoff-max", type=float, default=60.0)
    ap.add_argument("--media-log", default=DEFAULT_MEDIA_LOG)
    ap.add_argument("--pool-pressure-threshold", type=int,
                    default=DEFAULT_POOL_PRESSURE_THRESHOLD)
    ap.add_argument("--no-reclaim-orphans", action="store_true",
                    help="禁用已退出进程遗留 AX_POOL 回收（排障用）")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check-launcher", action="store_true", default=True)
    ap.add_argument("--ignore-launcher-state", action="store_true",
                    help="即使 launcher inactive 也尝试拉起（测试用）")
    args = ap.parse_args(argv)
    wd = Watchdog(out_path=Path(args.out), event_log=Path(args.event_log),
                  app_pattern=args.app_pattern, proc_root=Path(args.proc_root),
                  busy_lock=Path(args.busy_lock), launcher_service=args.launcher_service,
                  dry_run=args.dry_run, dead_threshold=args.dead_threshold,
                  backoff_base=args.backoff_base, backoff_max=args.backoff_max,
                  check_launcher=not args.ignore_launcher_state,
                  media_log=args.media_log,
                  pool_pressure_threshold=args.pool_pressure_threshold,
                  run_app_path=Path(DEFAULT_RUN_APP_FILE),
                  cleanup_orphans=not args.no_reclaim_orphans,
                  boot_grace_sec=args.boot_grace_sec,
                  app_pool_dir=Path(DEFAULT_APP_POOL_DIR))
    stop = {"flag": False}

    def _sig(_s, _f):
        stop["flag"] = True

    try:
        signal.signal(signal.SIGTERM, _sig)
        signal.signal(signal.SIGINT, _sig)
    except Exception:  # noqa: BLE001
        pass
    n = 0
    while not stop["flag"]:
        st = wd.check_once()
        n += 1
        if not args.loop:
            print(json.dumps(st, ensure_ascii=False))
            return 0 if st.get("app_pids") or st.get("restarted") or args.dry_run else 1
        if args.max_checks and n >= args.max_checks:
            break
        remaining = max(0.1, args.interval)
        while remaining > 0 and not stop["flag"]:
            step = min(0.25, remaining)
            time.sleep(step)
            remaining -= step
            # launcher_daemon 启动 App 时会删除一次 run_app.txt；这里持续补回，
            # App 意外退出时 daemon 直接拉新 App，不落入 launcher 桌面（避免泄漏 3 个池）。
            if not args.dry_run and Path("/proc/ax_proc").exists():
                rp = Path(DEFAULT_RUN_APP_FILE)
                if not rp.exists():
                    write_run_app(rp)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())