#!/usr/bin/env python3
"""QA 模式音频输出录制：把 Omni 实时会话的 recv 流与实际喂给扬声器的 out 流落盘。

每个会话生成：
  data/qa_audio/omni-<时间>-<pid>.recv.wav   服务端下发、转成 S16LE 24k 的原始帧
  data/qa_audio/omni-<时间>-<pid>.out.wav    实际喂给板端 Speaker 的帧（与 aplay 输入一致）
  data/qa_audio/omni-<时间>-<pid>.frames.jsonl  逐帧 ts / 字节数 / rms / sha1 / 重复 / put 耗时
  data/qa_audio/omni-<时间>-<pid>.summary.json  会话汇总（chunks/seconds/repeats/max_gap/put_stuck）

只在 QA（qa_trace 已启用）或显式 KITCHEN_QA_AUDIO_DIR 时落盘；写盘异常绝不影响播放。
重复检测：连续相同的非静音帧（rms >= 0.005）>=2 次记 repeat；同 sha1 连续 5 次以上记 stuck。
"""
from __future__ import annotations

import hashlib
import json
import os
import struct
import threading
import time
import wave
from pathlib import Path
from typing import Any

_SAMPLE_RATE = 24000
_SILENCE_RMS = 0.005


def _pcm_rms(pcm: bytes) -> float:
    n = len(pcm) // 2
    if n <= 0:
        return 0.0
    try:
        vals = struct.unpack("<%dh" % n, pcm[: n * 2])
    except Exception:  # noqa: BLE001
        return 0.0
    if not vals:
        return 0.0
    return (sum(v * v for v in vals) / n) ** 0.5 / 32768.0


def _enabled_dir() -> Path | None:
    raw_dir = os.environ.get("KITCHEN_QA_AUDIO_DIR", "").strip()
    if raw_dir:
        return Path(raw_dir)
    flag = os.environ.get("KITCHEN_QA_AUDIO_RECORD")
    if flag is not None:
        on = str(flag).strip().lower() in ("1", "on", "true", "yes")
        if not on:
            return None
    else:
        try:
            from . import qa_trace
            tr = qa_trace.current()
        except Exception:  # noqa: BLE001
            tr = None
        if tr is None:
            return None
        return Path(tr.path).parent / "qa_audio"
    try:
        from . import settings
        return settings.data_dir() / "qa_audio"
    except Exception:  # noqa: BLE001
        return Path.cwd() / "data" / "qa_audio"


