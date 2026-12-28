#!/usr/bin/env python3
"""Original deterministic background music bed for the ZaoLing showcase film.

Warm, lightly rhythmic product-demo bed: soft pad + felt keys + plucked
arpeggio + round bass + subtle shaker/kick. No third-party assets / samples.
Output is 48 kHz stereo WAV, intended to sit under narration with ducking.
"""
from __future__ import annotations

import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
BPM = 96.0
BEAT = 60.0 / BPM
BAR = 4.0 * BEAT  # 2.5 s


def _hz(midi: float) -> float:
    return 440.0 * (2.0 ** ((midi - 69.0) / 12.0))


def _env_ad(n: int, attack: float, decay: float, sr: int = SR) -> np.ndarray:
    t = np.arange(n, dtype=np.float64) / sr
    a = np.clip(t / max(attack, 1e-4), 0.0, 1.0)
    return a * np.exp(-t / max(decay, 1e-3))


def _tone(freq: float, dur: float, *, kind: str = "pluck") -> np.ndarray:
    n = int(round(dur * SR))
    t = np.arange(n, dtype=np.float64) / SR
    ph = 2.0 * np.pi * freq * t
    if kind == "pad":
        # mellow detuned stack, slow attack handled by caller window
        sig = (
            np.sin(ph)
            + 0.28 * np.sin(2.0 * ph + 0.2)
            + 0.12 * np.sin(3.0 * ph + 0.5)
            + 0.06 * np.sin(4.0 * ph + 0.1)
        )
        return sig * 0.55
    if kind == "keys":
        # felt electric piano-ish: soft attack, warm partials, quick tine decay
        env = _env_ad(n, 0.018, 1.05)
        sig = (
            np.sin(ph)
            + 0.38 * np.sin(2.0 * ph)
            + 0.15 * np.sin(3.0 * ph) * np.exp(-t * 5.0)
            + 0.08 * np.sin(4.0 * ph) * np.exp(-t * 9.0)
        )
        return sig * env * 0.60
    if kind == "arp":
        env = _env_ad(n, 0.004, 0.16)
        sig = (
            np.sin(ph)
            + 0.32 * np.sin(2.0 * ph) * np.exp(-t * 8.0)
            + 0.12 * np.sin(3.0 * ph) * np.exp(-t * 12.0)
        )
        return sig * env * 0.52
    if kind == "bass":
        env = _env_ad(n, 0.02, 0.38)
        sig = np.sin(ph) + 0.22 * np.sin(2.0 * ph) + 0.06 * np.sin(3.0 * ph)
        return sig * env * 0.62
    if kind == "bell":
        env = _env_ad(n, 0.005, 0.65)
        sig = (
            np.sin(ph)
            + 0.45 * np.sin(2.76 * ph) * np.exp(-t * 2.5)
            + 0.25 * np.sin(5.40 * ph) * np.exp(-t * 5.0)
        )
        return sig * env * 0.35
    raise ValueError(kind)


def _add(buf: np.ndarray, sig: np.ndarray, start_s: float, gain: float = 1.0) -> None:
    i0 = int(round(start_s * SR))
    if i0 >= len(buf):
        return
    i1 = min(len(buf), i0 + len(sig))
    buf[i0:i1] += sig[: i1 - i0] * gain


