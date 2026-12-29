#!/usr/bin/env python3
"""真板硬件测试桥：管理台 ⇄ 板端 App 的共享目录文件 IPC。

设计目标（管理台「模拟灶灵 → 真板硬件测试」）：
- 管理台只写命令文件、读状态/截屏，不直接触碰板端显示与主循环；
- 板端主循环低频轮询 inbox（约 0.1s），一次只执行一条命令，避免长队列卡住 UI；
- 截屏由主循环先拷贝离屏画布（毫秒级），再由后台线程编码/落盘，不阻塞触摸与渲染；
- 命令结果、事件日志写共享目录，管理台能实时看到每一步做了什么、结果是什么。

目录布局（位于 data/hw_test/，由 console 与 board app 共用 data 目录）：
  inbox/<id>.json       管理台 → 板端 命令
  results/<id>.json     板端 → 管理台 命令结果
  state.json            板端最新 UI 状态 + 当前屏幕可点按钮（远程控制开启时约 0.4s 刷新；关闭后仅 5s 最小心跳）
  remote.json           远程控制开关（管理台写，板端读；缺省开启，关闭后板端只保留最小心跳）
  screen.json           最近一次截屏元数据
  events.jsonl          追加式调试日志（板端写，管理台读）

调试截屏图片不写数据盘：真板存 /dev/shm（tmpfs 内存盘），管理台按需读取；
进程重启/断电即消失，不占 SD 卡、不留历史图片。
"""
from __future__ import annotations

import hashlib
import json
import os
import tempfile
import threading
import time
import uuid
from pathlib import Path

# 模式切换按钮（管理台固定入口；实际执行由板端直接调用模式切换）
MODE_DEFS = (
    {"id": "patrol", "label": "巡检模式", "target": "tab_patrol"},
    {"id": "recipe", "label": "烹饪模式", "target": "tab_recipe"},
    {"id": "voice", "label": "语音模式", "target": "voice_btn"},
    {"id": "audit", "label": "记录", "target": "tab_audit"},
)
MODE_IDS = tuple(m["id"] for m in MODE_DEFS)

# 顶栏 / 底部菜单固定按钮 → 屏幕实际文案（动态文案在 board_ui 里覆盖）
BUTTON_LABELS = {
    "tab_patrol": "巡检",
    "tab_recipe": "烹饪",
    "voice_btn": "语音",
    "tab_audit": "记录",
    "exit": "退出",
    "omni_stop": "返回",
    "patrol": "自动巡检",
    "patrol_manual": "手动巡检",
    "toggle_mode": "切换在家/离开厨房",
    "ack": "确认在场",
    "audit_prev": "更早",
    "audit_filter": "筛选",
    "audit_next": "较新",
    "recipe_step": "开始教学",
    "recipe_prev": "上一步",
    "recipe_repeat": "重做",
    "recipe_next_dish": "换一道",
    "recipe_edit_pool": "改食材",
    "recipe_confirm": "确认看推荐",
    "recipe_upload_btn": "手机补图",
    "recipe_voice_btn": "随口说",
    "pool_prev": "上页",
    "pool_next": "下页",
}

BUTTON_GROUPS = {
    "tab_patrol": "顶栏",
    "tab_recipe": "顶栏",
    "voice_btn": "顶栏",
    "tab_audit": "顶栏",
    "exit": "顶栏",
    "patrol": "底部菜单",
    "patrol_manual": "底部菜单",
    "toggle_mode": "底部菜单",
    "ack": "底部菜单",
    "omni_stop": "底部菜单",
    "audit_prev": "底部菜单",
    "audit_filter": "底部菜单",
    "audit_next": "底部菜单",
    "recipe_step": "底部菜单",
    "recipe_prev": "底部菜单",
    "recipe_repeat": "底部菜单",
    "recipe_next_dish": "底部菜单",
    "recipe_edit_pool": "底部菜单",
    "recipe_confirm": "底部菜单",
    "recipe_upload_btn": "底部菜单",
    "recipe_voice_btn": "底部菜单",
    "pool_prev": "食材池",
    "pool_next": "食材池",
}

DANGER_BUTTONS = {"exit"}
# 安全边界：这些按钮代表「有人在场 / 解除安全告警」，远程点击必须拦截并记审计，
# 只能由人在板端现场确认——远程操作不得假装“有人在家”。
REMOTE_SAFETY_TARGETS = frozenset({"ack"})
VALID_ACTIONS = ("tap", "mode", "voice_text", "screenshot", "tap_at")

