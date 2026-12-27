#!/usr/bin/env python3
"""回答卡顿修复回归：探针门控、流式音频预缓冲、真实首问语音、AEC 时钟异常兜底。"""
from __future__ import annotations

import asyncio
import math
import queue
import struct
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from kitchen import board, board_ui, omni_aec, omni_realtime  # noqa: E402


def test_omni_config_probe_off_by_default_and_env_override(monkeypatch):
    cfg = omni_realtime.OmniConfig()
    assert cfg.barge_probe_s == 0.0
    assert cfg.audio_prebuffer_s > 0.3
    monkeypatch.delenv("KITCHEN_OMNI_BARGE_PROBE_S", raising=False)
    monkeypatch.delenv("KITCHEN_OMNI_AUDIO_PREBUFFER_S", raising=False)
    default = omni_realtime.OmniConfig.from_settings("qa")
    assert default.barge_probe_s == 0.0
    monkeypatch.setenv("KITCHEN_OMNI_BARGE_PROBE_S", "1.5")
    monkeypatch.setenv("KITCHEN_OMNI_AUDIO_PREBUFFER_S", "0.4")
    tuned = omni_realtime.OmniConfig.from_settings("qa")
    assert tuned.barge_probe_s == 1.5
    assert tuned.audio_prebuffer_s == 0.4


def test_realtime_engine_default_does_not_emit_probe_source_guard():
    import inspect
    src = inspect.getsource(omni_realtime.RealtimeEngine.run)
    assert "barge_probe_s" in src
    assert "if _probe_s > 0.0:" in src
    assert "_aec_obj.stats()" in src[src.index("if _probe_s > 0.0:"):]


def test_paced_speaker_prebuffer_holds_then_flushes():
    class Collect:
        def __init__(self):
            self.puts: list[tuple[float, bytes, int]] = []

        def put(self, pcm, rate):
            self.puts.append((time.monotonic(), bytes(pcm), int(rate)))

    sp = Collect()
    player = omni_realtime.PacedSpeaker(sp, prebuffer_s=0.3,
                                        max_prebuffer_wait_s=1.0)
    chunk = b"\x01\x00" * 1200          # 50ms @ 24k
    t0 = time.monotonic()
    player.put(chunk, 24000)
    time.sleep(0.12)
    assert not sp.puts, "预缓冲未满且无 flush 时不应立刻开播"
    player.put(chunk, 24000)
    player.put(chunk, 24000)
    player.put(chunk, 24000)            # 累计 200ms 仍不足 0.3s
    time.sleep(0.05)
    assert not sp.puts
    player.flush()
    assert _wait(lambda: len(sp.puts) >= 1, 0.3)
    assert sp.puts[0][0] - t0 >= 0.1
    player.stop()
    assert not player._thread.is_alive()


def test_paced_speaker_prebuffer_auto_starts_after_max_wait():
    class Collect:
        def __init__(self):
            self.puts: list[tuple[float, bytes]] = []

        def put(self, pcm, rate):
            self.puts.append((time.monotonic(), bytes(pcm)))

    sp = Collect()
    player = omni_realtime.PacedSpeaker(sp, prebuffer_s=5.0,
                                        max_prebuffer_wait_s=0.12)
    t0 = time.monotonic()
    player.put(b"\x01\x00" * 480, 24000)   # 20ms，远小于 5s 预缓冲
    assert _wait(lambda: len(sp.puts) >= 1, 0.6)
    assert sp.puts[0][0] - t0 >= 0.08
    player.stop()


