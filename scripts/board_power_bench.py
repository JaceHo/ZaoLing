#!/usr/bin/env python3
"""松果CAM 真机闲时省电实测（屏幕背光 / 预览 eco 帧率 / 触摸+语音快速唤醒 / CPU）。

前置：板上停掉 launcher.service（它独占 VO/显示，否则 Display() 会 VO init failed）：
    ssh camai 'systemctl stop launcher.service'
运行：
    ssh camai 'cd /maixapp/zaoling && python3 scripts/board_power_bench.py \
        --out /tmp/board_power_test.json'
    ssh camai 'systemctl start launcher.service'   # 测完恢复 launcher

脚本使用真实 Display/Touchscreen/RealtimeCamera，但巡检判定用固定 safe 假分析，
以隔离模型耗时；输出真实背光读数、预览帧序号、/proc/stat CPU 忙闲与唤醒埋点。
"""
from __future__ import annotations

import argparse
import json
import os
import queue
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from kitchen import board  # noqa: E402
from kitchen import board_ui  # noqa: E402
from kitchen.state import KitchenState  # noqa: E402

TARGETS = [
    {"id": "stove", "label": "灶台"},
    {"id": "sink", "label": "水槽"},
    {"id": "person", "label": "人在场"},
]


def _cpu_times() -> tuple[int, int]:
    """返回 (busy, total) jiffies；/proc/stat 首行。"""
    try:
        parts = Path("/proc/stat").read_text(encoding="utf-8").splitlines()[0].split()[1:]
        vals = [int(x) for x in parts]
        idle = vals[3] + (vals[4] if len(vals) > 4 else 0)
        total = sum(vals)
        return total - idle, total
    except Exception:
        return 0, 0


def _busy_pct(a: tuple[int, int], b: tuple[int, int]) -> float | None:
    db, dt = b[0] - a[0], b[1] - a[1]
    if dt <= 0:
        return None
    return round(max(0.0, min(100.0, 100.0 * db / dt)), 2)