class OutputAudioRecorder:
    """线程安全的 QA 音频录制器；两个流 recv / out 同写一份 frames.jsonl。"""

    def __init__(self, out_dir: str | Path, label: str = "omni",
                 sample_rate: int = _SAMPLE_RATE):
        self.out_dir = Path(out_dir)
        self.label = str(label or "omni")
        self.sample_rate = int(sample_rate)
        stamp = time.strftime("%Y%m%d-%H%M%S")
        self.base = f"{self.label}-{stamp}-{os.getpid()}"
        self.recv_wav = self.out_dir / f"{self.base}.recv.wav"
        self.out_wav = self.out_dir / f"{self.base}.out.wav"
        self.frames_path = self.out_dir / f"{self.base}.frames.jsonl"
        self.summary_path = self.out_dir / f"{self.base}.summary.json"
        self._lock = threading.Lock()
        self._wavs: dict[str, wave.Wave_write] = {}
        self._frames_file = None
        self._opened = False
        self._closed = False
        self._seq = 0
        self._started = time.strftime("%Y-%m-%d %H:%M:%S")
        self._last: dict[str, dict[str, Any]] = {}
        self._stats: dict[str, dict[str, Any]] = {
            s: {"chunks": 0, "bytes": 0, "frames": 0, "repeat_frames": 0,
                "longest_repeat": 1, "stuck_runs": 0, "max_gap_ms": 0.0,
                "max_put_ms": 0.0, "put_stuck": 0, "last_sha1": "",
                "repeat_run": 1}
            for s in ("recv", "out")
        }
        self._events: dict[str, int] = {}

    def _ensure_open(self) -> None:
        if self._opened:
            return
        self.out_dir.mkdir(parents=True, exist_ok=True)
        for stream, path in (("recv", self.recv_wav), ("out", self.out_wav)):
            w = wave.open(str(path), "wb")
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(self.sample_rate)
            self._wavs[stream] = w
        self._frames_file = open(self.frames_path, "a", encoding="utf-8", buffering=1)
        self._opened = True

    def _emit(self, kind: str, **fields: Any) -> None:
        try:
            from . import qa_trace
            qa_trace.emit(kind, **fields)
        except Exception:  # noqa: BLE001
            pass

    def _write_log(self, rec: dict[str, Any]) -> None:
        try:
            if self._frames_file is not None:
                self._frames_file.write(json.dumps(rec, ensure_ascii=False) + "\n")
        except Exception:  # noqa: BLE001
            pass

    def _frame(self, stream: str, pcm: bytes, rate: int, *, state: str = "", **extra: Any) -> None:
        if self._closed or not pcm:
            return
        try:
            with self._lock:
                self._ensure_open()
                self._seq += 1
                seq = self._seq
                now_wall = time.time()
                now_mono = time.monotonic()
                st = self._stats[stream]
                dur_ms = round(len(pcm) / 2.0 / max(1, rate) * 1000.0, 1)
                rms = round(_pcm_rms(pcm), 5)
                sha1 = hashlib.sha1(pcm).hexdigest()[:12]
                gap_ms = 0.0
                last = self._last.get(stream)
                if last is not None:
                    gap_ms = round((now_mono - float(last["mono"])) * 1000.0, 1)
                    if gap_ms > st["max_gap_ms"]:
                        st["max_gap_ms"] = gap_ms
                self._last[stream] = {"mono": now_mono, "sha1": sha1}
                repeated = False
                if rms >= _SILENCE_RMS:
                    if sha1 == st["last_sha1"]:
                        st["repeat_run"] += 1
                    else:
                        st["last_sha1"] = sha1
                        st["repeat_run"] = 1
                else:
                    st["last_sha1"] = ""
                    st["repeat_run"] = 1
                run = st["repeat_run"]
                if run >= 2 and rms >= _SILENCE_RMS:
                    repeated = True
                    st["repeat_frames"] += 1
                if run > st["longest_repeat"]:
                    st["longest_repeat"] = run
                if run == 5:
                    st["stuck_runs"] += 1
                try:
                    self._wavs[stream].writeframes(pcm)
                except Exception:  # noqa: BLE001
                    pass
                st["chunks"] += 1
                st["bytes"] += len(pcm)
                st["frames"] += max(1, len(pcm) // 2)
                rec = {
                    "ts": round(now_wall, 3),
                    "mono": round(now_mono, 3),
                    "seq": seq,
                    "stream": stream,
                    "bytes": len(pcm),
                    "dur_ms": dur_ms,
                    "rate": rate,
                    "rms": rms,
                    "sha1": sha1,
                    "repeat_run": run,
                    "gap_ms": gap_ms,
                    "state": state,
                }
                rec.update(extra)
                self._write_log(rec)
            if repeated and run in (2, 5, 20):
                self._emit("output.audio.repeat", stream=stream, seq=seq,
                           repeat=run, rms=rms, bytes=len(pcm), state=state)
        except Exception:  # noqa: BLE001 — 录制失败不影响播放
            pass

    def recv(self, pcm: bytes, rate: int = _SAMPLE_RATE, *,
             state: str = "play", **extra: Any) -> None:
        self._frame("recv", pcm, int(rate), state=state, **extra)

    def feed(self, pcm: bytes, rate: int = _SAMPLE_RATE, *,
             gen: int = 0, pending: int = 0, **extra: Any) -> None:
        self._frame("out", pcm, int(rate), state="pre_put", gen=gen,
                    pending=pending, **extra)

    def put_done(self, nbytes: int, elapsed_ms: float, *, gen: int = 0) -> None:
        """Speaker.put 返回后的耗时；若 put 卡住，frames.jsonl 会缺少这条。"""
        if self._closed:
            return
        try:
            with self._lock:
                self._ensure_open()
                self._seq += 1
                seq = self._seq
                st = self._stats["out"]
                ms = round(float(elapsed_ms), 1)
                if ms > st["max_put_ms"]:
                    st["max_put_ms"] = ms
                stuck = ms >= 500.0
                if stuck:
                    st["put_stuck"] += 1
                self._write_log({
                    "ts": round(time.time(), 3), "mono": round(time.monotonic(), 3),
                    "seq": seq, "stream": "out", "kind": "put_done",
                    "bytes": int(nbytes), "put_ms": ms, "gen": int(gen),
                    "stuck": stuck,
                })
            if stuck:
                self._emit("output.audio.put_stuck", seq=seq, put_ms=ms,
                           bytes=int(nbytes), gen=int(gen))
        except Exception:  # noqa: BLE001
            pass

    def note(self, name: str, **fields: Any) -> None:
        """记录 flush / hold / resume / discard / interrupt 等控制事件到帧日志。"""
        if self._closed:
            return
        try:
            with self._lock:
                self._events[name] = self._events.get(name, 0) + 1
                if not self._opened:
                    return
                self._seq += 1
                rec = {"ts": round(time.time(), 3), "mono": round(time.monotonic(), 3),
                       "seq": self._seq, "kind": "event", "name": name}
                rec.update(fields)
                self._write_log(rec)
        except Exception:  # noqa: BLE001
            pass

    def close(self) -> dict[str, Any] | None:
        with self._lock:
            if self._closed:
                return None
            self._closed = True
            opened = self._opened
            summary: dict[str, Any] = {
                "label": self.label,
                "started": self._started,
                "sample_rate": self.sample_rate,
                "events": dict(self._events),
                "streams": {},
                "opened": opened,
            }
            if opened:
                for stream, w in self._wavs.items():
                    try:
                        w.close()
                    except Exception:  # noqa: BLE001
                        pass
                    st = self._stats[stream]
                    summary["streams"][stream] = {
                        "chunks": st["chunks"],
                        "seconds": round(st["frames"] / float(self.sample_rate), 2),
                        "bytes": st["bytes"],
                        "repeat_frames": st["repeat_frames"],
                        "longest_repeat": st["longest_repeat"],
                        "stuck_runs": st["stuck_runs"],
                        "max_gap_ms": st["max_gap_ms"],
                        "max_put_ms": st["max_put_ms"],
                        "put_stuck": st["put_stuck"],
                        "wav": str(self.recv_wav if stream == "recv" else self.out_wav),
                    }
                summary.update({
                    "recv_wav": str(self.recv_wav),
                    "out_wav": str(self.out_wav),
                    "frames_jsonl": str(self.frames_path),
                    "summary_json": str(self.summary_path),
                })
                try:
                    self.frames_path.parent.mkdir(parents=True, exist_ok=True)
                    self.summary_path.write_text(
                        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
                except Exception:  # noqa: BLE001
                    pass
                try:
                    if self._frames_file is not None:
                        self._frames_file.close()
                except Exception:  # noqa: BLE001
                    pass
        if opened:
            self._emit("output_audio", **summary)
            return summary
        return None


def open_recorder(label: str = "omni") -> OutputAudioRecorder | None:
    """按 QA 开关创建录制器；未开启返回 None。"""
    try:
        out_dir = _enabled_dir()
        if out_dir is None:
            return None
        return OutputAudioRecorder(out_dir, label=label)
    except Exception:  # noqa: BLE001
        return None