def test_aec_resync_patch_guards_ring_write_shape_error():
    src = (
        "class S:\n"
        "    def _env_xcorr(self, near_end):\n"
        "        tip = min(self._far_n, near_end)\n"
        "        return tip\n"
        "    def resync(self, gap_seconds):\n"
        "        n = int(gap_seconds * self.sample_rate)\n"
        "        if n <= 0:\n"
        "            return\n"
        "        with self._lock():\n"
        "            self._ring_write(self._near_ring, self._near_n,\n"
        "                             np.zeros(n, np.float32))\n"
        "            self._near_n += n\n"
    )
    out = omni_aec.patch_subband_source(src)
    assert out is not None
    assert "except Exception:" in out
    assert "self._near_ring[:] = 0" in out
    assert "self._near_n += n" in out
    # 模拟官方 _ring_write 对超长 gap 抛 shape ValueError，resync 不应把异常抛给采集线程
    ns = {"np": __import__("numpy")}
    start = out.index("class S:")
    exec(compile(out[start:], "patched_aec", "exec"), ns)  # noqa: S102
    obj = ns["S"]()

    class _Lock:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    class _Ring:
        def __init__(self):
            self.zeroed = False

        def __setitem__(self, key, val):
            self.zeroed = True

    obj.sample_rate = 16000
    obj._far_n = 70000
    obj._near_n = 1000
    obj._lock = lambda: _Lock()
    obj._near_ring = _Ring()

    def _boom(ring, pos, data):
        raise ValueError("could not broadcast input array from shape (67200,) into shape (3810,)")

    obj._ring_write = _boom
    obj.resync(4.2)
    assert obj._near_ring.zeroed is True
    assert obj._near_n == 68200


