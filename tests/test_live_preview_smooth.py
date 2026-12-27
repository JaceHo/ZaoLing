#!/usr/bin/env python3
"""实时台面顺滑预览（内存快通道 + 局部重绘 + 降亮不冻结）回归测试。"""
from __future__ import annotations

import queue
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from kitchen import board, board_ui  # noqa: E402
from kitchen.state import KitchenState  # noqa: E402

from test_power_sleep import TARGETS, _events, _make_ui  # noqa: E402


def _wait_for(pred, timeout=2.0, step=0.005):
    end = time.time() + timeout
    while time.time() < end:
        if pred():
            return True
        time.sleep(step)
    return False


def _fake_camera(state):
    class Img:
        def __init__(self, w=640, h=480):
            self._w, self._h = w, h
            self.resized = None

        def resize(self, w, h):
            img = Img(int(w), int(h))
            self.resized = (int(w), int(h))
            return img

        def to_jpeg(self, q):
            state["jpeg"] += 1
            return type("J", (), {"to_bytes": lambda self: b"\xff\xd8LIVE"})()

    class Cam:
        def read(self, block=True):
            state["reads"] += 1
            return Img()

        def close(self):
            state["closes"] += 1

    class Mod:
        def Camera(self, w, h, fmt, fps=None):
            state["opens"] += 1
            return Cam()

    class Fmt:
        FMT_RGB888 = "rgb"

    class Format:
        pass

    Format.FMT_RGB888 = "rgb"
    return Mod(), type("F", (), {"Format": Format})()


def test_realtime_camera_publishes_memory_preview_without_jpeg_every_frame(tmp_path):
    """画面快通道：每 preview_interval 发布内存帧（368×276），不逐帧 JPEG 落盘。"""
    state = {"opens": 0, "closes": 0, "reads": 0, "jpeg": 0}
    maix = _fake_camera(state)
    cam = board.RealtimeCamera(
        out_dir=tmp_path, warmup_sec=0, save_interval=1.0,
        preview_interval=0.01, frame_sleep=0.001, _maix=maix).start()
    try:
        assert _wait_for(lambda: cam.status()["preview_seq"] >= 6, timeout=2.0)
        st = cam.status()
        assert st["preview_seq"] >= 6
        assert st["seq"] <= 1, "内存预览不应每帧都编码 JPEG 落盘"
        got = cam.latest_preview()
        assert got is not None and got[0] == st["preview_seq"]
        pimg = got[1]
        assert (pimg._w, pimg._h) == (368, 276), "相机线程应直接缩到 UI 台面尺寸"
        assert state["opens"] == 1
    finally:
        cam.stop()


def test_realtime_camera_dim_keeps_live_sleep_slows_and_wake_fast(tmp_path):
    state = {"opens": 0, "closes": 0, "reads": 0, "jpeg": 0}
    maix = _fake_camera(state)
    cam = board.RealtimeCamera(
        out_dir=tmp_path, warmup_sec=0, save_interval=1.0,
        preview_interval=0.02, frame_sleep=0.0,
        eco_interval=0.12, eco_frame_sleep=0.0,
        sleep_interval=0.45, sleep_frame_sleep=0.0, _maix=maix).start()
    try:
        assert _wait_for(lambda: cam.status()["preview_seq"] >= 2, timeout=1.0)
        # active 段
        t0 = time.time()
        s0 = cam.status()["preview_seq"]
        time.sleep(0.25)
        active_n = cam.status()["preview_seq"] - s0
        # 降亮段：仍持续刷新（不冻结），但频率降低
        cam.set_power_eco(True)
        assert cam.power_state()["interval"] == 0.12
        time.sleep(0.12)
        s1 = cam.status()["preview_seq"]
        time.sleep(0.55)
        dim_n = cam.status()["preview_seq"] - s1
        # 熄屏段：降到 sleep_interval
        cam.set_power_sleep(True)
        assert cam.power_state()["sleep"] is True
        assert cam.power_state()["interval"] == 0.45
        time.sleep(0.2)
        s2 = cam.status()["preview_seq"]
        time.sleep(0.95)
        sleep_n = cam.status()["preview_seq"] - s2
        assert active_n >= 4, active_n
        assert dim_n >= 2, f"降亮态预览不应冻结：{dim_n}"
        assert dim_n < active_n, (dim_n, active_n)
        assert sleep_n <= dim_n, (sleep_n, dim_n)
        # 唤醒：必须立刻给下一帧
        t_wake = time.time()
        s3 = cam.status()["preview_seq"]
        cam.set_power_sleep(False)
        cam.set_power_eco(False)
        assert _wait_for(lambda: cam.status()["preview_seq"] > s3, timeout=0.4), \
            f"唤醒后预览恢复过慢 {time.time() - t_wake:.3f}s"
        assert state["opens"] == 1
    finally:
        cam.stop()


