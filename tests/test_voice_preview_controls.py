#!/usr/bin/env python3
"""管理台「硬件状态与参数 → 音色」测试播放按钮与试听接口回归。

覆盖：
- 试听 VoiceProfile 与运行时规则一致：默认巡检音色继承 qa 参考音频，换音色丢弃；
- GET /api/voice/preview.wav 合成固定自介句、按音色缓存、不修改 household.json；
- HTML 含两个「测试播放」按钮 + audio 播放器 + 试听句；
- 参数错误 400、TTS 失败 502 中文提示、无临时/坏缓存残留；
- 点击预览的是下拉框当前选择（未保存也可试听）。
"""
from __future__ import annotations

import io
import json
import sys
import threading
import urllib.error
import urllib.parse
import urllib.request
import wave
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from kitchen import console, household_presets, voice_profiles  # noqa: E402


def _write_wav(path: Path, *, seconds: float = 0.08, freq: float = 440.0,
               streaming: bool = False) -> None:
    rate = 16000
    n = max(1, int(rate * seconds))
    import math
    import struct
    frames = b"".join(
        struct.pack("<h", int(0.2 * 32767 * math.sin(2 * math.pi * freq * i / rate)))
        for i in range(n))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(frames)
    if streaming:
        # 模拟 MAP VoxCPM2 的流式 WAV：RIFF/data 长度都是 0xFFFFFFFF 占位
        raw = bytearray(path.read_bytes())
        raw[4:8] = b"\xff\xff\xff\xff"
        data_pos = raw.index(b"data")
        raw[data_pos + 4:data_pos + 8] = b"\xff\xff\xff\xff"
        path.write_bytes(bytes(raw))


class _Server:
    def __init__(self, data_dir: Path, *, token: str = ""):
        self.srv = console.make_server(
            "127.0.0.1", 0, data_dir=data_dir,
            recipes_path=ROOT / "kitchen" / "recipes.json",
            now_fn=lambda: 1766380000.0, token=token)
        self.port = self.srv.server_address[1]
        self.thread = threading.Thread(target=self.srv.serve_forever, daemon=True)
        self.thread.start()

    def url(self, path: str) -> str:
        return f"http://127.0.0.1:{self.port}{path}"

    def get(self, path: str, *, headers: dict | None = None):
        req = urllib.request.Request(self.url(path), headers=headers or {})
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                return r.status, dict(r.headers), r.read()
        except urllib.error.HTTPError as e:
            return e.code, dict(e.headers), e.read()

    def close(self):
        self.srv.shutdown()
        self.srv.server_close()


@pytest.fixture()
def qa_env(monkeypatch, tmp_path):
    monkeypatch.setenv("KITCHEN_ENV", "qa")
    monkeypatch.delenv("KITCHEN_HOUSEHOLD_DIR", raising=False)
    monkeypatch.delenv("KITCHEN_HOUSEHOLD_FILE", raising=False)
    monkeypatch.delenv("KITCHEN_VOICE_PATROL_INSTRUCTION", raising=False)
    monkeypatch.delenv("KITCHEN_VOICE_RECIPE_INSTRUCTION", raising=False)
    monkeypatch.delenv("KITCHEN_VOICE_PATROL_REFERENCE_AUDIO", raising=False)
    monkeypatch.delenv("KITCHEN_VOICE_RECIPE_REFERENCE_AUDIO", raising=False)
    return tmp_path


def test_preview_voice_profile_ref_and_instruction_rules(qa_env):
    # 默认巡检男声：保留 qa 配置的参考音频（和运行时播报一致）
    dp = voice_profiles.preview_voice_profile("patrol", "patrol_male_steady")
    assert dp.id == "patrol_male_steady" and dp.label == "沉稳男声"
    assert dp.reference_audio.endswith("assets/voice_refs/patrol_male_steady_16k.wav")
    assert "沉稳" in dp.instruction

    # 非默认男声：不继承默认参考音频，否则会锁死说话人 / 并发气声，听不出换音色
    cp = voice_profiles.preview_voice_profile("patrol", "patrol_male_clear")
    assert cp.id == "patrol_male_clear" and cp.label == "清亮男声"
    assert cp.reference_audio == ""
    assert "清亮" in cp.instruction
    assert voice_profiles.apply_profile_instruction("你好", cp).startswith("(清亮")

    rw = voice_profiles.preview_voice_profile("recipe", "recipe_female_warm")
    assert rw.id == "recipe_female_warm" and "温柔" in rw.instruction
    rl = voice_profiles.preview_voice_profile("recipe", "recipe_female_lively")
    assert rl.label == "活泼女声" and "活泼" in rl.instruction

    # 非法/跨模式音色 id 拒绝（不能拿菜谱女声给巡检试听）
    with pytest.raises(ValueError):
        voice_profiles.preview_voice_profile("patrol", "recipe_female_warm")
    with pytest.raises(ValueError):
        voice_profiles.preview_voice_profile("recipe", "nope")