def test_trim_speech_pcm16_removes_leading_trailing_silence():
    sr = 16000
    silence = b"\x00\x00" * (sr // 2)
    tone = b"".join(
        struct.pack("<h", int(12000 * math.sin(2 * math.pi * 440 * i / sr)))
        for i in range(sr))          # 1s 语音级能量
    trimmed = board.trim_speech_pcm16(silence + tone + silence)
    assert trimmed
    assert len(trimmed) < (sr // 2 + sr + sr // 2) * 2
    assert len(trimmed) >= sr * 2 * 0.9
    assert board.trim_speech_pcm16(silence + b"\x00" * 1000) == b""


def test_engine_initial_pcm_skips_tts_synthesis():
    async def scenario():
        called = []
        cfg = omni_realtime.OmniConfig(initial_audio=True)
        eng = omni_realtime.RealtimeEngine(
            config=cfg, frame_fn=None, audio_factory=None,
            initial_question="西红柿炒鸡蛋需要炒多久",
            initial_pcm=b"\x00\x00\x80\x3f" * 1600,
            initial_audio_fn=lambda q: called.append(q) or b"tts",
        )
        fut = eng._start_initial_audio()
        assert fut is not None and fut.done()
        assert fut.result() == b"\x00\x00\x80\x3f" * 1600
        assert called == [], "有真实首问 PCM 时不能再去合成 TTS"
        assert eng._initial_audio_source == "user"

    asyncio.run(scenario())


def _wait(pred, timeout: float) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if pred():
            return True
        time.sleep(0.01)
    return pred()


def test_ui_voice_wake_passes_watch_pcm_to_omni(tmp_path):
    from test_recipe_voice_sota_p0_p1 import (
        _base_kwargs, _make_ui, _press, _recipe_ready,
    )
    pcm = b"\x10\x00" * 16000
    ui, touch = _make_ui()
    ui.omni_available = True
    _recipe_ready(ui)
    touch.events = _press(ui.button_rects()["recipe_step"])
    q: queue.Queue = queue.Queue()
    started = []
    state = {"sent": False, "t0": time.time()}

    def start_fn(ctx):
        started.append(dict(ctx))
        return {"ok": True, "session_id": 31, "mode": "inline"}

    def live():
        if not state["sent"]:
            if not (ui.cook is not None and ui.cook_step):
                return None
            q.put("小灵，西红柿炒鸡蛋需要炒多久")
            state["sent"] = True
        return None

    def done():
        return bool(started) or time.time() - state["t0"] > 8.0

    board_ui.run_ui_loop(
        ui, lambda t: "", lambda p: {"normal": True},
        need_exit=done,
        **_base_kwargs(
            tmp_path, live_frame_fn=live, voice_queue=q,
            watch_pcm_fn=lambda: pcm,
            sinks={"voice_callout": lambda m: None, "log_only": lambda m: None},
            omni_start_fn=start_fn, omni_stop_fn=lambda: None,
        ),
    )
    assert started, "应触发语音模式"
    assert started[0]["initial_question"] == "西红柿炒鸡蛋需要炒多久"
    assert started[0].get("initial_pcm") == omni_realtime.pcm16_to_float16k(pcm)

def test_realtime_camera_voice_priority_throttles_preview_and_restores(tmp_path):
    """语音模式把相机预览降到 ~1fps，退出立即恢复：音频线程不再被 7fps 预览抢 GIL。"""
    from test_live_preview_smooth import _fake_camera, _wait_for
    state = {"opens": 0, "closes": 0, "reads": 0, "jpeg": 0}
    cam = board.RealtimeCamera(
        out_dir=tmp_path, warmup_sec=0, save_interval=1.0,
        preview_interval=0.02, frame_sleep=0.0, _maix=_fake_camera(state)).start()
    try:
        assert _wait_for(lambda: cam.status()["preview_seq"] >= 2, timeout=1.0)
        cam.set_voice_priority(True)
        assert cam.power_state()["voice_priority"] is True
        assert cam.power_state()["interval"] >= 1.0
        time.sleep(0.12)
        s0 = cam.status()["preview_seq"]
        time.sleep(1.1)
        voice_n = cam.status()["preview_seq"] - s0
        assert 1 <= voice_n <= 2, f"语音优先期预览应约 1fps，实际 {voice_n}"
        # 退出语音：立刻唤醒并回到高频预览
        s1 = cam.status()["preview_seq"]
        cam.set_voice_priority(False)
        assert cam.power_state()["voice_priority"] is False
        assert _wait_for(lambda: cam.status()["preview_seq"] > s1, timeout=0.35)
        time.sleep(0.2)
        assert cam.status()["preview_seq"] - s1 >= 4
        assert state["opens"] == 1
    finally:
        cam.stop()


def test_omni_active_ui_render_is_coalesced_and_priority_switch_wired(tmp_path):
    """Omni 文本流不能每片整屏重绘；相机优先回调随进入/退出切换。"""
    from test_recipe_voice_sota_p0_p1 import _base_kwargs, _make_ui, _press
    ui, touch = _make_ui()
    ui.omni_available = True
    shows = {"n": 0}
    _orig_show = ui._disp.show
    ui._disp.show = lambda c: (shows.__setitem__("n", shows["n"] + 1), _orig_show(c))[1]
    touch.events = _press(ui.button_rects()["voice_btn"])
    prio, started = [], []
    t0 = time.time()

    def burst(on_event):
        for i in range(24):
            time.sleep(0.03)
            on_event(61, "text", {"text": f"流式文本片段{i}"})
        on_event(61, "stopped", {})

    def start_fn(ctx):
        started.append(dict(ctx))
        ctx["on_event"](61, "ready", {})
        threading.Thread(target=burst, args=(ctx["on_event"],), daemon=True).start()
        return {"ok": True, "session_id": 61, "mode": "inline"}

    board_ui.run_ui_loop(
        ui, lambda t: "", lambda p: {"normal": True},
        need_exit=lambda: (bool(prio) and False in prio) or time.time() - t0 > 3.0,
        **_base_kwargs(
            tmp_path, voice_mode_button=True, first_use_guide=False,
            live_interval=0.0, live_frame_fn=None,
            sinks={"voice_callout": lambda m: None, "log_only": lambda m: None},
            voice_priority_fn=prio.append,
            omni_start_fn=start_fn, omni_stop_fn=lambda: None,
        ),
    )
    assert started, "应进入语音模式"
    assert prio == [True, False], f"语音优先回调应随进入/退出切换：{prio}"
    # 旧实现 24 个片段 + 0.2s 轮询全屏会重绘 25+ 次；合并节流后应 < 10 次
    assert 1 <= shows["n"] <= 10, f"Omni 活跃期整屏重绘过多：{shows['n']}"


def test_barge_vad_idle_feed_skips_rms_work(monkeypatch):
    """非播放期 20ms 回调不再做 numpy RMS/门限计算（音频线程 GIL 让给采集）。"""
    from kitchen import omni_barge
    vad = omni_barge.BargeVad()
    calls = {"n": 0}
    orig = omni_barge.pcm16_rms

    def counted(x):
        calls["n"] += 1
        return orig(x)

    monkeypatch.setattr(omni_barge, "pcm16_rms", counted)
    chunk = b"\x10\x00" * 320
    assert vad.feed(chunk, playing=False) is None
    assert vad.feed(chunk, playing=False) is None
    assert calls["n"] == 0
    assert omni_realtime.OmniConfig().audio_prebuffer_s >= 0.8
