from __future__ import annotations

import time

from kitchen import patrol_cadence as pc


def _local_ts(y, mo, d, h, mi):
    return time.mktime((y, mo, d, h, mi, 0, 0, 0, -1))


def test_night_window_overnight_boundaries():
    assert pc.in_night_window(_local_ts(2026, 12, 24, 23, 0), "23:00", "06:00")
    assert pc.in_night_window(_local_ts(2026, 12, 24, 23, 59), "23:00", "06:00")
    assert pc.in_night_window(_local_ts(2026, 12, 25, 0, 0), "23:00", "06:00")
    assert pc.in_night_window(_local_ts(2026, 12, 25, 5, 59), "23:00", "06:00")
    assert not pc.in_night_window(_local_ts(2026, 12, 25, 6, 0), "23:00", "06:00")
    assert not pc.in_night_window(_local_ts(2026, 12, 24, 12, 0), "23:00", "06:00")


def test_night_window_same_day_and_invalid_falls_back():
    assert pc.in_night_window(_local_ts(2026, 12, 24, 13, 0), "12:30", "14:00")
    assert not pc.in_night_window(_local_ts(2026, 12, 24, 11, 0), "12:30", "14:00")
    # start == end 不当成全天；非法 HH:MM 回落默认 23:00–06:00
    assert not pc.in_night_window(_local_ts(2026, 12, 24, 12, 0), "10:00", "10:00")
    assert pc.in_night_window(_local_ts(2026, 12, 24, 23, 30), "bad", "nope")
    assert not pc.in_night_window(_local_ts(2026, 12, 24, 12, 0), "bad", "nope")


def test_luma_from_signature():
    assert pc.luma_from_signature(bytes([10, 20, 30, 40])) == 25.0
    assert pc.luma_from_signature(b"") is None
    assert pc.luma_from_signature(None) is None


def test_active_never_throttled_even_at_night_dark():
    dec = pc.evaluate_cadence(
        20, now=_local_ts(2026, 12, 24, 23, 30), power_state="active",
        brightness=5.0, sleep_patrol_sec=60, night_patrol_sec=120,
        dark_patrol_sec=120)
    assert dec.interval == 20
    assert dec.tier == "active"


def test_idle_sleep_night_dark_tiers_take_max():
    day = _local_ts(2026, 12, 24, 12, 0)
    night = _local_ts(2026, 12, 24, 23, 30)
    sleep = pc.evaluate_cadence(20, now=day, power_state="sleep",
                                brightness=120.0, sleep_patrol_sec=60,
                                night_patrol_sec=120, dark_patrol_sec=120)
    assert (sleep.interval, sleep.tier) == (60, "sleep")
    dark = pc.evaluate_cadence(20, now=day, power_state="dim",
                               brightness=20.0, sleep_patrol_sec=60,
                               night_patrol_sec=120, dark_patrol_sec=120)
    assert (dark.interval, dark.tier) == (120, "dark")
    night_only = pc.evaluate_cadence(20, now=night, power_state="sleep",
                                     brightness=120.0, sleep_patrol_sec=60,
                                     night_patrol_sec=120, dark_patrol_sec=120)
    assert (night_only.interval, night_only.tier) == (120, "night")
    both = pc.evaluate_cadence(20, now=night, power_state="sleep",
                               brightness=10.0, sleep_patrol_sec=60,
                               night_patrol_sec=120, dark_patrol_sec=120)
    assert (both.interval, both.tier) == (120, "night_dark")
    assert both.night and both.dark


def test_disabled_and_zero_tiers():
    now = _local_ts(2026, 12, 24, 23, 30)
    off = pc.evaluate_cadence(0, now=now, power_state="sleep",
                              sleep_patrol_sec=60)
    assert (off.interval, off.tier) == (0, "disabled")
    no_throttle = pc.evaluate_cadence(20, now=now, power_state="sleep",
                                      brightness=10.0, sleep_patrol_sec=0,
                                      night_patrol_sec=0, dark_patrol_sec=0)
    assert (no_throttle.interval, no_throttle.tier) == (20, "active")
    # 亮度为 None 不判定暗光，只命中闲时档
    unknown = pc.evaluate_cadence(20, now=now, power_state="sleep",
                                  brightness=None, sleep_patrol_sec=60,
                                  night_patrol_sec=0, dark_patrol_sec=120)
    assert (unknown.interval, unknown.tier) == (60, "sleep")

def test_assess_frame_quality_detects_night_noise_even_when_luma_bright():
    # 真板 00:04 关灯帧实测量级：luma~93（全彩增益把均值抬高）、hf~66
    q = pc.assess_frame_quality({"luma": 92.6, "contrast": 18.9, "noise": 66.2})
    assert q["usable"] is False and q["reason"] == "sensor_noise"
    # 真正过暗
    qd = pc.assess_frame_quality({"luma": 20.0, "contrast": 5.0, "noise": 4.0})
    assert qd["usable"] is False and qd["reason"] == "too_dark"
    # 白天正常帧（实测 136.7/46.4/3.2）可用
    qg = pc.assess_frame_quality({"luma": 136.7, "contrast": 46.4, "noise": 3.2})
    assert qg["usable"] is True and qg["reason"] == ""


def test_cadence_quality_unusable_enters_low_light_sleep_tier():
    night = _local_ts(2026, 12, 24, 23, 30)
    noise = {"luma": 92.6, "contrast": 18.9, "noise": 66.2}
    dec = pc.evaluate_cadence(
        20, now=night, power_state="sleep", brightness=120.0,
        sleep_patrol_sec=60, night_patrol_sec=120, dark_patrol_sec=120,
        quality=noise)
    assert dec.usable is False and dec.low_light is True
    assert dec.reason == "sensor_noise"
    assert dec.tier == "night_low_light"
    # active 看屏时也不得把噪点帧当正常巡检依据
    act = pc.evaluate_cadence(
        20, now=night, power_state="active", quality=noise,
        night_patrol_sec=120, dark_patrol_sec=120)
    assert act.interval == 20 and act.low_light is True and act.usable is False
    # 白天可用帧保持原档位
    day = _local_ts(2026, 12, 24, 12, 0)
    good = pc.evaluate_cadence(
        20, now=day, power_state="sleep",
        quality={"luma": 136.7, "contrast": 46.4, "noise": 3.2},
        sleep_patrol_sec=60, night_patrol_sec=120, dark_patrol_sec=120)
    assert good.usable is True and good.low_light is False and good.tier == "sleep"
