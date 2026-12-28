#!/usr/bin/env python3
"""夜间 / 暗光智能巡检降频（smart patrol cadence）。

在线同类做法（电池/边缘摄像头）的共同点：
- 夜间自动夜视、无人移动时休眠；有人/画面变化才唤醒（Xiaomi BW300 FAQ）；
- 闹钟计划/时间段、报警间隔、低频使用模式降低唤醒次数（ieGeek / CloudEdge 手册）；
- 夜间或低照度关闭/降低全彩高噪声检测，避免低质量帧反复触发误报。

灶灵的安全底线是「可用画面才巡检」：屏幕 truly idle（dim/sleep）时降低巡检
频率；本地时间处于夜间安静时段或最新画面亮度低于阈值时进一步降频；
当夜间关灯/镜头被遮挡导致画面只剩传感器噪声（亮度低或高频噪声爆表）时，
直接进入「低光休眠」：不调 VLM、不建 unknown 事件、不告警、不写噪点复核；
开灯/画面恢复可用后立即唤醒并恢复基准频率（20s）。任何触摸、语音、模式口令、
告警仍按原有规则唤醒屏幕。

纯函数模块，方便单测；不 import 板端硬件库。
"""
from __future__ import annotations

from dataclasses import dataclass
import time

DEFAULT_PATROL_INTERVAL = 20.0
# 空闲 + 连续静止画面的自适应退避：每静态 1 分钟给巡检间隔加 30s，
# 上限默认 300s；任何结构性变化/触摸/语音立即恢复基准，不靠挨个 VLM 唤醒。
DEFAULT_STATIC_PATROL_MAX_SEC = 300.0
DEFAULT_STATIC_STEP_SEC = 60.0
DEFAULT_STATIC_STEP_ADD_SEC = 30.0


