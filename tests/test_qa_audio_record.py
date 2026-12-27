import json
import time
import wave

from kitchen import qa_audio_record
from kitchen.omni_realtime import InterruptiblePlayer, PacedSpeaker


def _tone(nbytes: int, value: int = 1000) -> bytes:
    return b"".join(int(value).to_bytes(2, "little", signed=True) for _ in range(nbytes // 2))


def test_recorder_wav_frames_and_repeat_summary(tmp_path):
    rec = qa_audio_record.OutputAudioRecorder(tmp_path, label="omni")
    chunk = _tone(4800)
    for _ in range(6):
        rec.recv(chunk, 24000, state="play")
        rec.feed(chunk, 24000, gen=1, pending=0)
    rec.put_done(4800, 3.2, gen=1)
    rec.note("interrupt", dropped=2)
    summary = rec.close()

    assert summary["streams"]["recv"]["repeat_frames"] >= 5
    assert summary["streams"]["recv"]["longest_repeat"] == 6
    assert summary["streams"]["recv"]["stuck_runs"] >= 1
    assert summary["streams"]["out"]["max_put_ms"] == 3.2
    assert summary["events"]["interrupt"] == 1
    with wave.open(str(summary["out_wav"]), "rb") as w:
        assert w.getframerate() == 24000
        assert w.getnchannels() == 1
        assert w.getnframes() == 6 * 2400
    lines = [json.loads(x) for x in open(summary["frames_jsonl"], encoding="utf-8")]
    assert any(x.get("kind") == "put_done" for x in lines)
    assert any(x.get("name") == "interrupt" for x in lines)
    assert len([x for x in lines if x.get("stream") == "recv"]) == 6
    assert json.loads(open(summary["summary_json"], encoding="utf-8").read())["label"] == "omni"


def test_recorder_open_requires_env_or_tracer(tmp_path, monkeypatch):
    monkeypatch.delenv("KITCHEN_QA_AUDIO_DIR", raising=False)
    monkeypatch.delenv("KITCHEN_QA_AUDIO_RECORD", raising=False)
    # 没有 qa_trace 当前 tracer 时默认不开启
    assert qa_audio_record.open_recorder("omni") is None
    monkeypatch.setenv("KITCHEN_QA_AUDIO_DIR", str(tmp_path))
    rec = qa_audio_record.open_recorder("omni")
    assert rec is not None
    rec.note("noop")
    assert rec.close() is None  # 没有帧时不产生空文件
    assert not list(tmp_path.glob("*.wav"))


def test_paced_speaker_records_out_and_put_done(tmp_path):
    class Speaker:
        def __init__(self):
            self.chunks = []

        def put(self, pcm, rate):
            self.chunks.append((len(pcm), rate))

    rec = qa_audio_record.OutputAudioRecorder(tmp_path, label="omni")
    spk = Speaker()
    ps = PacedSpeaker(spk, recorder=rec)
    ps.put(_tone(4800), 24000)
    ps.put(_tone(4800), 24000)
    deadline = time.time() + 2.0
    while len(spk.chunks) < 2 and time.time() < deadline:
        time.sleep(0.02)
    ps.stop()
    rec.close()
    assert spk.chunks == [(4800, 24000), (4800, 24000)]
    lines = [json.loads(x) for x in open(rec.frames_path, encoding="utf-8")]
    assert len([x for x in lines if x.get("stream") == "out" and x.get("kind") != "put_done"]) == 2
    assert len([x for x in lines if x.get("kind") == "put_done"]) == 2


def test_interruptible_player_records_control_events(tmp_path):
    class Speaker:
        def __init__(self):
            self.chunks = []

        def put(self, pcm, rate):
            self.chunks.append((len(pcm), rate))

    class Audio:
        pass

    rec = qa_audio_record.OutputAudioRecorder(tmp_path, label="omni")
    player = InterruptiblePlayer(Audio(), Speaker(), recorder=rec)
    for _ in range(5):
        player.put(_tone(4800), 24000)
    time.sleep(0.05)
    assert player.interrupt() is True
    player.hold(_tone(4800), 24000)
    assert player.resume_suspended() >= 0
    player.discard_suspended()
    player.stop()
    sv = json.loads(open(rec.summary_path, encoding="utf-8").read())
    assert sv["events"].get("interrupt") == 1
    assert sv["events"].get("stop") == 1
    assert sv["events"].get("discard") == 1

def test_resume_splits_large_held_chunk_into_100ms_frames(tmp_path):
    class Speaker:
        def __init__(self):
            self.sizes = []

        def put(self, pcm, rate):
            self.sizes.append(len(pcm))

    class Audio:
        pass

    rec = qa_audio_record.OutputAudioRecorder(tmp_path, label="omni")
    spk = Speaker()
    player = InterruptiblePlayer(Audio(), spk, recorder=rec)
    player.interrupt()
    big = _tone(61440)  # 1.28s @24k，服务端在途大 chunk
    player.hold(big, 24000)
    assert player.resume_suspended() == 1
    deadline = time.time() + 3.0
    while sum(spk.sizes) < len(big) and time.time() < deadline:
        time.sleep(0.05)
    player.stop()
    rec.close()
    assert sum(spk.sizes) == len(big)
    assert max(spk.sizes) <= 4800 and len(spk.sizes) == 13, f"resume 后应切成 ≤100ms 帧，实际 {spk.sizes}"


def test_paced_speaker_anchors_grid_no_cumulative_drift(tmp_path):
    """100ms 帧必须按 100ms 网格喂，不能每帧把调度过冲累加进去。"""
    class Speaker:
        def __init__(self):
            self.ts = []

        def put(self, pcm, rate):
            self.ts.append(time.monotonic())

    spk = Speaker()
    ps = PacedSpeaker(spk)
    for _ in range(12):
        ps.put(_tone(4800), 24000)
    deadline = time.time() + 3.0
    while len(spk.ts) < 12 and time.time() < deadline:
        time.sleep(0.02)
    ps.stop()
    assert len(spk.ts) == 12
    wall = spk.ts[-1] - spk.ts[0]
    assert 1.02 <= wall <= 1.20, f"12×100ms 帧应按 ~1.1s 网格喂完，实际 {wall:.3f}s"


def test_paced_speaker_prebuffer_delays_new_burst_and_fast_resume_is_immediate():
    class Speaker:
        def __init__(self):
            self.ts = []

        def put(self, pcm, rate):
            self.ts.append(time.monotonic())

    spk = Speaker()
    ps = PacedSpeaker(spk, prebuffer_s=0.15)
    t0 = time.monotonic()
    ps.put(_tone(4800), 24000)
    deadline = time.time() + 1.0
    while not spk.ts and time.time() < deadline:
        time.sleep(0.01)
    t_first = spk.ts[0] - t0
    ps.stop()
    assert t_first >= 0.12, f"新回答首帧应预缓冲 150ms，实际 {t_first:.3f}s"

    spk2 = Speaker()
    ps2 = PacedSpeaker(spk2, prebuffer_s=0.5)
    t1 = time.monotonic()
    ps2.put(_tone(4800), 24000, fast=True)
    deadline = time.time() + 0.5
    while not spk2.ts and time.time() < deadline:
        time.sleep(0.01)
    t_fast = spk2.ts[0] - t1
    ps2.stop()
    assert t_fast < 0.1, f"打断恢复 fast 路径不应再等预缓冲，实际 {t_fast:.3f}s"


def test_paced_speaker_put_central_slicing_any_large_chunk():
    """防回归：任意调用方直接 put 1s+ 大 chunk，也必须在 _run 前统一成 ≤100ms 帧。"""
    class Speaker:
        def __init__(self):
            self.sizes = []

        def put(self, pcm, rate):
            self.sizes.append(len(pcm))

    spk = Speaker()
    ps = PacedSpeaker(spk)
    big = _tone(61440)  # 1.28s @24k
    ps.put(big, 24000)
    deadline = time.time() + 3.0
    while sum(spk.sizes) < len(big) and time.time() < deadline:
        time.sleep(0.03)
    ps.stop()
    assert sum(spk.sizes) == len(big)
    assert max(spk.sizes) <= 4800 and len(spk.sizes) == 13, spk.sizes


def test_flush_wakes_prebuffer_sleep_and_fast_resume_plays_immediately():
    class Speaker:
        def __init__(self):
            self.ts = []

        def put(self, pcm, rate):
            self.ts.append((time.monotonic(), len(pcm)))

    spk = Speaker()
    ps = PacedSpeaker(spk, prebuffer_s=1.0)
    ps.put(_tone(4800), 24000)
    time.sleep(0.05)
    assert spk.ts == []
    assert ps.playing() is True  # 预缓冲等待期间必须仍算 playing
    t0 = time.monotonic()
    ps.flush()
    ps.put(_tone(4800), 24000, fast=True)
    deadline = time.time() + 0.5
    while not spk.ts and time.time() < deadline:
        time.sleep(0.01)
    ps.stop()
    assert spk.ts, "flush 应唤醒预缓冲等待，fast 恢复帧应立即播放"
    assert spk.ts[0][0] - t0 < 0.25, f"flush 未能唤醒预缓冲等待：{spk.ts[0][0] - t0:.3f}s"


def test_paced_speaker_stale_flush_does_not_skip_new_answer_prebuffer():
    """首问 force_listen 前 player.interrupt() 会 flush；不能让残留 _wake 吞掉新回答预缓冲。"""
    class Speaker:
        def __init__(self):
            self.ts = []

        def put(self, pcm, rate):
            self.ts.append(time.monotonic())

    spk = Speaker()
    ps = PacedSpeaker(spk, prebuffer_s=0.2)
    ps.flush()          # 会话启动时清欢迎语，尚无音频
    t0 = time.monotonic()
    ps.put(_tone(4800), 24000)
    deadline = time.time() + 1.0
    while not spk.ts and time.time() < deadline:
        time.sleep(0.01)
    ps.stop()
    assert spk.ts, "新回答首帧应播放"
    delay = spk.ts[0] - t0
    assert delay >= 0.16, f"残留 flush 唤醒导致预缓冲被跳过：{delay:.3f}s"


def test_interruptible_player_drop_pending_does_not_record_interrupt_event(tmp_path):
    class Speaker:
        def __init__(self):
            self.puts = 0

        def put(self, pcm, rate):
            self.puts += 1

    class Audio:
        pass

    rec = qa_audio_record.OutputAudioRecorder(tmp_path, label="omni")
    spk = Speaker()
    player = InterruptiblePlayer(Audio(), spk, recorder=rec, prebuffer_s=0.0)
    for _ in range(6):
        player.put(_tone(4800), 24000)
    deadline = time.time() + 1.0
    while spk.puts < 1 and time.time() < deadline:
        time.sleep(0.01)
    assert spk.puts >= 1, "至少先喂一帧，让录制文件落盘"
    assert player.drop_pending() >= 1
    player.stop()
    rec.close()
    sv = json.loads(open(rec.summary_path, encoding="utf-8").read())
    assert "interrupt" not in sv["events"], "启动清欢迎语不应被记成用户打断"