# 远程控制关闭后，板端只保留最小状态心跳（只写几十字节 JSON，不截屏、不刷全量按钮）
REMOTE_HEARTBEAT_SEC = 5.0
REMOTE_FILE = "remote.json"
RC_IDLE_CLOSE_SEC = 5 * 60  # 无操作自动关闭阈值（客户端与服务端共同判断，避免空闲旧页误关别人的操作）
_REMOTE_LOCK = threading.Lock()


class HwTestError(ValueError):
    """参数不合法（管理台 API 返回 400）。"""


def root_dir(data_dir: str | Path) -> Path:
    return Path(data_dir) / "hw_test"


def screen_dir(root: str | Path | None = None) -> Path:
    """调试截屏图片目录（不写数据盘）。

    真板 Linux 优先 /dev/shm（tmpfs，纯内存）；Mac/无 tmpfs 时退回系统临时目录。
    目录名带 root 路径指纹，保证板端 App 与管理台两个进程拿到同一个文件，
    又不会让不同数据目录/测试互相串图。
    """
    override = str(os.environ.get("KITCHEN_HW_SCREEN_DIR") or "").strip()
    if override:
        d = Path(override)
    else:
        key = (hashlib.sha1(str(Path(root).resolve()).encode("utf-8"))
               .hexdigest()[:10]) if root else "default"
        shm = Path("/dev/shm")
        if shm.is_dir() and os.access(str(shm), os.W_OK):
            d = shm / f"zaoling_hw_test_{key}"
        else:
            d = Path(tempfile.gettempdir()) / f"zaoling_hw_test_{key}"
    try:
        d.mkdir(parents=True, exist_ok=True)
    except OSError:
        pass
    return d


def screen_path(root: str | Path | None = None) -> Path:
    """最近一次调试截屏图片路径（真板在 tmpfs 内存盘，不在数据盘）。"""
    return screen_dir(root) / "screen.jpg"


def ensure_layout(root: str | Path) -> Path:
    root = Path(root)
    (root / "inbox").mkdir(parents=True, exist_ok=True)
    (root / "results").mkdir(parents=True, exist_ok=True)
    # 清理旧版本落在数据盘的截屏图片（新版只存内存盘）
    try:
        legacy = root / "screen.jpg"
        if legacy.is_file():
            legacy.unlink()
        for tmp in root.glob(".screen.*.tmp.jpg"):
            try:
                tmp.unlink()
            except OSError:
                pass
    except OSError:
        pass
    return root


def write_json_atomic(path: str | Path, obj: dict | list) -> None:
    """同目录临时文件 + os.replace，读侧永远看到完整 JSON。"""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.{time.time_ns()}.tmp")
    data = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(data)
        f.flush()
        try:
            os.fsync(f.fileno())
        except Exception:  # noqa: BLE001 — sysfs/fat 等可能不支持 fsync
            pass
    os.replace(tmp, path)


def read_json(path: str | Path) -> dict | None:
    try:
        with open(path, "r", encoding="utf-8") as f:
            obj = json.load(f)
        return obj if isinstance(obj, dict) else None
    except Exception:  # noqa: BLE001 — 不存在/半写/坏 JSON 都当没有
        return None


def new_command_id() -> str:
    return f"{time.time_ns()}_{uuid.uuid4().hex[:8]}"


def build_command(payload: dict) -> dict:
    """校验并构造一条命令（不落盘）。invalid 抛 HwTestError。"""
    if not isinstance(payload, dict):
        raise HwTestError("命令内容必须是 JSON 对象")
    action = str(payload.get("action") or "").strip().lower()
    if action not in VALID_ACTIONS:
        raise HwTestError(f"不支持的硬件测试动作：{action or '空'}")
    cmd = {
        "id": str(payload.get("id") or "").strip() or new_command_id(),
        "action": action,
        "ts": time.time(),
        "source": "admin_hw_test",
    }
    if action == "tap":
        target = str(payload.get("target") or "").strip()
        if not target:
            raise HwTestError("缺少要点击的菜单 target")
        if len(target) > 160:
            raise HwTestError("菜单 target 过长")
        cmd["target"] = target
    elif action == "mode":
        mode = str(payload.get("mode") or "").strip().lower()
        if mode not in MODE_IDS:
            raise HwTestError(f"不支持的模式：{mode or '空'}（可选 {', '.join(MODE_IDS)}）")
        cmd["mode"] = mode
        cmd["target"] = next(m["target"] for m in MODE_DEFS if m["id"] == mode)
    elif action == "voice_text":
        text = str(payload.get("text") or "").strip()
        if not text:
            raise HwTestError("请输入要模拟的语音文字")
        if len(text) > 400:
            raise HwTestError("模拟语音文字过长（最多 400 字）")
        cmd["text"] = text
    elif action == "screenshot":
        trigger = str(payload.get("trigger") or "manual").strip().lower()
        if trigger not in ("manual", "timer", "init"):
            trigger = "manual"
        cmd["trigger"] = trigger
    elif action == "tap_at":
        try:
            x = int(round(float(payload.get("x"))))
            y = int(round(float(payload.get("y"))))
        except (TypeError, ValueError):
            raise HwTestError("点击画面坐标无效（需要 x / y 像素坐标）") from None
        if not (0 <= x < 4096 and 0 <= y < 4096):
            raise HwTestError("点击画面坐标超出范围")
        cmd["x"] = x
        cmd["y"] = y
    return cmd