def test_voice_preview_endpoint_html_cache_and_no_household_mutation(qa_env, monkeypatch):
    data_dir = qa_env
    # 预先写入一份 household，验证预览不修改它
    household_presets.apply_preset(data_dir, "demo", now=1700000000)
    hh_file = data_dir / "household.json"
    hh_before = hh_file.read_bytes()

    calls: list[dict] = []

    def fake_synth(text: str, out_wav, profile):
        calls.append({
            "text": str(text), "voice_id": profile.id,
            "instruction": profile.instruction,
            "reference_audio": profile.reference_audio,
            "out": str(out_wav),
        })
        _write_wav(Path(out_wav), freq=300.0 + len(calls) * 80, streaming=True)
        return str(out_wav)

    monkeypatch.setattr(console, "_synthesize_voice_preview", fake_synth)
    srv = _Server(data_dir)
    try:
        st, headers, html_b = srv.get("/")
        html = html_b.decode("utf-8")
        assert st == 200
        for needle in (
                'id="btnVoicePatrolPreview"', 'id="btnVoiceRecipePreview"',
                "onclick=\"previewVoice('patrol')\"",
                "onclick=\"previewVoice('recipe')\"",
                'id="hwVoicePatrolAudio"', 'id="hwVoiceRecipeAudio"',
                'class="hw-voice-preview" controls', "测试播放",
                "你好，我是小灵，你的厨房助理。",
                "/api/voice/preview.wav", "function previewVoice("):
            assert needle in html, needle

        st, _, body = srv.get("/api/notify")
        assert st == 200
        notify = json.loads(body)
        assert notify["voice_preview_text"] == console.VOICE_PREVIEW_TEXT
        assert notify["voice_preview_text"] == "你好，我是小灵，你的厨房助理。"
        for mode in ("patrol", "recipe"):
            for opt in notify["voice_options"][mode]:
                assert opt["id"] and opt["label"]

        # 选一个未保存的男声：第一次合成，使用该音色 instruction 前缀、不带默认 ref
        q = urllib.parse.urlencode({"mode": "patrol", "voice_id": "patrol_male_clear"})
        st, hdr, wav1 = srv.get("/api/voice/preview.wav?" + q)
        assert st == 200
        assert hdr.get("Content-Type", "").startswith("audio/wav")
        assert hdr.get("X-Voice-Preview-Cache") == "miss"
        assert wav1[:4] == b"RIFF" and wav1[8:12] == b"WAVE" and len(wav1) > 44
        # 流式占位长度必须回填为真实字节数，浏览器 <audio> 才能正确显示时长/拖动
        assert int.from_bytes(wav1[4:8], "little") == len(wav1) - 8
        data_pos = wav1.index(b"data")
        assert int.from_bytes(wav1[data_pos + 4:data_pos + 8], "little") == len(wav1) - data_pos - 8
        with wave.open(io.BytesIO(wav1), "rb") as w:
            assert w.getframerate() == 16000
            assert 0.05 < w.getnframes() / w.getframerate() < 0.2
        assert len(calls) == 1
        c0 = calls[0]
        assert c0["voice_id"] == "patrol_male_clear"
        assert c0["reference_audio"] == ""
        # 合成入口收到固定自介句 + 所选音的 VoiceProfile（前缀/参考音频规则由
        # _synthesize_voice_preview 统一处理，下面单测覆盖）
        assert c0["text"] == console.VOICE_PREVIEW_TEXT

        # 第二次同音色：命中缓存，不再合成
        st, hdr, wav2 = srv.get("/api/voice/preview.wav?" + q)
        assert st == 200 and hdr.get("X-Voice-Preview-Cache") == "hit"
        assert wav2 == wav1 and len(calls) == 1

        # 默认巡检男声：走 qa 参考音频，只送纯文本（不叠 Voice Design 前缀）
        q2 = urllib.parse.urlencode({"mode": "patrol", "voice_id": "patrol_male_steady"})
        st, hdr, wav3 = srv.get("/api/voice/preview.wav?" + q2)
        assert st == 200 and hdr.get("X-Voice-Preview-Cache") == "miss"
        assert len(calls) == 2
        c1 = calls[1]
        assert c1["voice_id"] == "patrol_male_steady"
        assert c1["reference_audio"].endswith("patrol_male_steady_16k.wav")
        assert c1["text"] == console.VOICE_PREVIEW_TEXT

        # 切到女声（未保存）：有新 instruction，不串男声缓存
        q3 = urllib.parse.urlencode({"mode": "recipe", "voice_id": "recipe_female_lively"})
        st, _, wav4 = srv.get("/api/voice/preview.wav?" + q3)
        assert st == 200 and len(calls) == 3
        c2 = calls[2]
        assert c2["voice_id"] == "recipe_female_lively"
        assert "活泼" in c2["instruction"]
        assert c2["text"] == console.VOICE_PREVIEW_TEXT

        # 预览绝不修改 household.json，也不会写进 data 以外的路径
        assert hh_file.read_bytes() == hh_before
        cache_files = sorted((data_dir / "voice_preview").glob("*.wav"))
        assert len(cache_files) == 3
        assert all(not p.name.startswith(".") for p in cache_files)
        assert not list((data_dir / "voice_preview").glob("*.tmp"))

        # 参数错误：400 中文错误；跨模式 id 同样 400
        st, _, b = srv.get("/api/voice/preview.wav?mode=bogus&voice_id=patrol_male_clear")
        assert st == 400 and json.loads(b)["ok"] is False
        st, _, b = srv.get("/api/voice/preview.wav?mode=patrol&voice_id=recipe_female_warm")
        assert st == 400 and "音色" in json.loads(b)["error"]
        st, _, b = srv.get("/api/voice/preview.wav?mode=recipe&voice_id=")
        assert st == 400 and json.loads(b)["ok"] is False
    finally:
        srv.close()


