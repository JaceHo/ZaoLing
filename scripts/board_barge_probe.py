#!/usr/bin/env python3
"""松果 CAM 内置麦声学打断复测探针（真板运行，不改生产配置）。

用途：
- 直接在板端用预装 AudioIO（内置麦 + 板载扬声器 + subband AEC/duck）启动一次
  MiniCPM-o Realtime 会话，播放首问回答；
- 外部（Mac 扬声器/真人）在回答播放期间说话；探针记录 interrupted /
  barge_confirmed / resumed / speaking 等事件、AEC 状态与 barge_probe 遥测；
- `--mic-only` 只开内置麦采集，测外部人声到达板端麦克风的原始/后 AEC RMS。

输出：
- stdout 逐行 `PROBE_EVENT {json}`，出现首个回答音频时额外打印 `SPEAK_MARKER`，
  供本机编排脚本在正确时机播放模拟人声；
- `--out-json` 保存可复算证据（事件、AEC 样本、计数、结果判定）。

注意：运行前需先停 `launcher.service` 释放麦克风/扬声器；跑完恢复 launcher。
"""
from __future__ import annotations

import argparse
import asyncio
import json
import logging
import os
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _load_env(path: Path) -> None:
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k, v = k.strip(), v.strip().strip('"').strip("'")
        if k:
            os.environ.setdefault(k, v)


def _safe_stats(audio) -> dict:
    aec = getattr(audio, "_aec", None)
    if aec is None:
        return {"aec": False}
    try:
        st = aec.stats() or {}
    except Exception as e:  # noqa: BLE001
        return {"aec_error": f"{type(e).__name__}: {e}"}
    out = {}
    for k in ("locked", "adapted", "delay_ms", "suppress_db", "erle_db",
              "far_s", "near_s", "far_frames", "near_frames"):
        if k in st:
            v = st[k]
            out[k] = round(v, 2) if isinstance(v, float) else v
    return out


