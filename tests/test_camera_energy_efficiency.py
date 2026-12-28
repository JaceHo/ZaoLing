#!/usr/bin/env python3
"""板端相机长期能效：抗光照漂移帧差 + 熄屏低帧相机 + 静止退避。"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from kitchen import board, camera, patrol_cadence  # noqa: E402


def _structured_image():
    im = Image.new("L", (160, 120), 120)
    d = ImageDraw.Draw(im)
    for x in range(0, 160, 12):
        d.rectangle([x, 0, x + 4, 119], fill=50 + (x % 24) * 3)
    d.rectangle([20, 30, 70, 95], fill=225)
    d.ellipse([95, 18, 140, 60], fill=35)
    d.line([10, 105, 150, 100], fill=20, width=5)
    return im


def _brightened(im, gain=1.35, offset=28):
    return im.point(lambda x: max(0, min(255, int(x * gain + offset))))


def _moved(im):
    im2 = im.copy()
    d = ImageDraw.Draw(im2)
    d.rectangle([85, 58, 150, 115], fill=250)
    d.ellipse([20, 60, 55, 100], fill=15)
    return im2


def test_illumination_invariant_diff_ignores_global_light_but_sees_structure(tmp_path):
    base = _structured_image()
    p0 = tmp_path / "base.png"
    base.save(p0)
    sig0, _ = camera.frame_features(p0)

    bright = _brightened(base)
    p1 = tmp_path / "bright.png"
    bright.save(p1)
    sig1, _ = camera.frame_features(p1)
    raw = camera.signature_diff(sig0, sig1)
    inv = camera.signature_diff_illumination(sig0, sig1)
    assert raw >= 14.0, f"亮度大幅变化原始帧差应很大: {raw}"
    assert inv < 6.0, f"全局亮度变化应被仿射光照拟合吸收: raw={raw}, inv={inv}"

    person = _moved(base)
    p2 = tmp_path / "person.png"
    person.save(p2)
    sig2, _ = camera.frame_features(p2)
    inv_person = camera.signature_diff_illumination(sig0, sig2)
    assert inv_person >= 6.0, f"结构性变化必须被保留: {inv_person}"


def test_illumination_invariant_diff_falls_back_raw_for_flat_frames():
    # 平坦画面没有足够纹理，不能用仿射拟合把黑屏→白屏当「同画面」
    a = bytes([80] * 256)
    b = bytes([220] * 256)
    assert camera.signature_diff_illumination(a, b) == camera.signature_diff(a, b)
    assert camera.signature_diff_illumination(a, b) > 100


def test_prefilter_reuses_judgement_when_only_lighting_changes(tmp_path):
    from kitchen.prefilter import PrefilterState

    base = _structured_image()
    p0 = tmp_path / "s0.jpg"
    base.save(p0, "JPEG", quality=92)
    p1 = tmp_path / "s1.jpg"
    _brightened(base).save(p1, "JPEG", quality=92)
    p2 = tmp_path / "s2.jpg"
    _moved(base).save(p2, "JPEG", quality=92)

    gate = PrefilterState(threshold=6.0)
    assert gate.lookup("stove", str(p0)) is None
    gate.save("stove", {"normal": True, "hazards": [], "summary": "ok"})
    reused = gate.lookup("stove", str(p1))
    assert reused and reused["_prefilter"]["reused"] is True, gate.last_probe
    assert gate.last_probe["same_frame"] is True
    assert gate.last_probe["raw_diff"] >= 6.0, gate.last_probe
    assert gate.last_probe["diff"] < 6.0, gate.last_probe
    # 真正的物体/人物变化照常重新分析
    assert gate.lookup("stove", str(p3 := p2)) is None


def test_adaptive_static_interval_backs_off_and_caps():
    assert patrol_cadence.adaptive_static_interval(60, 0) == 60
    assert patrol_cadence.adaptive_static_interval(60, 59) == 60
    assert patrol_cadence.adaptive_static_interval(60, 60) == 90
    assert patrol_cadence.adaptive_static_interval(60, 180) == 150
    assert patrol_cadence.adaptive_static_interval(120, 180) == 210
    assert patrol_cadence.adaptive_static_interval(60, 10_000, max_sec=300) == 300
    assert patrol_cadence.adaptive_static_interval(0, 100) == 0


def _fake_camera_with_fps(state):
    class Img:
        def __init__(self, w=640, h=480):
            self._w, self._h = w, h

        def resize(self, w, h):
            return Img(int(w), int(h))

        def to_jpeg(self, q):
            state["jpeg"] += 1
            return type("J", (), {"to_bytes": lambda self: b"\xff\xd8LIVE"})()

    class Cam:
        def __init__(self, fps):
            self.fps = fps

        def read(self, block=True):
            state["reads"] += 1
            time.sleep(0.01)
            return Img()

        def close(self):
            state["closes"] += 1

    class Mod:
        def Camera(self, w, h, fmt, fps=None):
            state["opens"].append(int(fps))
            return Cam(fps)

    class Format:
        FMT_RGB888 = "rgb"

    return Mod(), type("F", (), {"Format": Format})()


def _wait_for(pred, timeout=2.0, step=0.005):
    end = time.time() + timeout
    while time.time() < end:
        if pred():
            return True
        time.sleep(step)
    return False


def test_realtime_camera_sleep_reopens_sensor_at_low_fps_and_wakes_high(tmp_path):
    state = {"opens": [], "closes": 0, "reads": 0, "jpeg": 0}
    maix = _fake_camera_with_fps(state)
    cam = board.RealtimeCamera(
        out_dir=tmp_path, warmup_sec=0, preopen=True, fps=8, sleep_fps=1,
        save_interval=0.02, preview_interval=0.01, frame_sleep=0.001,
        sleep_interval=0.03, sleep_frame_sleep=0.0, _maix=maix).start()
    try:
        assert _wait_for(lambda: cam.status()["preview_seq"] >= 1)
        assert state["opens"] == [8], state["opens"]
        cam.set_power_sleep(True)
        assert state["opens"][-1] == 1, f"熄屏应切到低帧传感器: {state['opens']}"
        assert cam.power_state()["fps"] == 1
        assert _wait_for(lambda: cam.status()["preview_seq"] >= 2), "低帧待机仍应出帧"
        cam.set_power_sleep(False)
        assert state["opens"][-1] == 8, f"唤醒应恢复活跃帧率: {state['opens']}"
        assert cam.power_state()["fps"] == 8
        s0 = cam.status()["preview_seq"]
        assert _wait_for(lambda: cam.status()["preview_seq"] > s0, timeout=0.5), \
            "唤醒后应快速恢复预览"
        assert state["closes"] >= 2
    finally:
        cam.stop()


def _lines(path: Path):
    if not path.exists():
        return []
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x]


def test_ui_ambient_light_change_does_not_wake_but_structural_change_does(tmp_path):
    from kitchen import board_ui
    from kitchen.state import KitchenState
    from tests.test_board_ui import _make_ui

    ui, _ = _make_ui(tmp_path)
    ui.page = "patrol"
    base = _structured_image().convert("RGB")
    p0 = tmp_path / "ambient_base.jpg"
    base.save(p0, "JPEG", quality=92)
    p1 = tmp_path / "ambient_bright.jpg"
    _brightened(_structured_image()).convert("RGB").save(p1, "JPEG", quality=92)
    p2 = tmp_path / "ambient_person.jpg"
    _moved(_structured_image()).convert("RGB").save(p2, "JPEG", quality=92)
    state = {"frame": str(p0), "phase": 0, "t": time.time(),
             "bright_switch_ts": None, "person_switch_ts": None}

    def need_exit():
        now = time.time()
        if ui.power_state == "dim" and state["phase"] == 0:
            state["phase"] = 1
            state["t"] = now
        elif state["phase"] == 1 and now - state["t"] >= 1.5:
            state["frame"] = str(p1)
            state["bright_switch_ts"] = now
            state["phase"] = 2
            state["t"] = now
        elif state["phase"] == 2 and now - state["t"] >= 2.6:
            # 光照切换已经过至少两个环境采样周期，确认没有唤醒后再换结构画面
            assert not any(e.get("event") == "ambient_motion_wake"
                           for e in _lines(tmp_path / "ui_events.jsonl")), \
                "仅全局亮度变化不应触发运动唤醒"
            state["frame"] = str(p2)
            state["person_switch_ts"] = now
            state["phase"] = 3
            state["t"] = now
        elif state["phase"] == 3 and (ui.power_state == "active"
                                       or now - state["t"] >= 2.5):
            return True
        return False

    def analyze(path):
        return {"normal": True, "hazards": [], "summary": "画面未见明确安全隐患。",
                "confidence": "高", "person_present": False}

    board_ui.run_ui_loop(
        ui, lambda t: str(p0), analyze,
        targets=[{"id": "stove", "label": "灶台"}],
        log_path=str(tmp_path / "events.jsonl"),
        state=KitchenState(mode="home"), mode="home",
        interval=60.0, rounds=0, live_interval=0.05,
        live_frame_fn=lambda: state["frame"],
        need_exit=need_exit,
        sleep_patrol_sec=60.0, night_patrol_sec=0.0, dark_patrol_sec=0.0,
        idle_dim_sec=0.12, idle_sleep_sec=30.0,
        sinks={"log_only": lambda m: None, "screen_alert": lambda m: None,
               "manual_confirm": lambda m: None},
    )
    events = _lines(tmp_path / "ui_events.jsonl")
    assert any(e.get("event") == "power_dim" for e in events), events
    wakes = [e for e in events if e.get("event") == "ambient_motion_wake"]
    assert wakes, events
    assert wakes[-1].get("raw_diff", 0) > wakes[-1].get("diff", 0)
    assert state["person_switch_ts"] is not None