def test_voice_preview_auth_token_and_failure_cleanup(qa_env, monkeypatch):
    data_dir = qa_env
    calls = {"n": 0}

    def fail_synth(text, out_wav, profile):
        calls["n"] += 1
        raise TimeoutError("upstream timed out")

    monkeypatch.setattr(console, "_synthesize_voice_preview", fail_synth)
    srv = _Server(data_dir, token="secret-token")
    try:
        q = urllib.parse.urlencode({"mode": "recipe", "voice_id": "recipe_female_warm"})
        # 未带 token：401
        st, _, _ = srv.get("/api/voice/preview.wav?" + q)
        assert st == 401
        # 查询参数 token 可用；失败 → 502 中文超时提示
        st, _, b = srv.get("/api/voice/preview.wav?" + q + "&token=secret-token")
        assert st == 502
        err = json.loads(b)["error"]
        assert "超时" in err and "MAP" not in err
        assert calls["n"] == 1
        # 失败不留坏缓存/临时文件
        cache_dir = data_dir / "voice_preview"
        leftovers = list(cache_dir.glob("*")) if cache_dir.exists() else []
        assert leftovers == []

        # 失败后仍可恢复正常：换一个正常 synth，同一个音色重新合成成功
        def ok_synth(text, out_wav, profile):
            calls["n"] += 1
            _write_wav(Path(out_wav), freq=520.0)
            return str(out_wav)

        monkeypatch.setattr(console, "_synthesize_voice_preview", ok_synth)
        st, _, wav = srv.get("/api/voice/preview.wav?" + q + "&token=secret-token")
        assert st == 200 and wav[:4] == b"RIFF" and calls["n"] == 2
        assert len(list(cache_dir.glob("*.wav"))) == 1
    finally:
        srv.close()