def adaptive_static_interval(interval: float, static_age_sec: float, *,
                             max_sec: float = DEFAULT_STATIC_PATROL_MAX_SEC,
                             step_sec: float = DEFAULT_STATIC_STEP_SEC,
                             step_add_sec: float = DEFAULT_STATIC_STEP_ADD_SEC) -> float:
    """画面连续静止时逐步拉长巡检间隔（能量按事件比例，而不是固定周期烧 VLM）。

    仅在调用方确认「dim/sleep 且画面可用、无结构性变化」时调用；静止越久采样
    越稀疏，但没有取消巡检：超过上限后仍按 max_sec 定期复核，避免慢沸腾等
    低于帧差阈值的渐变永久漏检。任何触摸/语音/结构变化重置 static_age=0。
    """
    try:
        base = float(interval or 0.0)
        age = max(0.0, float(static_age_sec or 0.0))
        cap = max(0.0, float(max_sec or 0.0))
        step = max(1.0, float(step_sec or DEFAULT_STATIC_STEP_SEC))
        add = max(0.0, float(step_add_sec or DEFAULT_STATIC_STEP_ADD_SEC))
    except (TypeError, ValueError, OverflowError):
        return float(interval or 0.0) if isinstance(interval, (int, float)) else 20.0
    if base <= 0 or cap <= base:
        return base
    steps = int(age // step)
    if steps <= 0 or add <= 0:
        return min(base, cap) if cap > 0 else base
    return min(cap, base + steps * add)


DEFAULT_NIGHT_START = "23:00"
DEFAULT_NIGHT_END = "06:00"
DEFAULT_DARK_LUMA_THRESHOLD = 35.0
# 夜间无光全彩帧实测：luma≈93 / contrast≈19 / hf≈66（高频相邻像素差）；
# 正常白天帧 hf≈3–15、contrast≈33–52。用 hf + contrast 组合识别「只剩噪声」。
DEFAULT_NOISE_HF_THRESHOLD = 45.0
DEFAULT_NOISE_HF_COMBINED = 30.0
DEFAULT_NOISE_COMBINED_CONTRAST = 24.0
# 唤醒低光休眠时要求画面有可见结构（防止均匀亮帧/渐变误唤醒）。
DEFAULT_WAKE_MIN_CONTRAST = 8.0


@dataclass(frozen=True)
class PatrolCadence:
    interval: float
    tier: str          # disabled / active / sleep / night / dark / night_dark / low_light / night_low_light
    night: bool
    dark: bool
    brightness: float | None
    usable: bool = True
    low_light: bool = False   # 画面不可用（过暗/纯噪声）→ 应休眠跳过 VLM
    reason: str = ""
    quality: dict | None = None


def _parse_hm(value: str | None, default: int) -> int:
    """解析 HH:MM 为当天分钟数；空/非法回落 default（分钟）。"""
    try:
        raw = str(value or "").strip()
        if not raw:
            return default
        parts = raw.split(":")
        if len(parts) != 2:
            return default
        hh = int(parts[0])
        mm = int(parts[1])
        if not (0 <= hh <= 23 and 0 <= mm <= 59):
            return default
        return hh * 60 + mm
    except (TypeError, ValueError):
        return default


def in_night_window(now: float, start: str = DEFAULT_NIGHT_START,
                    end: str = DEFAULT_NIGHT_END) -> bool:
    """本地时间是否落在夜间安静时段；支持跨零点（如 23:00–06:00）。

    start == end 视为「没有夜间时段」，避免误判成全天降频。
    """
    s = _parse_hm(start, 23 * 60)
    e = _parse_hm(end, 6 * 60)
    if s == e:
        return False
    lt = time.localtime(float(now))
    cur = lt.tm_hour * 60 + lt.tm_min
    if s < e:
        return s <= cur < e
    return cur >= s or cur < e


def luma_from_signature(sig: bytes | None) -> float | None:
    """16×16 灰度签名 → 平均亮度（0–255）；无签名返回 None。"""
    if not sig:
        return None
    try:
        return sum(int(x) for x in sig) / float(len(sig))
    except Exception:  # noqa: BLE001
        return None


def assess_frame_quality(
        metrics: dict | None, *,
        dark_luma_threshold: float = DEFAULT_DARK_LUMA_THRESHOLD,
        noise_hf_threshold: float = DEFAULT_NOISE_HF_THRESHOLD,
        noise_hf_combined: float = DEFAULT_NOISE_HF_COMBINED,
        noise_combined_contrast: float = DEFAULT_NOISE_COMBINED_CONTRAST,
) -> dict:
    """判断一帧是否可以送 VLM：过暗 / 满屏传感器噪声 → usable=False。

    指标来自 camera.frame_features：
    - luma：16×16 灰度均值（0–255）；
    - contrast：16×16 灰度标准差；
    - noise：全分辨率相邻像素平均绝对差（高频能量）。
    夜间关灯后没有红外补光时，全彩帧平均亮度可能被增益拉高（~93），但相邻
    像素全是绿紫椒盐噪声（noise≈66），必须靠 noise 识别，不能只看 luma。
    """
    out = {"usable": True, "reason": "", "luma": None,
           "contrast": None, "noise": None}
    if not isinstance(metrics, dict):
        return out
    for key in ("luma", "contrast", "noise"):
        try:
            val = metrics.get(key)
            if val is not None:
                out[key] = round(float(val), 2)
        except (TypeError, ValueError):
            out[key] = None
    luma = out["luma"]
    contrast = out["contrast"]
    noise = out["noise"]
    if luma is not None and luma <= float(dark_luma_threshold):
        out["usable"] = False
        out["reason"] = "too_dark"
    elif noise is not None and (
            noise >= float(noise_hf_threshold)
            or (noise >= float(noise_hf_combined)
                and contrast is not None
                and contrast <= float(noise_combined_contrast))):
        out["usable"] = False
        out["reason"] = "sensor_noise"
    return out


def evaluate_cadence(base_interval: float, *, now: float, power_state: str,
                     brightness: float | None = None,
                     sleep_patrol_sec: float = 0.0,
                     night_patrol_sec: float = 0.0,
                     dark_patrol_sec: float = 0.0,
                     night_start: str = DEFAULT_NIGHT_START,
                     night_end: str = DEFAULT_NIGHT_END,
                     dark_luma_threshold: float = DEFAULT_DARK_LUMA_THRESHOLD,
                     quality: dict | None = None,
                     ) -> PatrolCadence:
    """计算本轮巡检后到下一轮的延迟（秒）与命中的降频档位。

    - power_state == "active"：用户在看屏/做菜/交互，保持基准频率；但传入的
      quality 判定画面不可用（过暗/纯噪声）时标记 low_light=True，由调用方休眠
      跳过 VLM/告警/复核，避免把噪点当结论；
    - 只有 dim/sleep（真正空闲）时才允许降频；
    - 夜间时段、暗光画面可叠加取最大间隔；quality 不可用时进入低光休眠档；
    - 基准 interval <= 0 表示关闭巡检，直接返回 0。
    """
    try:
        base = float(base_interval or 0.0)
    except (TypeError, ValueError):
        base = 0.0
    q = None
    usable = True
    low_light = False
    reason = ""
    if isinstance(quality, dict):
        q = assess_frame_quality(quality,
                                 dark_luma_threshold=dark_luma_threshold)
        usable = bool(q.get("usable", True))
        low_light = not usable
        reason = str(q.get("reason") or "")
        if q.get("luma") is not None:
            brightness = q.get("luma")
    if base <= 0:
        return PatrolCadence(0.0, "disabled", False, False, brightness,
                             usable=usable, low_light=low_light,
                             reason=reason, quality=q)

    night = in_night_window(now, night_start, night_end)
    dark = False
    if q is not None:
        dark = not usable
    elif brightness is not None:
        try:
            dark = float(brightness) <= float(dark_luma_threshold)
        except (TypeError, ValueError):
            dark = False
    if str(power_state or "active") == "active":
        tier = "low_light" if low_light else "active"
        return PatrolCadence(base, tier, night, dark, brightness,
                             usable=usable, low_light=low_light,
                             reason=reason, quality=q)

    out = base
    sleep_on = float(sleep_patrol_sec or 0.0) > 0
    night_on = night and float(night_patrol_sec or 0.0) > 0
    dark_on = dark and float(dark_patrol_sec or 0.0) > 0
    if sleep_on:
        out = max(out, float(sleep_patrol_sec))
    if night_on:
        out = max(out, float(night_patrol_sec))
    if dark_on:
        out = max(out, float(dark_patrol_sec))

    if low_light:
        tier = "night_low_light" if night else "low_light"
    elif night_on and dark_on:
        tier = "night_dark"
    elif night_on:
        tier = "night"
    elif dark_on:
        tier = "dark"
    elif sleep_on and out > base:
        tier = "sleep"
    else:
        tier = "active"
    return PatrolCadence(out, tier, night, dark, brightness,
                         usable=usable, low_light=low_light,
                         reason=reason, quality=q)