def _events(path: Path) -> list[dict]:
    try:
        return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()
                if x.strip()]
    except Exception:
        return []


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/tmp/board_power_test.json")
    ap.add_argument("--dim-sec", type=float, default=1.0)
    ap.add_argument("--sleep-sec", type=float, default=1.8)
    ap.add_argument("--dwell-sec", type=float, default=1.5,
                    help="每次进入休眠后停留多久再触发唤醒")
    ap.add_argument("--sleep-fps", type=int, default=1,
                    help="熄屏时相机低帧待机 fps（0=保持原 fps；默认 1 对齐 board_run）")
    ap.add_argument("--timeout-sec", type=float, default=25.0,
                    help="整轮超时秒；默认参数 30/90 长测时需调大（如 360）")
    args = ap.parse_args(argv)

    tmp_dir = Path("/tmp/kitchen_power_bench")
    tmp_dir.mkdir(parents=True, exist_ok=True)
    log_path = tmp_dir / "events.jsonl"
    ui_log = tmp_dir / "ui_events.jsonl"
    for p in (log_path, ui_log):
        try:
            p.unlink()
        except OSError:
            pass
    frame_path = tmp_dir / "snapshot.jpg"

    ui = board_ui.KitchenUI()
    ui._ensure()
    disp = ui._disp
    initial_backlight = float(disp.get_backlight())
    nominal = float(ui.backlight_nominal if ui.backlight_nominal is not None else initial_backlight)

    cam = board.RealtimeCamera(
        out_dir=tmp_dir / "frames", save_interval=0.25, frame_sleep=0.02,
        warmup_sec=0.5, preopen=True, warm_small_first=False,
        sleep_fps=max(0, int(args.sleep_fps)),
    ).start()
    resume_after = float(os.environ.get("KITCHEN_POWER_BENCH_RESUME_AFTER", "0") or 0)
    started = time.time()
    deadline_ready = started + 6.0
    while time.time() < deadline_ready and cam.latest() is None:
        time.sleep(0.1)
    if cam.latest() is None:
        cam.stop()
        print("camera preview not ready", file=sys.stderr)
        return 2

    def capture(_target):
        return cam.capture(frame_path)

    def analyze(_path):
        return {"normal": True, "hazards": [], "summary": "无异常",
                "confidence": "高", "person_present": True}

    voice_q: queue.Queue = queue.Queue()
    samples: list[dict] = []
    wake_preview: list[dict] = []
    phase = {
        "t0": time.time(),
        "cycle": 0,
        "sleep_started": None,
        "sleep_wait_touch_done": False,
        "sleep_wait_voice_done": False,
        "touch_woke": False,
        "voice_woke": False,
        "pending_touch": False,
        "pending_voice": False,
        "sleep_seq": None,
        "sleep_ts": None,
        "sleep_cpu": None,
        "wake_seq": None,
        "wake_ts": None,
        "wake_cpu": None,
        "last_state": None,
        "timed_out": False,
    }
    orig_consume = ui.consume_touch

    def _consume():
        if phase["pending_touch"]:
            phase["pending_touch"] = False
            return (5, 5)                 # 暗屏第一下：只唤醒，不点中按钮
        return orig_consume()

    ui.consume_touch = _consume

    def _snap(state: str, reason: str = "") -> None:
        now = time.time()
        try:
            bl = float(disp.get_backlight())
        except Exception:
            bl = ui.backlight_current
        busy, total = _cpu_times()
        samples.append({
            "ts": round(now - phase["t0"], 3),
            "state": state,
            "reason": reason,
            "backlight": round(bl, 2) if bl is not None else None,
            "cam_seq": cam.status().get("seq"),
            "cam_eco": cam.status().get("eco"),
            "cpu_busy": busy,
            "cpu_total": total,
        })

    _snap("start", "initial")

    def need_exit() -> bool:
        now = time.time()
        cur = ui.power_state
        if now - phase.get("last_sample_ts", 0.0) >= 0.35:
            phase["last_sample_ts"] = now
            _snap(cur, "periodic")
        if cur != phase["last_state"]:
            phase["last_state"] = cur
            _snap(cur, "transition")
            if cur == "sleep":
                phase["sleep_started"] = now
                phase["sleep_seq"] = cam.status().get("seq")
                phase["sleep_ts"] = now
                phase["sleep_cpu"] = _cpu_times()
                phase["cycle"] += 1
                phase["sleep_wait_touch_done"] = False
                phase["sleep_wait_voice_done"] = False
            elif cur == "active" and phase["sleep_seq"] is not None:
                # 记录唤醒后预览恢复延迟（从唤醒触发到下一帧序列递增）
                phase["wake_seq"] = cam.status().get("seq")
                phase["wake_ts"] = now
                phase["wake_cpu"] = _cpu_times()
                if phase["wake_seq"] is not None and phase["sleep_seq"] is not None:
                    pass
        if cur == "sleep" and phase["sleep_started"] is not None:
            dwell = now - phase["sleep_started"]
            if phase["cycle"] == 1 and dwell >= args.dwell_sec and not phase["sleep_wait_touch_done"]:
                phase["sleep_wait_touch_done"] = True
                phase["touch_woke"] = True
                phase["pending_touch"] = True
                phase["wake_trigger_ts"] = now
                phase["wake_trigger_seq"] = cam.status().get("seq")
            elif (phase["cycle"] == 2 and dwell >= args.dwell_sec
                  and not phase["sleep_wait_voice_done"]):
                phase["sleep_wait_voice_done"] = True
                phase["voice_woke"] = True
                phase["pending_voice"] = True
                phase["wake_trigger_ts"] = now
                phase["wake_trigger_seq"] = cam.status().get("seq")
                voice_q.put("巡检")
        # 唤醒后等预览序列前进一帧，记录预览恢复耗时
        if ("wake_trigger_ts" in phase and cur == "active"
                and phase.get("wake_trigger_seq") is not None):
            seq = cam.status().get("seq")
            if seq is not None and seq > phase["wake_trigger_seq"]:
                wake_preview.append({
                    "cycle": phase["cycle"],
                    "trigger": "touch" if phase["cycle"] == 1 else "voice",
                    "preview_ms": int(round((now - phase["wake_trigger_ts"]) * 1000)),
                    "backlight": round(float(disp.get_backlight()), 2),
                })
                phase["wake_trigger_seq"] = None
        if phase["voice_woke"] and phase["touch_woke"] and cur == "active":
            dwell_since_wake = now - phase.get("wake_ts", now)
            if dwell_since_wake >= 0.4:
                return True
        if now - phase["t0"] > args.timeout_sec:
            phase["timed_out"] = True
            return True
        return False

    ui_started = time.time()
    try:
        board_ui.run_ui_loop(
            ui, capture, analyze, targets=TARGETS,
            log_path=str(log_path), state=KitchenState(mode="home"), mode="home",
            interval=999, rounds=0, sinks={}, need_exit=need_exit,
            live_interval=0.25, live_frame_fn=cam.latest,
            voice_queue=voice_q,
            idle_dim_sec=args.dim_sec, idle_sleep_sec=args.sleep_sec,
            eco_preview_fn=cam.set_power_eco,
            sleep_preview_fn=cam.set_power_sleep,
        )
    finally:
        try:
            if ui.power_state != "active":
                ui.wake_screen()
        except Exception:
            pass
        cam.stop()

    ev = _events(ui_log)
    wakes = [e for e in ev if e.get("event") == "power_wake"]
    sleeps = [e for e in ev if e.get("event") == "power_sleep"]
    dims = [e for e in ev if e.get("event") == "power_dim"]
    # 从周期 samples 中估算 active 与 sleep 期间的预览帧率（真实相机 seq）与 CPU 忙占比
    active_fps_vals: list[float] = []
    dim_fps_vals: list[float] = []
    sleep_fps_vals: list[float] = []
    active_cpu_vals: list[float] = []
    dim_cpu_vals: list[float] = []
    sleep_cpu_vals: list[float] = []
    # 用各状态窗口内的总帧增量/总时长求聚合帧率，避免 0.35s 采样把每 3s 一帧
    # 的 sleep 预览按单窗平均成虚高或 0；CPU 忙占比同样按累计 jiffies 加权。
    agg = {st: {"dt": 0.0, "seq": 0, "busy": 0, "total": 0}
           for st in ("active", "dim", "sleep")}
    for i in range(1, len(samples)):
        prev, cur = samples[i - 1], samples[i]
        if cur["state"] != prev["state"]:
            continue
        st = cur["state"]
        if st not in agg:
            continue
        dt = cur["ts"] - prev["ts"]
        if dt < 0.25:
            continue
        if st == "active" and cur["ts"] <= 2.0:
            continue
        a = agg[st]
        a["dt"] += dt
        if prev.get("cam_seq") is not None and cur.get("cam_seq") is not None:
            dseq = cur["cam_seq"] - prev["cam_seq"]
            if dseq >= 0:
                a["seq"] += dseq
                fps = round(dseq / dt, 2)
                if st == "active":
                    active_fps_vals.append(fps)
                elif st == "dim":
                    dim_fps_vals.append(fps)
                else:
                    sleep_fps_vals.append(fps)
        db = cur.get("cpu_busy", 0) - prev.get("cpu_busy", 0)
        dtot = cur.get("cpu_total", 0) - prev.get("cpu_total", 0)
        if db >= 0 and dtot > 0:
            a["busy"] += db
            a["total"] += dtot
            bp = 100.0 * db / dtot
            if st == "active":
                active_cpu_vals.append(bp)
            elif st == "dim":
                dim_cpu_vals.append(bp)
            else:
                sleep_cpu_vals.append(bp)

    def _agg_fps(st):
        a = agg[st]
        return round(a["seq"] / a["dt"], 2) if a["dt"] > 0 else None

    def _agg_cpu(st):
        a = agg[st]
        return round(100.0 * a["busy"] / a["total"], 2) if a["total"] > 0 else None

    def _combined_fps(states):
        dts = sum(agg[st]["dt"] for st in states)
        seqs = sum(agg[st]["seq"] for st in states)
        return round(seqs / dts, 2) if dts > 0 else None

    def _combined_cpu(states):
        busy = sum(agg[st]["busy"] for st in states)
        total = sum(agg[st]["total"] for st in states)
        return round(100.0 * busy / total, 2) if total > 0 else None

    out = {
        "board": os.uname().nodename,
        "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
        "hw": {
            "display": f"{ui.w}x{ui.h}",
            "backlight_initial": round(initial_backlight, 2),
            "backlight_nominal": round(nominal, 2),
            "aux_light_available": bool(ui._aux_light is not None),
            "aux_light_probed": bool(ui._aux_light_probed),
            "aux_light_was_on": bool(ui._aux_light_was_on),
        },
        "config": {
            "idle_dim_sec": args.dim_sec,
            "idle_sleep_sec": args.sleep_sec,
            "idle_sleep_audio": False,
            "asr_wake": "kept_running",
            "camera_eco_interval_s": cam.eco_interval,
            "camera_normal_interval_s": cam.save_interval,
            "camera_sleep_fps": max(0, int(args.sleep_fps)),
            "camera_sleep_interval_s": cam.sleep_interval,
        },
        "loop_elapsed_s": round(time.time() - ui_started, 2),
        "timed_out": phase["timed_out"],
        "timeout_sec": args.timeout_sec,
        "cycles": phase["cycle"],
        "touch_woke": phase["touch_woke"],
        "voice_woke": phase["voice_woke"],
        "events": {
            "dim": dims,
            "sleep": sleeps,
            "wake": wakes,
        },
        "wake_preview": wake_preview,
        "samples": samples,
        "preview_fps": {
            "active_est": _agg_fps("active"),
            "dim_est": _agg_fps("dim"),
            "sleep_est": _agg_fps("sleep"),
            "eco_est": _combined_fps(("dim", "sleep")),
            "active_samples": active_fps_vals,
            "dim_samples": dim_fps_vals,
            "sleep_samples": sleep_fps_vals,
            "eco_samples": dim_fps_vals + sleep_fps_vals,
            "normal_interval_s": cam.save_interval,
            "eco_interval_s": cam.eco_interval,
            "sleep_interval_s": cam.sleep_interval,
        },
        "cpu_busy_pct": {
            "active_est": _agg_cpu("active"),
            "dim_est": _agg_cpu("dim"),
            "sleep_est": _agg_cpu("sleep"),
            "eco_est": _combined_cpu(("dim", "sleep")),
            "active_samples": [round(x, 2) for x in active_cpu_vals],
            "dim_samples": [round(x, 2) for x in dim_cpu_vals],
            "sleep_samples": [round(x, 2) for x in sleep_cpu_vals],
            "eco_samples": [round(x, 2) for x in dim_cpu_vals + sleep_cpu_vals],
        },
        "ui_event_tail": ev[-20:],
    }
    Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("POWER_BENCH_OK", args.out, flush=True)
    return 0 if not phase["timed_out"] else 3


if __name__ == "__main__":
    raise SystemExit(main())