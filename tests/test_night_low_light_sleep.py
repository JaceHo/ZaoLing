#!/usr/bin/env python3
"""夜间关灯只剩传感器噪点：智能休眠，不调 VLM/不告警/不写噪点复核；开灯即唤醒。"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from kitchen import board_ui  # noqa: E402
from kitchen.state import KitchenState  # noqa: E402
from tests.test_board_ui import _make_ui  # noqa: E402


def _lines(path: Path):
    if not path.exists():
        return []
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x]


def test_night_noise_frame_sleeps_without_vlm_then_wakes_on_light(tmp_path):
    ui, _ = _make_ui(tmp_path)
    ui.page = "patrol"
    noise = tmp_path / "night_noise.jpg"
    Image.effect_noise((640, 480), 90).convert("RGB").save(noise, format="JPEG")
    normal = ROOT / "tests" / "fixtures" / "ingredients1.jpg"
    assert normal.exists()
    state = {"frame": str(noise), "switched_at": None}
    calls: list[tuple[float, str]] = []
    alerts: list[str] = []

    def analyze(path):
        calls.append((time.time(), str(path)))
        return {"normal": True, "hazards": [], "summary": "画面未见明确的厨房安全隐患。",
                "confidence": "高", "person_present": False}

    def decide_answer(_path, _payload):
        return {"ok": True, "summary": "ok"}

    def live():
        return state["frame"]

    t0 = time.time()

    def need_exit():
        # 一旦确认进入低光休眠，把画面切换为「开灯后的正常厨房帧」
        if ui.low_light_sleep and state["switched_at"] is None:
            state["switched_at"] = time.time()
            state["frame"] = str(normal)
        return bool(calls) and time.time() - t0 > 1.2

    board_ui.run_ui_loop(
        ui, lambda t: "", analyze,
        targets=[{"id": "stove", "label": "灶台"}],
        log_path=str(tmp_path / "events.jsonl"),
        state=KitchenState(mode="home"), mode="home",
        interval=0.25, rounds=0, live_interval=0.05, live_frame_fn=live,
        need_exit=need_exit,
        sleep_patrol_sec=1.0, night_patrol_sec=1.0, dark_patrol_sec=1.0,
        idle_dim_sec=30.0, idle_sleep_sec=60.0,
        visual_risk_verify_fn=decide_answer,
        sinks={"log_only": lambda m: None, "screen_alert": alerts.append,
               "manual_confirm": alerts.append},
    )
    events = _lines(tmp_path / "ui_events.jsonl")
    enters = [e for e in events if e.get("event") == "patrol_low_light_enter"]
    wakes = [e for e in events if e.get("event") == "patrol_low_light_wake"]
    assert enters and enters[0].get("reason") == "sensor_noise", enters
    assert wakes, events
    # 开灯前绝不调用 VLM/不告警；开灯后才恢复巡检
    assert state["switched_at"] is not None
    assert calls, "开灯后应立即补一轮巡检"
    assert all(ts >= state["switched_at"] - 0.05 for ts, _ in calls), calls
    assert not any("night_noise" in p for _, p in calls), calls
    assert not alerts, alerts
    audit = _lines(tmp_path / "audit.jsonl")
    assert not any(a.get("action") == "verify" for a in audit), audit
    assert not any(
        str((a.get("meta") or {}).get("risk") or "") == "unknown" for a in audit), audit
    # 状态最终已离开休眠
    assert ui.low_light_sleep is False


def test_recipe_page_dark_frame_background_skip_keeps_live_recognition(tmp_path):
    """后台巡检的暗帧只跳过本轮巡检，不能冻结烹饪页实时台面/识别。"""
    from tests.test_pool_ui_flow import _events as _pool_events, _img, _make_ui as _pool_ui

    ui, _touch = _pool_ui(tmp_path)
    dark = _img(tmp_path / "dark.jpg", (0, 0, 0))
    calls = []
    ui.page = "recipe"
    t0 = time.time()

    def need_exit():
        return time.time() - t0 > 0.45

    board_ui.run_ui_loop(
        ui, lambda t: "", lambda p: {"normal": True},
        targets=[{"id": "stove"}],
        log_path=str(tmp_path / "events.jsonl"),
        state=KitchenState(mode="home"), mode="home",
        interval=999, rounds=0, live_interval=0.02,
        live_frame_fn=lambda: dark, need_exit=need_exit,
        recognize_fn=lambda p: calls.append(p) or {"ingredients": [], "notes": ""},
        sinks={"log_only": lambda m: None},
    )
    events = _pool_events(tmp_path)
    assert ui.low_light_sleep is False
    assert not any(e.get("event") == "patrol_low_light_enter" for e in events), events
    assert any(e.get("event") == "patrol_bg_low_light_skip" for e in events), events
    starts = [e for e in events if e.get("event") == "camera_recognize_start"]
    assert calls and len(starts) == len(calls), (calls, starts)