def test_synthesize_voice_preview_matches_runtime_instruction_and_ref_rules(
        qa_env, monkeypatch, tmp_path):
    from kitchen import board

    monkeypatch.delenv("KITCHEN_VOICE_TTS", raising=False)
    captured: list[tuple[str, dict]] = []

    def fake_map_speech(text, out_wav, **kwargs):
        captured.append((str(text), dict(kwargs)))
        _write_wav(Path(out_wav), freq=450.0)
        return str(out_wav)

    monkeypatch.setattr(board, "synthesize_speech", fake_map_speech)

    # 非默认男声：Voice Design 前缀 + 所选 instruction，不带默认 ref_audio
    cp = voice_profiles.preview_voice_profile("patrol", "patrol_male_clear")
    console._synthesize_voice_preview(
        console.VOICE_PREVIEW_TEXT, tmp_path / "a.wav", cp)
    assert len(captured) == 1
    text1, kw1 = captured[0]
    assert text1 == f"{cp.instruction} {console.VOICE_PREVIEW_TEXT}"
    assert text1.startswith("(清亮自然")
    assert "reference_audio" not in kw1
    assert kw1["timeout"] == console.VOICE_PREVIEW_TIMEOUT_SEC

    # 默认巡检男声（qa 配了参考音频）：纯文本 + ref_audio（与运行时 VoiceSink 一致）
    dp = voice_profiles.preview_voice_profile("patrol", "patrol_male_steady")
    console._synthesize_voice_preview(
        console.VOICE_PREVIEW_TEXT, tmp_path / "b.wav", dp)
    assert len(captured) == 2
    text2, kw2 = captured[1]
    assert text2 == console.VOICE_PREVIEW_TEXT
    assert kw2["reference_audio"].endswith("patrol_male_steady_16k.wav")

    # 女声：用女声 instruction，不串男声
    rl = voice_profiles.preview_voice_profile("recipe", "recipe_female_lively")
    console._synthesize_voice_preview(
        console.VOICE_PREVIEW_TEXT, tmp_path / "c.wav", rl)
    text3, kw3 = captured[2]
    assert text3 == f"{rl.instruction} {console.VOICE_PREVIEW_TEXT}"
    assert text3.startswith("(活泼亲切")
    assert "reference_audio" not in kw3


def test_synthesize_voice_preview_dev_local_voxcpm2_backend(
        monkeypatch, tmp_path):
    from kitchen import local_voice

    monkeypatch.setenv("KITCHEN_ENV", "dev")
    monkeypatch.setenv("KITCHEN_VOICE_TTS", "local_voxcpm2")
    monkeypatch.delenv("KITCHEN_VOICE_PATROL_REFERENCE_AUDIO", raising=False)
    seen: list[str] = []

    def fake_local(text, out_wav, **kwargs):
        seen.append(str(text))
        _write_wav(Path(out_wav), freq=410.0)
        return str(out_wav)

    monkeypatch.setattr(local_voice, "synthesize_speech_local", fake_local)
    prof = voice_profiles.preview_voice_profile("recipe", "recipe_female_clear")
    out = tmp_path / "local.wav"
    console._synthesize_voice_preview(console.VOICE_PREVIEW_TEXT, out, prof)
    assert len(seen) == 1
    assert seen[0] == f"{prof.instruction} {console.VOICE_PREVIEW_TEXT}"
    assert seen[0].startswith("(清亮自然")
    assert console._is_valid_wav_path(out) is True


def test_voice_preview_error_mapping_and_wav_validation(tmp_path):
    assert "凭据" in console._voice_preview_error_message(
        RuntimeError("TTS 配置不全（MAP_API_BASE / MAP_API_KEY / text）"))
    assert "超时" in console._voice_preview_error_message(TimeoutError("timed out"))
    assert "未就绪" in console._voice_preview_error_message(RuntimeError("VoxCPM2 未就绪：loading"))
    assert "失败" in console._voice_preview_error_message(RuntimeError("some boom"))
    bad = tmp_path / "bad.wav"
    bad.write_bytes(b"RIFFxxxxWAVEnot-really-wav")
    assert console._is_valid_wav_path(bad) is False
    good = tmp_path / "good.wav"
    _write_wav(good)
    assert console._is_valid_wav_path(good) is True
    raw = bytearray(good.read_bytes())
    raw[4:8] = b"\xff\xff\xff\xff"
    dp = raw.index(b"data")
    raw[dp + 4:dp + 8] = b"\xff\xff\xff\xff"
    fixed = console._normalize_wav_bytes(bytes(raw))
    assert int.from_bytes(fixed[4:8], "little") == len(fixed) - 8
    assert int.from_bytes(fixed[dp + 4:dp + 8], "little") == len(fixed) - dp - 8
    assert fixed[dp + 8:] == bytes(raw)[dp + 8:]
    assert console._normalize_wav_bytes(fixed) == fixed
    assert console._normalize_wav_bytes(b"not-a-wav") == b"not-a-wav"
