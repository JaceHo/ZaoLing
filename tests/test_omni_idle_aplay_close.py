"""语音回答播完后 aplay 必须退出空闲 XRUN，避免 DAC 常开周期「滋」声。"""
from __future__ import annotations

import threading
import time

from kitchen import omni_aec


def _vendor_min_src() -> str:
    """含 Speaker 关键锚点的最小官方 audio_io 片段（与真板 5.x 结构一致）。"""
    return '''
class Speaker:
    def __init__(self):
        self._play_until = 0.0
        self._last_activity = 0.0
        self._dropped = 0
        self._last_play_end = 0.0    # 上一块 play() 返回时刻（块间隙埋点用）
        self._far_wall: float | None = None   # far 保活基准（上次覆盖到的墙钟）
        self._proc = None
        self._device_rate = None
        self._idle_since = 0.0
        self._gate_lock = threading.Lock()

    def __init_proc(self):
        try:
            self._proc = subprocess.Popen(
                ["aplay", "-q", "-D", "plughw:0,1", "-r", str(target),
                 "-f", "S16_LE", "-c", "1"],
                stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL)
        except Exception:
            pass

    def _loop(self):
        while not self._closed:
            try:
                pcm16, rate = self._q.get(timeout=0.1)
            except queue.Empty:
                self._far_keepalive()
                continue
            if pcm16 is None:
                break
            try:
                self._ensure_player(rate)
                if self._device_rate is None:
                    self._far_keepalive()
                    continue
            except Exception:
                pass

    def _xform(self, pcm16: bytes, fade: bool) -> bytes:
        return pcm16
'''


def test_patch_audio_io_adds_idle_close_and_compiles():
    src = _vendor_min_src()
    out = omni_aec.patch_audio_io_source(src)
    assert out is not None
    assert "-B\", \"120000\", \"-F\", \"30000\"" in out
    assert "def _idle_audio_tick" in out
    assert "self._idle_audio_tick()\n                self._far_keepalive()" in out
    assert "self._idle_since = 0.0\n            try:\n                self._ensure_player" in out
    compile(out, "audio_io.py", "exec")
    # 幂等
    assert omni_aec.patch_audio_io_source(out) == out


def test_patch_audio_io_rejects_unknown_version():
    assert omni_aec.patch_audio_io_source("class X: pass\n") is None
    # 缺少空闲关闭锚点时仍保留低延迟修补，不破坏语音链路
    no_idle = _vendor_min_src().replace(
        "                self._far_keepalive()\n                continue",
        "                pass\n                continue")
    out = omni_aec.patch_audio_io_source(no_idle)
    assert out is not None and "-B\", \"120000\"" in out
    assert "def _idle_audio_tick" not in out


class _FakeStdin:
    closed = False

    def close(self):
        self.closed = True


class _FakeProc:
    def __init__(self):
        self.stdin = _FakeStdin()
        self.waited = []
        self.terminated = False

    def wait(self, timeout=None):
        self.waited.append(timeout)
        return 0

    def terminate(self):
        self.terminated = True

    def kill(self):
        self.terminated = True


def _patched_speaker_cls():
    out = omni_aec.patch_audio_io_source(_vendor_min_src())
    ns: dict = {"__name__": "vendor_audio_io", "__package__": "device.o5_vendor",
                "time": time, "threading": threading}
    exec(compile(out, "audio_io.py", "exec"), ns)
    return ns["Speaker"]


def test_idle_tick_grace_feeds_zero_pcm_not_audio_and_keeps_proc():
    sp = _patched_speaker_cls()()
    proc = _FakeProc()
    written = []
    sp._proc = proc
    sp._device_rate = 24000
    sp._play_until = time.monotonic() - 1.0
    sp._idle_since = time.monotonic()
    sp._write_audio = lambda data: written.append(data) or None
    sp._idle_audio_tick()
    assert written and set(written[0]) == {0}
    assert len(written[0]) == int(24000 * 0.08) * 2
    assert sp._proc is proc
    assert not proc.stdin.closed


def test_idle_tick_closes_aplay_after_idle_grace():
    sp = _patched_speaker_cls()()
    proc = _FakeProc()
    sp._proc = proc
    sp._device_rate = 24000
    sp._play_until = time.monotonic() - 1.0
    sp._idle_since = time.monotonic() - 1.0
    sp._idle_audio_tick()
    assert sp._proc is None
    assert sp._device_rate is None
    assert proc.stdin.closed is True
    assert proc.waited == [0.8]
    assert proc.terminated is False


def test_idle_tick_waits_while_audio_still_draining():
    sp = _patched_speaker_cls()()
    proc = _FakeProc()
    sp._proc = proc
    sp._device_rate = 24000
    sp._play_until = time.monotonic() + 5.0
    sp._idle_audio_tick()
    assert sp._proc is proc
    assert not proc.stdin.closed
    assert sp._idle_since == 0.0