def make_music_bed(dur: float, out_wav: Path) -> Path:
    n = int(round(dur * SR))
    t = np.arange(n, dtype=np.float64) / SR
    bars = int(np.ceil(dur / BAR)) + 1

    # 8-bar loop in D major: D | A/C# | Bm | G | D | A/C# | G | A
    # (bass_midi, chord midi notes)
    prog = [
        (38, [62, 66, 69, 74]),   # D2 / D4 F#4 A4 D5
        (37, [61, 64, 69, 73]),   # C#2 / C#4 E4 A4 C#5
        (35, [59, 62, 66, 71]),   # B1 / B3 D4 F#4 B4
        (31, [55, 59, 62, 67]),   # G1 / G3 B3 D4 G4
        (38, [62, 66, 69, 74]),
        (37, [61, 64, 69, 73]),
        (31, [55, 59, 62, 67]),
        (33, [57, 61, 64, 69]),   # A1 / A3 C#4 E4 A4
    ]

    pad_l = np.zeros(n)
    pad_r = np.zeros(n)
    keys_l = np.zeros(n)
    keys_r = np.zeros(n)
    arp_l = np.zeros(n)
    arp_r = np.zeros(n)
    bass = np.zeros(n)
    kick = np.zeros(n)
    shaker_l = np.zeros(n)
    shaker_r = np.zeros(n)
    snare = np.zeros(n)
    bells_l = np.zeros(n)
    bells_r = np.zeros(n)

    arp_pattern = [0, 2, 1, 3, 2, 1, 3, 2]
    rng = np.random.default_rng(20261228)

    for b in range(bars):
        bar_t = b * BAR
        if bar_t >= dur + BAR:
            break
        bass_midi, notes = prog[b % len(prog)]

        # ---- pad (sustained, slow crossfade into next bar) ----
        pad_dur = BAR + 0.9
        for j, m in enumerate(notes[:3]):
            f = _hz(m - 12)
            sig = _tone(f, pad_dur, kind="pad")
            # fade edges
            k = len(sig)
            a = int(0.55 * SR)
            r = int(0.85 * SR)
            win = np.ones(k)
            win[:a] = np.linspace(0, 1, a) ** 1.5
            win[-r:] = np.linspace(1, 0, r) ** 1.2
            sig *= win
            pan = [-0.28, 0.20, 0.34][j % 3]
            gl = np.sqrt((1.0 - pan) / 2.0)
            gr = np.sqrt((1.0 + pan) / 2.0)
            _add(pad_l, sig, bar_t, 0.11 * gl)
            _add(pad_r, sig, bar_t, 0.11 * gr)

        # ---- felt keys: soft chord stabs on beats 1 and 3 ----
        for beat_i in (0, 2):
            st = bar_t + beat_i * BEAT
            for j, m in enumerate(notes[:3]):
                sig = _tone(_hz(m), 1.4, kind="keys")
                pan = [-0.18, 0.12, 0.26][j % 3]
                gl = np.sqrt((1.0 - pan) / 2.0)
                gr = np.sqrt((1.0 + pan) / 2.0)
                _add(keys_l, sig, st + 0.012 * j, 0.115 * gl)
                _add(keys_r, sig, st + 0.012 * j, 0.115 * gr)

        # ---- arpeggio pluck (8th notes, upper octave) ----
        if bar_t < dur:
            for e in range(8):
                idx = arp_pattern[e]
                m = notes[idx] + 12
                sig = _tone(_hz(m), 0.42, kind="arp")
                st = bar_t + e * (BEAT / 2.0) + 0.010 * (e % 2)
                pan = 0.22 if e % 2 == 0 else -0.22
                gl = np.sqrt((1.0 - pan) / 2.0)
                gr = np.sqrt((1.0 + pan) / 2.0)
                acc = 1.0 if e in (0, 3, 6) else 0.72
                _add(arp_l, sig, st, 0.105 * acc * gl)
                _add(arp_r, sig, st, 0.105 * acc * gr)

        # ---- bass: beat 1 + beat 3 ----
        f_bass = _hz(bass_midi)
        for beat_i in (0, 2):
            sig = _tone(f_bass, 0.95, kind="bass")
            _add(bass, sig, bar_t + beat_i * BEAT, 0.19)

        # ---- soft kick: beats 1 and 3 (entry after 5s) ----
        k_dur = 0.24
        kn = int(k_dur * SR)
        kt = np.arange(kn) / SR
        # pitch drop 92 -> 46 Hz
        freq = 46.0 + 46.0 * np.exp(-kt * 28.0)
        phase = 2 * np.pi * np.cumsum(freq) / SR
        ksig = np.sin(phase) * np.exp(-kt * 15.0) * 0.85
        for beat_i in (0, 2):
            _add(kick, ksig, bar_t + beat_i * BEAT, 0.16)

        # ---- shaker: eighth offbeats ----
        sh_dur = 0.075
        sn = int(sh_dur * SR)
        for e in range(8):
            if e in (1, 3, 5, 7):
                noise = rng.standard_normal(sn)
                sos = butter(2, 5200, btype="highpass", fs=SR, output="sos")
                nsig = sosfilt(sos, noise) * np.exp(-np.arange(sn) / SR * 48.0)
                pan = 0.35 if e % 4 == 1 else -0.35
                gl = np.sqrt((1.0 - pan) / 2.0)
                gr = np.sqrt((1.0 + pan) / 2.0)
                _add(shaker_l, nsig, bar_t + e * BEAT / 2.0, 0.018 * gl)
                _add(shaker_r, nsig, bar_t + e * BEAT / 2.0, 0.018 * gr)

        # ---- gentle rim/snare on beats 2 and 4 ----
        rim_dur = 0.11
        rn = int(rim_dur * SR)
        rt = np.arange(rn) / SR
        rim_noise = rng.standard_normal(rn)
        sos = butter(2, [900, 4800], btype="bandpass", fs=SR, output="sos")
        rimsig = sosfilt(sos, rim_noise) * np.exp(-rt * 42.0) * 0.55 + np.sin(2 * np.pi * 190 * rt) * np.exp(-rt * 55.0) * 0.35
        for beat_i in (1, 3):
            _add(snare, rimsig, bar_t + beat_i * BEAT, 0.055)

        # ---- bell accent every 8 bars ----
        if b % 8 == 0:
            m = notes[-1] + 12
            sig = _tone(_hz(m), 1.8, kind="bell")
            _add(bells_l, sig, bar_t, 0.06)
            _add(bells_r, sig, bar_t + 0.012, 0.06)

    # section masks: gentle intro (first ~6s) and outro fade (last 9s)
    intro = np.clip(t / 6.0, 0.0, 1.0)
    intro = 0.62 + 0.38 * intro
    outro = np.clip((dur - t) / 9.0, 0.0, 1.0)
    outro = 0.25 + 0.75 * (outro ** 0.8)
    # subtle lift in explainer middle
    mid = 1.0 + 0.05 * np.clip((t - 60.0) / 25.0, 0.0, 1.0) - 0.05 * np.clip((t - 145.0) / 8.0, 0.0, 1.0)
    master = intro * outro * mid

    # stem envelope: pad+arp from start; bass/keys/percussion enter after 3s
    rhythm_gate = np.clip((t - 3.0) / 4.0, 0.0, 1.0)
    perc_gate = np.clip((t - 6.0) / 5.0, 0.0, 1.0) * np.clip((154.0 - t) / 5.0, 0.0, 1.0)
    bass_gate = np.clip((t - 3.5) / 4.0, 0.0, 1.0)

    pad_l *= master
    pad_r *= master
    keys_l *= master * rhythm_gate
    keys_r *= master * rhythm_gate
    arp_l *= master * (0.55 + 0.45 * rhythm_gate)
    arp_r *= master * (0.55 + 0.45 * rhythm_gate)
    bass *= master * bass_gate
    kick *= master * perc_gate
    shaker_l *= master * perc_gate
    shaker_r *= master * perc_gate
    snare *= master * perc_gate
    bells_l *= master
    bells_r *= master

    # warm low-pass on pad/bass and airy edge on plucks
    sos_pad = butter(2, 1600, btype="lowpass", fs=SR, output="sos")
    pad_l = sosfilt(sos_pad, pad_l)
    pad_r = sosfilt(sos_pad, pad_r)
    sos_bass = butter(2, 320, btype="lowpass", fs=SR, output="sos")
    bass = sosfilt(sos_bass, bass)

    # simple stereo ping-pong delay on plucks (3/16 note)
    delay_s = 0.32
    dn = int(delay_s * SR)
    arp_dl = np.zeros(n)
    arp_dr = np.zeros(n)
    arp_dl[dn:] = arp_r[:-dn] * 0.28
    arp_dr[dn:] = arp_l[:-dn] * 0.28
    arp_l += arp_dl
    arp_r += arp_dr

    # light plate-ish reverb on keys/arp/pad wet bus
    ir_dur = 1.4
    ir_n = int(ir_dur * SR)
    ir_t = np.arange(ir_n) / SR
    ir = rng.standard_normal(ir_n) * np.exp(-ir_t * 3.0) * np.clip(ir_t / 0.04, 0, 1)
    ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
    wet_l_src = keys_l + arp_l + pad_l * 0.5 + bells_l
    wet_r_src = keys_r + arp_r + pad_r * 0.5 + bells_r
    wet_l = fftconvolve(wet_l_src, ir, mode="full")[:n] * 0.20
    wet_r = fftconvolve(wet_r_src, ir[::-1], mode="full")[:n] * 0.20

    left = pad_l + keys_l + arp_l + bass * 0.95 + kick + shaker_l + snare + bells_l + wet_l
    right = pad_r + keys_r + arp_r + bass * 0.95 + kick + shaker_r + snare + bells_r + wet_r

    # gentle master tilt: remove DC and soft-clip peaks
    left -= np.mean(left)
    right -= np.mean(right)
    peak = max(np.max(np.abs(left)), np.max(np.abs(right)), 1e-9)
    # normalize to -4 dBFS peak before loudness normalization in mix stage
    g = (10 ** (-4.0 / 20.0)) / peak
    left *= g
    right *= g

    pcm = np.int16(np.clip(np.stack([left, right], axis=1), -1.0, 1.0) * 32767)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    return out_wav