def remote_state(root: str | Path) -> dict:
    """远程控制开关状态。缺省开启（保持旧版/首次部署即用），关闭后板端只发最小心跳。

    last_active_ts 是服务端记录的最后一次“有人操作”时间（手动截屏/点击/语音/切模式/改设置/开关），
    自动定时截屏不算；多客户端时每个页面用它判断是否真的有 5 分钟没人操作。
    """
    obj = read_json(Path(root) / REMOTE_FILE) or {}
    last_active = obj.get("last_active_ts")
    if last_active is None:
        last_active = obj.get("ts") or 0
    try:
        last_active = float(last_active or 0)
    except (TypeError, ValueError):
        last_active = 0.0
    return {
        "enabled": bool(obj.get("enabled", True)),
        "ts": obj.get("ts"),
        "heartbeat_sec": REMOTE_HEARTBEAT_SEC,
        "reason": str(obj.get("reason") or ""),
        "last_active_ts": last_active,
    }


def remote_enabled(root: str | Path) -> bool:
    return bool(remote_state(root)["enabled"])


def set_remote_enabled(root: str | Path, enabled: bool, reason: str = "") -> dict:
    root = ensure_layout(root)
    enabled = bool(enabled)
    now = time.time()
    with _REMOTE_LOCK:
        prev = read_json(root / REMOTE_FILE) or {}
        try:
            last_active = float(prev.get("last_active_ts") or prev.get("ts") or 0)
        except (TypeError, ValueError):
            last_active = 0.0
        obj = {"enabled": enabled, "ts": now,
               "reason": str(reason or "")[:80],
               "last_active_ts": now if enabled else (last_active or now)}
        write_json_atomic(root / REMOTE_FILE, obj)
    return {"enabled": enabled, "ts": obj["ts"],
            "heartbeat_sec": REMOTE_HEARTBEAT_SEC,
            "reason": obj["reason"],
            "last_active_ts": obj["last_active_ts"]}


def touch_remote_activity(root: str | Path, ts: float | None = None) -> float:
    """记录一次操作活跃时间（仅更新 last_active_ts，不改开关/原因）。"""
    root = ensure_layout(root)
    now = float(ts if ts is not None else time.time())
    with _REMOTE_LOCK:
        obj = read_json(root / REMOTE_FILE) or {}
        if not obj:
            obj = {"enabled": True, "ts": now, "reason": ""}
        obj["last_active_ts"] = now
        write_json_atomic(root / REMOTE_FILE, obj)
    return now


def enqueue_command(root: str | Path, payload: dict) -> dict:
    root = ensure_layout(root)
    cmd = build_command(payload)
    name = f"{cmd['ts']:.6f}_{cmd['id']}.json"
    write_json_atomic(root / "inbox" / name, cmd)
    _prune_results(root, keep=80)
    return cmd


def _safe_int_name(name: str) -> str:
    return "".join(ch for ch in str(name) if ch.isalnum() or ch in "_-")[:80]


def take_one_command(root: str | Path) -> dict | None:
    """板端主循环每次调用只取最早一条；读完即删 inbox 文件（运行期队列）。"""
    inbox = Path(root) / "inbox"
    if not inbox.is_dir():
        return None
    try:
        names = sorted(e.name for e in os.scandir(inbox)
                       if e.is_file() and e.name.endswith(".json")
                       and not e.name.startswith("."))
    except OSError:
        return None
    for name in names:
        p = inbox / name
        cmd = read_json(p)
        try:
            p.unlink()
        except OSError:
            pass
        if cmd is None:
            continue
        cmd.setdefault("id", new_command_id())
        return cmd
    return None


def result_path(root: str | Path, cmd_id: str) -> Path:
    return Path(root) / "results" / f"{_safe_int_name(cmd_id)}.json"