def test_ui_partial_live_render_only_redraws_preview_and_keeps_static_ui():
    ui, disp, _touch = _make_ui()
    ui.page = "patrol"
    ui.summary = "无异常"
    ui.render()
    shown0 = disp.shown
    img1 = object()
    ui.set_live_preview_image(img1, seq=1)
    assert ui.live_preview_img is img1
    assert ui._partial_live_valid is False, "首次拿到预览帧要先整屏 render 建立骨架"
    ui.render()
    assert ui._partial_live_valid is True
    shown1 = disp.shown
    texts_before = list(ui._canvas.texts)
    img2 = object()
    ui.set_live_preview_image(img2, seq=2)
    assert ui.render_live_preview() is True
    assert disp.shown == shown1 + 1
    assert ui._canvas.images and ui._canvas.images[-1][2] is img2
    assert all(t in ui._canvas.texts for t in texts_before), \
        "局部刷新不应清空整屏静态文字"
    # 语音听写/引导卡/退出确认/记录页不适用局部刷新
    ui.voice_state = "listening"
    assert ui.render_live_preview() is False
    ui.voice_state = ""
    ui.first_use_visible = True
    assert ui.render_live_preview() is False
    ui.first_use_visible = False
    ui.page = "audit"
    ui.render()
    assert ui.render_live_preview() is False
    assert shown0 < shown1 <= disp.shown


def test_ui_loop_fast_preview_runs_while_dim_and_does_not_freeze(tmp_path):
    ui, disp, _touch = _make_ui()
    ui.page = "patrol"
    frame = tmp_path / "f.jpg"
    frame.write_bytes(b"fakejpeg")
    q: queue.Queue = queue.Queue()
    preview_state = {"seq": 0}
    eco_calls: list[bool] = []
    sleep_calls: list[bool] = []
    phase = {"dim": False, "dim_seq0": 0, "dim_advanced": False,
             "t0": time.time(), "timed_out": False}

    def live_preview():
        # 模拟 50ms 一帧的内存预览；dim 时相机侧会自行降频，这里仍给新帧用于
        # 验证 UI 条件不会把 dim 当 sleep 冻结。
        seq = int((time.time() - phase["t0"]) / 0.05) + 1
        if seq != preview_state["seq"]:
            preview_state["seq"] = seq
            return seq, object()
        return preview_state["seq"], None

    def need_exit():
        if ui.power_state == "dim":
            if not phase["dim"]:
                phase["dim"] = True
                phase["dim_seq0"] = ui.live_preview_seq
            elif ui.live_preview_seq > phase["dim_seq0"] + 1:
                phase["dim_advanced"] = True
                return True
        if time.time() - phase["t0"] > 3.0:
            phase["timed_out"] = True
            return True
        return False

    board_ui.run_ui_loop(
        ui, lambda t: str(frame),
        lambda p: {"normal": True, "hazards": [], "summary": "无异常",
                   "confidence": "高", "person_present": True},
        targets=TARGETS, log_path=str(tmp_path / "events.jsonl"),
        state=KitchenState(mode="home"), mode="home", interval=999, rounds=0,
        sinks={"log_only": lambda m: None}, need_exit=need_exit,
        live_interval=0.5, live_frame_fn=lambda: str(frame),
        live_preview_fn=live_preview,
        eco_preview_fn=eco_calls.append,
        sleep_preview_fn=sleep_calls.append,
        idle_dim_sec=0.15, idle_sleep_sec=5.0,
    )
    ev = _events(tmp_path / "ui_events.jsonl")
    assert phase["timed_out"] is False
    assert any(e["event"] == "power_dim" for e in ev)
    assert not any(e["event"] == "power_sleep" for e in ev)
    assert phase["dim_advanced"] is True, "降亮态实时预览必须继续刷新"
    assert True in eco_calls and False in eco_calls
    assert True not in sleep_calls, "未进入熄屏时不应调用 sleep_preview_fn(True)"


def test_board_entry_wires_memory_preview_and_sleep_power():
    src = (ROOT / "scripts" / "board_run.py").read_text(encoding="utf-8")
    assert '"live_preview_fn": realtime_cam.latest_preview' in src
    assert '"sleep_preview_fn": realtime_cam.set_power_sleep' in src
    assert '"eco_preview_fn": realtime_cam.set_power_eco' in src