def _rms16(pcm: bytes) -> float:
    if len(pcm) < 2:
        return 0.0
    import numpy as np
    x = np.frombuffer(pcm[: len(pcm) // 2 * 2], dtype="<i2").astype("float32") / 32768.0
    return float(np.sqrt(np.mean(x * x))) if x.size else 0.0


def _mic_only(factory, seconds: float, out_path: str) -> int:
    from kitchen import omni_realtime

    audio = factory()
    buckets: list[dict] = []
    lock = threading.Lock()
    state = {"t0": time.monotonic(), "max_pre": 0.0, "max_raw": 0.0,
             "chunks": 0, "win_pre2": 0.0, "win_raw2": 0.0, "win_n": 0}

    def on_live(pre, post, deep=False, raw=None):
        now = time.monotonic()
        pre_r = omni_realtime.omni_barge.pcm16_rms(pre)
        raw_r = omni_realtime.omni_barge.pcm16_rms(raw) if raw else 0.0
        with lock:
            state["chunks"] += 1
            state["max_pre"] = max(state["max_pre"], pre_r)
            state["max_raw"] = max(state["max_raw"], raw_r)
            state["win_pre2"] += pre_r * pre_r
            state["win_raw2"] += raw_r * raw_r
            state["win_n"] += 1
            t = now - state["t0"]
            if not buckets or t - buckets[-1]["t"] >= 0.5:
                buckets.append({
                    "t": round(t, 2), "n": state["chunks"],
                    "pre_rms": round(pre_r, 3), "raw_rms": round(raw_r, 3),
                })

    ok = omni_realtime._install_near_probe(audio, on_live)
    audio.start_mic()
    audio.start_speaker()
    print("MIC_READY", flush=True)
    time.sleep(max(0.5, seconds))
    try:
        audio.stop_speaker()
    except Exception:
        pass
    try:
        audio.stop_mic()
    except Exception:
        pass
    with lock:
        n = max(1, state["win_n"])
        summary = {
            "mode": "mic_only", "seconds": round(time.monotonic() - state["t0"], 2),
            "chunks": state["chunks"], "near_probe": bool(ok),
            "max_pre_rms": round(state["max_pre"], 4),
            "max_raw_rms": round(state["max_raw"], 4),
            "rms_mean_pre": round((state["win_pre2"] / n) ** 0.5, 4),
            "rms_mean_raw": round((state["win_raw2"] / n) ** 0.5, 4),
            "aec": _safe_stats(audio), "buckets": buckets,
        }
    if out_path:
        Path(out_path).write_text(json.dumps(summary, ensure_ascii=False, indent=2),
                                  encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--question", default="西红柿炒鸡蛋要炒多久？")
    ap.add_argument("--seconds", type=float, default=22.0)
    ap.add_argument("--probe-s", type=float, default=0.35)
    ap.add_argument("--fixture", default=str(ROOT / "tests" / "fixtures" / "ingredients1.jpg"))
    ap.add_argument("--out-json", default="")
    ap.add_argument("--mic-only", action="store_true")
    ap.add_argument("--mic-seconds", type=float, default=5.0)
    ap.add_argument("--env-file", default=os.environ.get(
        "KITCHEN_MAP_ENV", "/root/.config/zaoling/map.env"))
    ap.add_argument("--keep-volume", action="store_true")
    ap.add_argument("--after-confirm", type=float, default=6.0)
    args = ap.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    _load_env(Path(args.env_file))
    os.environ.setdefault("KITCHEN_ENV", "qa")

    from kitchen import omni_realtime

    cfg = omni_realtime.OmniConfig.from_settings()
    if not args.keep_volume:
        # 探针保持 qa 默认音量（50）；不静默改配置
        pass
    factory = omni_realtime.try_load_board_audio_factory(cfg)
    if factory is None:
        print(json.dumps({"ok": False, "error": "board_audio_unavailable"},
                         ensure_ascii=False))
        return 2
    if args.mic_only:
        return _mic_only(factory, args.mic_seconds, args.out_json)

    fixture = Path(args.fixture)
    jpeg = fixture.read_bytes() if fixture.is_file() else b""

    events: list[dict] = []
    ev_lock = threading.Lock()
    t0 = time.monotonic()
    timing = {"confirmed_t": 0.0}
    flags = {"speak_printed": False, "interrupted": False, "confirmed": False,
             "resumed": False, "speaking_on": 0, "text_chunks": 0, "reply": ""}
    audio_box: dict = {}
    aec_samples: list[dict] = []

    def emit_line(kind: str, payload: dict):
        rec = {"t": round(time.monotonic() - t0, 3), "kind": kind,
               "payload": payload}
        with ev_lock:
            events.append(rec)
        print("PROBE_EVENT " + json.dumps(
            {"t": rec["t"], "kind": kind, "payload": payload},
            ensure_ascii=False), flush=True)
        if kind == "speaking" and payload.get("on") and not flags["speak_printed"]:
            flags["speak_printed"] = True
            print("SPEAK_MARKER", flush=True)
        if kind == "interrupted":
            flags["interrupted"] = True
            print("INTERRUPTED_MARKER", flush=True)
        if kind == "barge_confirmed":
            flags["confirmed"] = True
            if not timing["confirmed_t"]:
                timing["confirmed_t"] = time.monotonic()
        if kind == "resumed":
            flags["resumed"] = True

    def on_event(kind: str, payload: dict):
        payload = dict(payload or {})
        if kind == "speaking" and payload.get("on"):
            flags["speaking_on"] += 1
        if kind == "text":
            flags["text_chunks"] += 1
            if len(flags["reply"]) < 1200:
                flags["reply"] += str(payload.get("text") or "")
        emit_line(kind, payload)

    def wrapped_factory():
        audio = factory()
        audio_box["audio"] = audio
        return audio

    engine = omni_realtime.RealtimeEngine(
        config=cfg, frame_fn=(lambda: jpeg), audio_factory=wrapped_factory,
        on_event=on_event, initial_question=args.question,
    )
    # 遥测探针只在本脚本打开；生产默认 0
    cfg.barge_probe_s = max(0.0, float(args.probe_s))

    stop_mon = threading.Event()

    def monitor():
        last_aec = 0.0
        while not stop_mon.is_set():
            if (args.after_confirm > 0 and timing["confirmed_t"]
                    and time.monotonic() - timing["confirmed_t"] >= args.after_confirm):
                try:
                    engine._stop.set()
                except Exception:
                    pass
                return
            audio = audio_box.get("audio")
            if audio is not None and time.monotonic() - last_aec >= 0.3:
                last_aec = time.monotonic()
                aec_samples.append({
                    "t": round(time.monotonic() - t0, 2),
                    "playing": bool(getattr(audio, "speaker", None)
                                    and audio.speaker.playing()),
                    "stats": _safe_stats(audio),
                })
            time.sleep(0.15)

    mon_t = threading.Thread(target=monitor, name="barge-monitor", daemon=True)
    mon_t.start()

    async def _run():
        task = asyncio.create_task(engine.run())
        try:
            done, _ = await asyncio.wait({task}, timeout=max(1.0, args.seconds))
            if task in done:
                task.result()
            else:
                # 判定窗口到了仍没有打断/结束：记录并收尾
                print("PROBE_TIMEOUT", flush=True)
        finally:
            try:
                engine._stop.set()
            except Exception:
                pass
            if not task.done():
                task.cancel()
                try:
                    await task
                except (asyncio.CancelledError, Exception):
                    pass
            else:
                try:
                    task.result()
                except Exception:
                    pass

    rc = 0
    err = ""
    try:
        asyncio.run(_run())
    except Exception as e:  # noqa: BLE001
        rc = 1
        err = f"{type(e).__name__}: {e}"
    finally:
        stop_mon.set()
        mon_t.join(timeout=1.0)
        audio = audio_box.get("audio")
        if audio is not None:
            try:
                audio.stop_speaker()
            except Exception:
                pass
            try:
                audio.stop_mic()
            except Exception:
                pass

    summary = {
        "ok": rc == 0 and flags["interrupted"] and flags["confirmed"],
        "error": err,
        "host": os.uname().nodename,
        "question": args.question,
        "duration_sec": round(time.monotonic() - t0, 2),
        "config": {
            "model": cfg.model, "output_volume": cfg.output_volume,
            "input_volume": cfg.input_volume, "mic_duck": cfg.mic_duck,
            "aec_mode": cfg.aec_mode,
            "aec_fixed_delay_ms": cfg.aec_fixed_delay_ms,
            "barge_threshold": cfg.barge_threshold,
            "barge_far_ratio": cfg.barge_far_ratio,
            "barge_min_speech_s": cfg.barge_min_speech_s,
            "barge_min_aec_suppress_db": cfg.barge_min_aec_suppress_db,
            "barge_require_aec": cfg.barge_require_aec,
            "barge_confirm_s": getattr(cfg, "barge_confirm_s", None),
            "barge_probe_s": cfg.barge_probe_s,
        },
        "flags": flags,
        "confirmed_t": round(timing["confirmed_t"] - t0, 3) if timing["confirmed_t"] else None,
        "event_counts": {k: sum(1 for e in events if e["kind"] == k)
                         for k in sorted({e["kind"] for e in events})},
        "events": events,
        "aec_samples": aec_samples,
    }
    if args.out_json:
        Path(args.out_json).write_text(
            json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print("PROBE_SUMMARY " + json.dumps({
        "ok": summary["ok"], "flags": flags,
        "event_counts": summary["event_counts"],
        "duration_sec": summary["duration_sec"], "out_json": args.out_json,
    }, ensure_ascii=False), flush=True)
    return rc


if __name__ == "__main__":
    raise SystemExit(main())