def write_result(root: str | Path, cmd_id: str, result: dict) -> None:
    out = {"id": str(cmd_id), "ts": time.time()}
    out.update(result or {})
    write_json_atomic(result_path(root, cmd_id), out)


def read_result(root: str | Path, cmd_id: str) -> dict | None:
    return read_json(result_path(root, cmd_id))


def wait_result(root: str | Path, cmd_id: str, timeout: float = 0.8) -> dict | None:
    deadline = time.time() + max(0.0, float(timeout or 0.0))
    while True:
        res = read_result(root, cmd_id)
        if res is not None:
            return res
        if time.time() >= deadline:
            return None
        time.sleep(0.03)


def wait_screen(root: str | Path, cmd_id: str, timeout: float = 2.5) -> tuple[dict | None, dict | None]:
    """等这次截屏请求完成；返回 (screen_meta, error_result)。"""
    deadline = time.time() + max(0.0, float(timeout or 0.0))
    while True:
        screen = read_json(Path(root) / "screen.json")
        if screen and str(screen.get("req_id") or "") == str(cmd_id):
            return screen, None
        res = read_result(root, cmd_id)
        if res is not None and not res.get("ok"):
            return None, res
        if time.time() >= deadline:
            return None, None
        time.sleep(0.03)


def _prune_results(root: str | Path, keep: int = 80) -> None:
    rdir = Path(root) / "results"
    if not rdir.is_dir():
        return
    try:
        files = sorted((e for e in os.scandir(rdir)
                        if e.is_file() and e.name.endswith(".json")),
                       key=lambda e: e.stat().st_mtime, reverse=True)
    except OSError:
        return
    for e in files[max(1, int(keep)):]:
        try:
            os.unlink(e.path)
        except OSError:
            pass


def append_event(root: str | Path, event: dict, max_bytes: int = 512 * 1024) -> None:
    root = Path(root)
    try:
        root.mkdir(parents=True, exist_ok=True)
        out = {"ts": time.time()}
        out.update(event or {})
        p = root / "events.jsonl"
        line = json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n"
        with open(p, "a", encoding="utf-8") as f:
            f.write(line)
        # 调试日志有界：超过 512KB 只保留最近 200 行，避免长期占板端空间
        try:
            if p.stat().st_size > max_bytes:
                lines = p.read_text(encoding="utf-8", errors="ignore").splitlines()
                p.write_text("\n".join(lines[-200:]) + "\n", encoding="utf-8")
        except OSError:
            pass
    except Exception:  # noqa: BLE001 — 调试日志失败不能影响主流程
        pass


def recent_events(root: str | Path, limit: int = 30) -> list[dict]:
    p = Path(root) / "events.jsonl"
    if not p.is_file():
        return []
    try:
        size = p.stat().st_size
        with open(p, "rb") as f:
            if size > 128 * 1024:
                f.seek(size - 128 * 1024)
                f.readline()  # 丢掉半行
            raw = f.read().decode("utf-8", errors="ignore")
        rows = []
        for line in raw.splitlines()[-max(1, int(limit)):]:
            try:
                obj = json.loads(line)
            except Exception:  # noqa: BLE001
                continue
            if isinstance(obj, dict):
                rows.append(obj)
        return rows
    except Exception:  # noqa: BLE001
        return []


def recent_interaction_events(root: str | Path, limit: int = 30) -> list[dict]:
    """实时交互流：只保留模式/点击/语音/开关/设置/失败原因等交互事件。

    成功截屏每 1.5 秒一条，会把最近 30 条冲掉；这里从最近 240 条里过滤掉
    成功的 screenshot 事件（保留失败原因），仍只返回最近 limit 条。
    """
    limit = max(1, int(limit))
    rows = recent_events(root, max(120, limit * 8))
    keep = [e for e in rows
            if not (e.get("type") == "screenshot" and e.get("ok") is not False)]
    return keep[-limit:]


def mode_id_for_state(page: str, omni_state: str) -> str:
    if omni_state:
        return "voice"
    if page == "audit":
        return "audit"
    if page == "recipe":
        return "recipe"
    return "patrol"


def modes_payload(page: str, omni_state: str, *, omni_available: bool) -> list[dict]:
    active = mode_id_for_state(page, omni_state)
    out = []
    for m in MODE_DEFS:
        item = dict(m)
        item["active"] = m["id"] == active
        if m["id"] == "voice":
            item["available"] = bool(omni_available)
        else:
            item["available"] = True
        out.append(item)
    return out