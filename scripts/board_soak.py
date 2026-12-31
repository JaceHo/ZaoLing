#!/usr/bin/env python3
"""灶灵 ZaoLing · 板端长稳 soak 采样器（W6 成熟度证据）。

监控模式（默认，建议板端与生产 App 同跑）：
  每 interval 秒采样一次：MemAvailable、App 进程 RSS/HWM、CPU 负载、温度、
  磁盘余量、audit/events 日志增长、最近巡检时间（是否停摆）、管理台 8770 健康与延迟、
  App 进程 PID 变化（是否被重启/崩溃）。
  输出：
    - JSONL 明细（--jsonl）
    - 可复算聚合 JSON（--out，每次采样后更新，中断/到时也会收尾）
用法（板端）：
  python3 scripts/board_soak.py --duration 300 --interval 5 \
      --out /maixapp/zaoling/data/board_soak.json \
      --jsonl /maixapp/zaoling/data/board_soak.jsonl
  # 24h 长稳：--duration 86400（或 0 持续到 SIGTERM）
边界：只读采样，不改配置、不发通知、不抢相机/音频；不能替代真实厨房场景评测。
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import platform
import re
import signal
import socket
import statistics
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _read(path: Path, default: str = "") -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        return default


def parse_meminfo(text: str) -> dict:
    vals: dict[str, float] = {}
    for line in text.splitlines():
        m = re.match(r"^(\w+):\s*(\d+)\s*kB", line)
        if m:
            vals[m.group(1)] = float(m.group(2))
    avail = vals.get("MemAvailable")
    if avail is None:
        avail = sum(vals.get(k, 0.0) for k in ("MemFree", "Buffers", "Cached"))
    return {
        "mem_total_mb": round(vals.get("MemTotal", 0.0) / 1024.0, 1),
        "mem_free_mb": round(vals.get("MemFree", 0.0) / 1024.0, 1),
        "mem_avail_mb": round(avail / 1024.0, 1),
    }


def parse_pid_status(text: str) -> dict:
    out: dict[str, int | str] = {}
    for line in text.splitlines():
        if line.startswith("Name:"):
            out["name"] = line.split(":", 1)[1].strip()
            continue
        m = re.match(r"^(VmRSS|VmHWM|VmSize|Threads):\s*(\d+)", line)
        if m:
            out[m.group(1)] = int(m.group(2))
    return {
        "rss_mb": round(out.get("VmRSS", 0) / 1024.0, 1) if "VmRSS" in out else None,
        "hwm_mb": round(out.get("VmHWM", 0) / 1024.0, 1) if "VmHWM" in out else None,
        "threads": int(out.get("Threads", 0)) if "Threads" in out else None,
    }


def find_pids(proc_root: Path, pattern: str,
              exclude_pids: set[int] | None = None) -> list[int]:
    """按命令行匹配板端 App；必须排除 soak 自身/包装 shell/同类采样器。

    历史缺陷：`python3 board_soak.py --app-pattern zaoling/main.py` 的
    命令行本身包含 pattern，find_pids 会把 soak PID 当成 App（甚至比新
    App PID 更小被取为 first），导致 app.rss/restarts 全部失真。
    """
    pids: list[int] = []
    exclude = {os.getpid(), os.getppid()}
    if exclude_pids:
        exclude.update(exclude_pids)
    try:
        entries = list(proc_root.iterdir())
    except Exception:  # noqa: BLE001
        return pids
    for ent in entries:
        if not ent.name.isdigit():
            continue
        pid = int(ent.name)
        if pid in exclude:
            continue
        try:
            cmd = (ent / "cmdline").read_bytes().replace(b"\x00", b" ").decode(
                "utf-8", "replace").strip()
        except Exception:  # noqa: BLE001
            continue
        if not cmd:
            continue
        # soak 自身/外层 shell/wrapper 的命令行会带上 --app-pattern <pattern>
        if "board_soak.py" in cmd or "--app-pattern" in cmd:
            continue
        if pattern in cmd:
            pids.append(pid)
    return sorted(pids)


def read_thermal(thermal_root: Path = Path("/sys/class/thermal")) -> float | None:
    vals: list[float] = []
    try:
        for z in thermal_root.glob("thermal_zone*/temp"):
            try:
                raw = float(z.read_text(encoding="utf-8").strip())
            except Exception:  # noqa: BLE001
                continue
            # 常见 millidegree；极小值按摄氏度处理
            vals.append(raw / 1000.0 if raw > 200 else raw)
    except Exception:  # noqa: BLE001
        pass
    return round(max(vals), 2) if vals else None


def disk_free_mb(path: str | Path) -> float | None:
    try:
        st = os.statvfs(str(path))
        return round(st.f_bavail * st.f_frsize / (1024.0 * 1024.0), 1)
    except Exception:  # noqa: BLE001
        return None


def read_battery(power_root: Path = Path("/sys/class/power_supply")) -> dict:
    """读电量计（如 cw2015-battery）容量/电压，作为无功率计时的 24h 放电代理。"""
    out: dict = {"name": None, "capacity_pct": None,
                 "status": None, "voltage_v": None}
    try:
        for ent in sorted(power_root.iterdir()):
            cap = ent / "capacity"
            if not cap.exists():
                continue
            out["name"] = ent.name
            try:
                out["capacity_pct"] = int(float(cap.read_text().strip()))
            except Exception:  # noqa: BLE001
                pass
            try:
                out["status"] = (ent / "status").read_text().strip()
            except Exception:  # noqa: BLE001
                pass
            try:
                out["voltage_v"] = round(
                    float((ent / "voltage_now").read_text().strip()) / 1e6, 3)
            except Exception:  # noqa: BLE001
                pass
            break
    except Exception:  # noqa: BLE001
        pass
    return out


def _tail_json_lines(path: Path, max_bytes: int = 65536) -> list[dict]:
    try:
        size = path.stat().st_size
        with path.open("rb") as f:
            if size > max_bytes:
                f.seek(size - max_bytes)
                raw = f.read()
                # 丢弃可能半截的首行
                lines = raw.splitlines()[1:]
            else:
                lines = f.read().splitlines()
        out = []
        for ln in lines[-20:]:
            try:
                obj = json.loads(ln.decode("utf-8", "replace"))
                if isinstance(obj, dict):
                    out.append(obj)
            except Exception:  # noqa: BLE001
                continue
        return out
    except Exception:  # noqa: BLE001
        return []


def _blank_ui_state() -> dict:
    return {
        "low_light_sleep": False,
        "last_event": None,
        "cadence_tier": None,
        "cadence_interval": None,
        "cadence_low_light": None,
        "cadence_ts": None,
    }


def _apply_ui_event(state: dict, row: dict) -> None:
    ev = str(row.get("event") or row.get("kind") or "")
    if not ev:
        return
    state["last_event"] = ev
    if ev == "patrol_low_light_enter":
        state["low_light_sleep"] = True
    elif ev == "patrol_low_light_wake":
        state["low_light_sleep"] = False
    elif ev == "patrol_cadence":
        state["cadence_tier"] = row.get("tier")
        try:
            state["cadence_interval"] = (round(float(row.get("interval")), 2)
                                         if row.get("interval") is not None else None)
        except (TypeError, ValueError):
            state["cadence_interval"] = None
        state["cadence_low_light"] = row.get("low_light")
        state["cadence_ts"] = row.get("ts")


def latest_low_light_state(ui_events_path: Path) -> dict:
    """从 ui_events.jsonl 读取低光休眠与最新 patrol_cadence 档位。

    这些事件由 kitchen/board_ui.py 写入 ui_events.jsonl（不是 events.jsonl）；
    同一文件里 live_preview_stats 等高频事件很多，所以不能只看最后 20 行，
    否则几个小时后就会把低光休眠/静态档位误判成正常。
    """
    state = _blank_ui_state()
    try:
        size = ui_events_path.stat().st_size
        with ui_events_path.open("rb") as f:
            if size > UI_EVENTS_TAIL_BYTES:
                f.seek(size - UI_EVENTS_TAIL_BYTES)
                raw = f.read()
                raw = raw.split(b"\n", 1)[1] if b"\n" in raw else raw
            else:
                raw = f.read()
        for ln in raw.splitlines():
            try:
                obj = json.loads(ln.decode("utf-8", "replace"))
            except Exception:  # noqa: BLE001
                continue
            if isinstance(obj, dict):
                _apply_ui_event(state, obj)
    except Exception:  # noqa: BLE001
        pass
    return state


class UiEventTracker:
    """增量读取 ui_events.jsonl，供 24h soak 不重复扫大文件。"""

    def __init__(self, path: Path):
        self.path = Path(path)
        self.offset = 0
        self.state = _blank_ui_state()
        self._bootstrap()

    def _bootstrap(self) -> None:
        try:
            raw = self.path.read_bytes()
        except Exception:  # noqa: BLE001
            raw = b""
        complete, _partial = self._split_complete(raw)
        for ln in complete:
            try:
                obj = json.loads(ln.decode("utf-8", "replace"))
            except Exception:  # noqa: BLE001
                continue
            if isinstance(obj, dict):
                _apply_ui_event(self.state, obj)
        self.offset = len(raw) - len(_partial)

    @staticmethod
    def _split_complete(raw: bytes) -> tuple[list[bytes], bytes]:
        if not raw:
            return [], b""
        if raw.endswith(b"\n"):
            return raw.splitlines(), b""
        idx = raw.rfind(b"\n")
        if idx < 0:
            return [], raw
        return raw[:idx].splitlines(), raw[idx + 1:]

    def poll(self) -> dict:
        try:
            size = self.path.stat().st_size
            if size < self.offset:
                self.state = _blank_ui_state()
                self._bootstrap()
                return dict(self.state)
            if size == self.offset:
                return dict(self.state)
            with self.path.open("rb") as f:
                f.seek(self.offset)
                raw = f.read()
        except Exception:  # noqa: BLE001
            return dict(self.state)
        complete, partial = self._split_complete(raw)
        self.offset += len(raw) - len(partial)
        for ln in complete:
            try:
                obj = json.loads(ln.decode("utf-8", "replace"))
            except Exception:  # noqa: BLE001
                continue
            if isinstance(obj, dict):
                _apply_ui_event(self.state, obj)
        return dict(self.state)


def latest_trace(trace_path: Path) -> dict:
    """读 qa_trace.jsonl 最后一条记录，作为巡检主循环存活信号。

    睡眠静态巡检时，prefilter 命中同帧会跳过写 audit（本轮无新事件），
    但每轮仍写 ui.screen 到 qa_trace.jsonl；因此不能用 audit 年龄判停摆。
    """
    out = {"ts": None, "seq": None, "kind": None, "status": None}
    try:
        size = trace_path.stat().st_size
        with trace_path.open("rb") as f:
            if size > 262144:
                f.seek(size - 262144)
                raw = f.read().split(b"\n", 1)[-1]
            else:
                raw = f.read()
        for ln in reversed(raw.splitlines()):
            try:
                obj = json.loads(ln.decode("utf-8", "replace"))
            except Exception:  # noqa: BLE001
                continue
            if isinstance(obj, dict):
                out.update({
                    "ts": obj.get("ts"),
                    "seq": obj.get("seq"),
                    "kind": obj.get("kind"),
                    "status": obj.get("status"),
                })
                break
    except Exception:  # noqa: BLE001
        pass
    return out


def latest_state(state_path: Path, now: float | None = None) -> dict:
    """读 board_state.json 的更新时间，作为每轮巡检写盘的存活心跳。

    跨轮事件边沿门会抑制无变化轮次的 audit/events 写入，audit 年龄不能单独
    判停摆；但 on_state 每轮都会重写 board_state.json，所以它才是巡检循环心跳。
    """
    out = {"updated_ts": None, "mtime": None, "age_sec": None}
    try:
        st = state_path.stat()
        out["mtime"] = st.st_mtime
        try:
            data = json.loads(state_path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                out["updated_ts"] = data.get("updated_ts")
        except Exception:  # noqa: BLE001
            pass
        candidates = [float(st.st_mtime)]
        if isinstance(out["updated_ts"], (int, float)):
            candidates.append(float(out["updated_ts"]))
        last = max(candidates)
        if now is not None:
            out["age_sec"] = round(max(0.0, float(now) - last), 1)
    except Exception:  # noqa: BLE001
        pass
    return out


def latest_audit(audit_path: Path) -> dict:
    rows = _tail_json_lines(audit_path)
    patrol = [r for r in rows if r.get("kind") == "patrol"]
    last = patrol[-1] if patrol else (rows[-1] if rows else {})
    return {
        "last_audit_ts": last.get("ts"),
        "last_audit_risk": ((last.get("meta") or {}).get("risk")
                            if last.get("kind") == "patrol" else None),
        "last_audit_kind": last.get("kind"),
    }


def http_probe(url: str, timeout: float = 5.0) -> dict:
    if not url:
        return {"ok": None, "status": None, "latency_ms": None}
    t0 = time.monotonic()
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            body = r.read(200000).decode("utf-8", "replace")
            status = int(getattr(r, "status", 200))
        data = {}
        try:
            data = json.loads(body)
        except Exception:  # noqa: BLE001
            pass
        chain = data.get("chain") if isinstance(data, dict) else None
        return {
            "ok": 200 <= status < 300,
            "status": status,
            "latency_ms": round((time.monotonic() - t0) * 1000.0, 1),
            "patrol_rounds": (data.get("patrol_rounds")
                              if isinstance(data, dict) else None),
            "chain_ok": (chain.get("ok")
                         if isinstance(chain, dict) else None),
        }
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "status": None,
                "latency_ms": round((time.monotonic() - t0) * 1000.0, 1),
                "error": f"{type(e).__name__}: {e}"[:120]}


def sample_once(*, proc_root: Path = Path("/proc"),
                thermal_root: Path = Path("/sys/class/thermal"),
                app_pattern: str = "zaoling/main.py",
                audit_path: Path = ROOT / "data" / "audit.jsonl",
                events_path: Path | None = None,
                ui_events_path: Path | None = None,
                ui_state: dict | None = None,
                trace_path: Path | None = None,
                state_path: Path | None = None,
                power_supply_root: Path = Path("/sys/class/power_supply"),
                console_url: str = "",
                now: float | None = None) -> dict:
    ts = float(now if now is not None else time.time())
    mem = parse_meminfo(_read(proc_root / "meminfo"))
    uptime_raw = _read(proc_root / "uptime").split()
    uptime = float(uptime_raw[0]) if uptime_raw else None
    load = os.getloadavg() if hasattr(os, "getloadavg") else (None, None, None)
    pids = find_pids(proc_root, app_pattern)
    pid = pids[0] if pids else None
    app = {"pid": pid, "rss_mb": None, "hwm_mb": None, "threads": None}
    if pid is not None:
        app.update(parse_pid_status(_read(proc_root / str(pid) / "status")))
    audit_meta = latest_audit(audit_path)
    events_path = events_path or audit_path.with_name("events.jsonl")
    ui_events_path = ui_events_path or audit_path.with_name("ui_events.jsonl")
    trace_path = trace_path or audit_path.with_name("qa_trace.jsonl")
    state_path = state_path or audit_path.with_name("board_state.json")
    state_meta = latest_state(state_path, ts)
    if ui_state is None:
        ui_state = latest_low_light_state(ui_events_path)
    low_light = dict(ui_state or {})
    trace_meta = latest_trace(trace_path)
    trace_ts = trace_meta.get("ts")
    trace_age = (round(max(0.0, ts - float(trace_ts)), 1)
                 if isinstance(trace_ts, (int, float)) else None)
    trace_meta["age_sec"] = trace_age
    try:
        audit_bytes = audit_path.stat().st_size
    except Exception:  # noqa: BLE001
        audit_bytes = None
    try:
        events_bytes = events_path.stat().st_size
    except Exception:  # noqa: BLE001
        events_bytes = None
    try:
        ui_events_bytes = ui_events_path.stat().st_size
    except Exception:  # noqa: BLE001
        ui_events_bytes = None
    last_ts = audit_meta.get("last_audit_ts")
    audit_age = round(max(0.0, ts - float(last_ts)), 1) if isinstance(last_ts, (int, float)) else None
    return {
        "ts": round(ts, 3),
        "iso": dt.datetime.fromtimestamp(ts).astimezone().isoformat(timespec="seconds"),
        "uptime_sec": round(uptime, 1) if uptime is not None else None,
        "mem": mem,
        "load": [round(x, 2) if x is not None else None for x in load],
        "thermal_c": read_thermal(thermal_root),
        "disk_free_mb": disk_free_mb(ROOT if (ROOT / "data").exists() else "/"),
        "battery": read_battery(power_supply_root),
        "app": app,
        "audit": {**audit_meta, "age_sec": audit_age,
                  "bytes": audit_bytes, "events_bytes": events_bytes,
                  "ui_events_bytes": ui_events_bytes,
                  **low_light},
        "trace": trace_meta,
        "state": state_meta,
        "console": http_probe(console_url) if console_url else {"ok": None},
    }


def _pctl(xs: list[float], q: float) -> float | None:
    if not xs:
        return None
    ys = sorted(xs)
    if len(ys) == 1:
        return round(ys[0], 2)
    pos = (len(ys) - 1) * q
    lo = int(math.floor(pos))
    hi = min(len(ys) - 1, lo + 1)
    f = pos - lo
    return round(ys[lo] * (1 - f) + ys[hi] * f, 2)


# 新省电逻辑：sleep 下巡检 cadence 可退避到 300s（VLM 窗口 180s），
# 默认 stale 阈值须覆盖 300s cadence + 180s VLM + 抖动余量。
# 600s = 300 + 180 + 120；另对低光休眠与静态/夜间 cadence 做显式豁免。
DEFAULT_STALE_SEC = 600.0
DEFAULT_PATROL_VLM_WINDOW_SEC = 180.0
STALE_CADENCE_MARGIN_SEC = 60.0
UI_EVENTS_TAIL_BYTES = 4 * 1024 * 1024


def _is_backoff_cadence(audit: dict) -> bool:
    """静态/夜间/休眠/低光 cadence：巡检仍按间隔跑，但同帧会跳过写 audit。"""
    tier = str(audit.get("cadence_tier") or "")
    return ("_static" in tier
            or tier in ("sleep", "night", "dark", "night_dark",
                        "low_light", "night_low_light"))


def summarize(samples: list[dict], *, hostkind: str = "unknown",
              host: str | None = None, stale_sec: float = DEFAULT_STALE_SEC,
              mem_floor_mb: float = 50.0) -> dict:
    samples = [s for s in samples if isinstance(s, dict)]
    if not samples:
        return {"schema": 1, "ok": False, "verdict": "NO_DATA", "samples": 0}
    ts = [float(s.get("ts")) for s in samples if isinstance(s.get("ts"), (int, float))]
    avail = [s["mem"]["mem_avail_mb"] for s in samples
             if isinstance(s.get("mem"), dict) and s["mem"].get("mem_avail_mb") is not None]
    rss = [s["app"].get("rss_mb") for s in samples
           if isinstance(s.get("app"), dict) and s["app"].get("rss_mb") is not None]
    hwm = [s["app"].get("hwm_mb") for s in samples
           if isinstance(s.get("app"), dict) and s["app"].get("hwm_mb") is not None]
    thermal = [s.get("thermal_c") for s in samples if s.get("thermal_c") is not None]
    battery_caps = [int(s["battery"]["capacity_pct"]) for s in samples
                    if isinstance(s.get("battery"), dict)
                    and isinstance(s["battery"].get("capacity_pct"), (int, float))]
    battery_status = [s["battery"].get("status") for s in samples
                      if isinstance(s.get("battery"), dict)
                      and s["battery"].get("status")]
    battery_volts = [float(s["battery"]["voltage_v"]) for s in samples
                     if isinstance(s.get("battery"), dict)
                     and isinstance(s["battery"].get("voltage_v"), (int, float))]
    console_lat = [s["console"].get("latency_ms") for s in samples
                   if isinstance(s.get("console"), dict)
                   and s["console"].get("ok") is not None
                   and s["console"].get("latency_ms") is not None]
    app_ok = [bool(s.get("app", {}).get("pid")) for s in samples]
    pids: list[int] = []
    restarts = 0
    stale_samples = 0
    stale_ignored_low_light = 0
    stale_ignored_cadence = 0
    stale_ignored_state = 0
    trace_stale_samples = 0
    console_failures = 0
    for s in samples:
        pid = (s.get("app") or {}).get("pid")
        if pid:
            if pids and pid != pids[-1]:
                restarts += 1
            if not pids or pid != pids[-1]:
                pids.append(pid)
        audit = s.get("audit") or {}
        state_meta = s.get("state") or {}
        state_age = state_meta.get("age_sec")
        state_fresh = (state_age is not None and state_age <= stale_sec)
        age = audit.get("age_sec")
        if age is not None and age > stale_sec:
            if audit.get("low_light_sleep"):
                stale_ignored_low_light += 1
            elif state_fresh:
                # board_state.json 每轮重写：audit 静默是边沿门省日志，不是停摆
                stale_ignored_state += 1
            elif _is_backoff_cadence(audit):
                stale_ignored_cadence += 1
            else:
                stale_samples += 1
        tr_age = (s.get("trace") or {}).get("age_sec")
        if tr_age is not None and not audit.get("low_light_sleep") and not state_fresh:
            tr_limit = float(stale_sec)
            if _is_backoff_cadence(audit):
                try:
                    tr_limit = max(
                        tr_limit,
                        float(audit.get("cadence_interval") or 0.0)
                        + DEFAULT_PATROL_VLM_WINDOW_SEC
                        + STALE_CADENCE_MARGIN_SEC)
                except (TypeError, ValueError):
                    pass
            if tr_age > tr_limit:
                trace_stale_samples += 1
        con = s.get("console") or {}
        if con.get("ok") is False:
            console_failures += 1
    a0 = samples[0].get("audit") or {}
    a1 = samples[-1].get("audit") or {}
    audit_growth = None
    if isinstance(a0.get("bytes"), int) and isinstance(a1.get("bytes"), int):
        audit_growth = round((a1["bytes"] - a0["bytes"]) / 1024.0, 2)
    events_growth = None
    if isinstance(a0.get("events_bytes"), int) and isinstance(a1.get("events_bytes"), int):
        events_growth = round((a1["events_bytes"] - a0["events_bytes"]) / 1024.0, 2)
    duration = round(max(ts) - min(ts), 2) if ts else None
    verdict = "PASS"
    reasons = []
    if duration is not None and duration < 300:
        # 短测给 SMOKE，避免把 1–4 分钟采样冒充 24h 长稳
        verdict = "SMOKE"
        reasons.append("duration<300s（仅短测烟测，不是 24h 长稳）")
    if restarts > 0:
        verdict = "WARN"
        reasons.append(f"app_restarts={restarts}")
    if stale_samples > 0:
        verdict = "WARN"
        reasons.append(f"stale_audit_samples={stale_samples}")
    if trace_stale_samples > 0:
        verdict = "WARN"
        reasons.append(f"patrol_trace_stale_samples={trace_stale_samples}")
    if console_failures > 0:
        verdict = "WARN"
        reasons.append(f"console_failures={console_failures}")
    if avail and min(avail) < mem_floor_mb:
        verdict = "FAIL"
        reasons.append(f"mem_avail_min_mb={min(avail)}<{mem_floor_mb}")
    return {
        "schema": 1,
        "generated_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "host": host or socket.gethostname(),
        "hostkind": hostkind,
        "ok": verdict in ("PASS", "SMOKE"),
        "verdict": verdict,
        "reasons": reasons,
        "samples": len(samples),
        "duration_sec": duration,
        "start_ts": min(ts) if ts else None,
        "end_ts": max(ts) if ts else None,
        "app": {
            "alive_samples": sum(app_ok),
            "distinct_pids": pids,
            "restarts": restarts,
            "rss_mb": {"min": round(min(rss), 1) if rss else None,
                       "p50": _pctl(rss, 0.5), "max": round(max(rss), 1) if rss else None},
            "hwm_mb_max": round(max(hwm), 1) if hwm else None,
        },
        "memory": {
            "mem_avail_mb": {"min": min(avail) if avail else None,
                             "p50": _pctl(avail, 0.5),
                             "max": max(avail) if avail else None},
            "mem_floor_mb": mem_floor_mb,
        },
        "thermal_c_max": max(thermal) if thermal else None,
        "battery": {
            "capacity_first": battery_caps[0] if battery_caps else None,
            "capacity_last": battery_caps[-1] if battery_caps else None,
            "capacity_min": min(battery_caps) if battery_caps else None,
            "capacity_max": max(battery_caps) if battery_caps else None,
            "drain_pct": (battery_caps[0] - battery_caps[-1]
                          if len(battery_caps) >= 2 else None),
            "voltage_first_v": battery_volts[0] if battery_volts else None,
            "voltage_last_v": battery_volts[-1] if battery_volts else None,
            "status_first": battery_status[0] if battery_status else None,
            "status_last": battery_status[-1] if battery_status else None,
            "discharging_samples": sum(1 for x in battery_status if x == "Discharging"),
        },
        "console": {
            "probed": bool(console_lat),
            "failures": console_failures,
            "latency_ms": {"p50": _pctl(console_lat, 0.5),
                           "max": round(max(console_lat), 1) if console_lat else None},
        },
        "audit": {
            "stale_samples": stale_samples,
            "stale_ignored_low_light": stale_ignored_low_light,
            "stale_ignored_cadence": stale_ignored_cadence,
            "stale_ignored_state": stale_ignored_state,
            "trace_stale_samples": trace_stale_samples,
            "stale_sec": stale_sec,
            "audit_bytes_growth_kb": audit_growth,
            "events_bytes_growth_kb": events_growth,
            "first_age_sec": a0.get("age_sec"),
            "last_age_sec": a1.get("age_sec"),
            "last_risk": a1.get("last_audit_risk"),
            "last_cadence_tier": a1.get("cadence_tier"),
            "last_cadence_interval": a1.get("cadence_interval"),
            "last_state_age_sec": ((samples[-1].get("state") or {}).get("age_sec")
                                   if isinstance(samples[-1].get("state"), dict) else None),
            "last_trace_age_sec": (samples[-1].get("trace") or {}).get("age_sec"),
        },
    }


def _write_json(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


def run_soak(*, duration: float, interval: float, out_path: Path, jsonl_path: Path,
             app_pattern: str, audit_path: Path, console_url: str,
             stale_sec: float = DEFAULT_STALE_SEC, max_samples: int = 0,
             mem_floor_mb: float = 50.0,
             ui_events_path: Path | None = None,
             proc_root: Path = Path("/proc"),
             thermal_root: Path = Path("/sys/class/thermal"),
             sleep_fn=time.sleep, now_fn=time.time) -> dict:
    hostkind = "board" if (Path("/maixapp").exists() or platform.machine() in ("aarch64", "riscv64")) else "dev"
    samples: list[dict] = []
    stop = {"flag": False}
    ui_path = ui_events_path or audit_path.with_name("ui_events.jsonl")
    ui_tracker = UiEventTracker(ui_path)

    def _sig(_signum, _frame):
        stop["flag"] = True

    try:
        signal.signal(signal.SIGTERM, _sig)
        signal.signal(signal.SIGINT, _sig)
    except Exception:  # noqa: BLE001
        pass
    out_path.parent.mkdir(parents=True, exist_ok=True)
    jsonl_path.parent.mkdir(parents=True, exist_ok=True)
    started = now_fn()
    last_summary_write = 0.0
    while not stop["flag"]:
        s = sample_once(proc_root=proc_root, thermal_root=thermal_root,
                        app_pattern=app_pattern, audit_path=audit_path,
                        ui_events_path=ui_path, ui_state=ui_tracker.poll(),
                        console_url=console_url, now=now_fn())
        samples.append(s)
        with jsonl_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(s, ensure_ascii=False) + "\n")
        if max_samples and len(samples) >= max_samples:
            break
        if duration and (now_fn() - started) >= duration:
            break
        if now_fn() - last_summary_write >= max(5.0, interval):
            _write_json(out_path, summarize(samples, hostkind=hostkind, stale_sec=stale_sec,
                                            mem_floor_mb=mem_floor_mb))
            last_summary_write = now_fn()
        # 可被 SIGTERM 打断的 sleep：分片等待
        remaining = interval
        while remaining > 0 and not stop["flag"]:
            step = min(1.0, remaining)
            sleep_fn(step)
            remaining -= step
            if duration and (now_fn() - started) >= duration:
                stop["flag"] = True
                break
    summary = summarize(samples, hostkind=hostkind, stale_sec=stale_sec,
                        mem_floor_mb=mem_floor_mb)
    _write_json(out_path, summary)
    return summary


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="灶灵板端长稳 soak 采样器")
    ap.add_argument("--duration", type=float, default=300.0,
                    help="采样时长秒；0=持续到 SIGTERM")
    ap.add_argument("--interval", type=float, default=10.0)
    ap.add_argument("--out", default=str(ROOT / "data" / "board_soak.json"))
    ap.add_argument("--jsonl", default=str(ROOT / "data" / "board_soak.jsonl"))
    ap.add_argument("--app-pattern", default="zaoling/main.py")
    ap.add_argument("--audit", default=str(ROOT / "data" / "audit.jsonl"))
    ap.add_argument("--ui-events", default=None,
                    help="ui_events.jsonl 路径（默认与 audit 同目录）")
    ap.add_argument("--console-url", default="http://127.0.0.1:8770/api/dashboard")
    ap.add_argument("--mem-floor-mb", type=float, default=50.0,
                    help="可用内存告警下限（447MB 板带相机常驻基线约 80MB）")
    ap.add_argument("--no-http", action="store_true")
    ap.add_argument("--stale-sec", type=float, default=DEFAULT_STALE_SEC,
                    help="审计过期阈值秒（默认 600：覆盖 300s 静态 cadence + 180s VLM 窗口；低光/静态夜间按 cadence 豁免）")
    ap.add_argument("--max-samples", type=int, default=0)
    args = ap.parse_args(argv)
    res = run_soak(duration=args.duration, interval=args.interval,
                   out_path=Path(args.out), jsonl_path=Path(args.jsonl),
                   app_pattern=args.app_pattern, audit_path=Path(args.audit),
                   ui_events_path=Path(args.ui_events) if args.ui_events else None,
                   console_url="" if args.no_http else args.console_url,
                   mem_floor_mb=args.mem_floor_mb,
                   stale_sec=args.stale_sec, max_samples=args.max_samples)
    print(json.dumps({k: res.get(k) for k in
                      ("verdict", "samples", "duration_sec", "reasons")},
                     ensure_ascii=False))
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())