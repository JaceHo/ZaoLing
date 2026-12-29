#!/usr/bin/env python3
"""用户可见文案脱敏：内部诊断/解析错误永不直接上屏、进语音或管理台提示。

内部事件、审计、日志继续保留原始 `JSON 损坏 / 解析失败 / 判定失败转人工 /
RuntimeError / HTTP 404` 等诊断信息以便排障；板端屏幕、状态栏、告警条、语音、
手机补图页与管理台用户可见摘要统一经过这里转成自然中文。
"""
from __future__ import annotations

import re

_TECH_RE = re.compile(
    r"(?:\bjson\b|json\s*损坏|解析失败|解析错误|格式错误|traceback|exception|"
    r"\berror\b|\b[a-z_][a-z0-9_]*(?:error|exception)\b|"
    r"判定失败|采集\s*/\s*判定失败|转人工|事件链|判定存疑|"
    r"httperror|urlerror|timeouterror|runtimeerror|typeerror|keyerror|"
    r"valueerror|invalidstatus|errno|no such file|permission denied|"
    r"connection refused|connection reset|timed out|timeout|camerabusy|"
    r"抓帧失败|播放失败|响应结构异常|连接失败|请求失败|"
    r"\bhttp\s*\d{3}\b|缺\s*websockets|expecting value|"
    r"unterminated string|line\s+\d+\s+column\s+\d+)",
    re.IGNORECASE,
)

SUMMARY_FALLBACK = "画面暂时看不清，稍后会再确认。"
DETAIL_FALLBACK = "暂时看不清，稍后自动再确认"
ALERT_FALLBACK = "暂时没看清画面，请留意现场，稍后会再确认。"
TIMEOUT_SUMMARY = "巡检识别暂时超时，正在自动重试。"
TIMEOUT_DETAIL = "识别暂时超时，稍后自动重试"
TIMEOUT_ALERT = "这一轮识别暂时超时，正在自动重试，请留意现场。"
TIMEOUT_SPOKEN = "巡检识别暂时超时，正在重试，请留意现场。"
SERVICE_SUMMARY = "巡检服务暂时不可用，正在自动重试。"
SERVICE_DETAIL = "识别服务暂时不可用，稍后自动重试"
SERVICE_ALERT = "巡检服务暂时不可用（视觉接口受限），请检查余额或服务配置。"
SERVICE_SPOKEN = "巡检服务暂时不可用，已暂停判断，请检查余额或服务配置。"
SERVICE_STATUS = "巡检服务暂不可用 · 请检查视觉余额/配置"

_TRANSIENT_PATROL_RE = re.compile(
    r"(?:timeouterror|timed?\s*out|\btimeout\b|urlerror|"
    r"connectionreseterror|connectionrefusederror|remotedisconnected|"
    r"badstatusline|incompleteread|http\s*5\d\d|5\d\d\s+(?:server|gateway))",
    re.IGNORECASE,
)
# 上游服务不可用（余额不足/鉴权/限流）：不是「摄像头画面看不清」。
# 402/insufficient_quota 是模型网关账户余额耗尽，401/403/429 同属服务侧受限。
_SERVICE_PATROL_RE = re.compile(
    r"(?:insufficient_quota|payment\s*required|quota\s*exceeded|"
    r"余额不足|配额不足|欠费|"
    r"http\s*(?:40[123]|429)\b|\b(?:401|402|403|429)\s+(?:payment|unauthorized|forbidden|too many))",
    re.IGNORECASE,
)
STATUS_FALLBACK = "刚才的操作没成功，请稍后再试。"
NOTICE_FALLBACK = "刚才的操作没成功，请稍后再试。"
RECIPE_FALLBACK = "这一步暂时没成功，请再试一次。"
LIVE_FALLBACK = "画面暂时不可用，稍后再看。"
OMNI_FALLBACK = "实时问答暂时不可用，请稍后再试。"
SPOKEN_FALLBACK = "刚才有点问题，请稍后再试。"


def looks_technical(text: str) -> bool:
    """是否含内部错误/解析术语（不应直接给用户看）。"""
    return bool(_TECH_RE.search(str(text or "")))


def _friendly(text, fallback: str) -> str:
    t = str(text or "").strip()
    if not t:
        return ""
    return fallback if looks_technical(t) else t


def is_transient_patrol_error(text) -> bool:
    """视觉判定是否属于网络/上游瞬时超时（不是「摄像头看不清」）。

    这类错误只该短退避后自动重试，不能让同画面 unknown 冷却 120 秒，
    也不能对用户宣称「画面看不清」。
    """
    return bool(_TRANSIENT_PATROL_RE.search(str(text or "")))


def is_service_unavailable_error(text) -> bool:
    """视觉/模型服务侧不可用（如 HTTP 402 余额不足），不是摄像头看不清。"""
    return bool(_SERVICE_PATROL_RE.search(str(text or "")))


def friendly_patrol_summary(text, *, fallback: str = SUMMARY_FALLBACK) -> str:
    """巡检报告摘要的用户态版本；正常文案原样保留。"""
    t = str(text or "").strip()
    if t and is_transient_patrol_error(t):
        return TIMEOUT_SUMMARY
    if t and is_service_unavailable_error(t):
        return SERVICE_SUMMARY
    return _friendly(t, fallback)


def friendly_patrol_detail(text, *, fallback: str = DETAIL_FALLBACK) -> str:
    """单个点位详情摘要的用户态版本。"""
    t = str(text or "").strip()
    if t and is_transient_patrol_error(t):
        return TIMEOUT_DETAIL
    if t and is_service_unavailable_error(t):
        return SERVICE_DETAIL
    return _friendly(t, fallback)


def friendly_patrol_alert(text, *, fallback: str = ALERT_FALLBACK) -> str:
    """告警条/语音告警的用户态版本：技术错误映射自然中文，正常告警原样保留。"""
    t = str(text or "").strip()
    if not t:
        return ""
    if is_transient_patrol_error(t):
        return TIMEOUT_ALERT
    if is_service_unavailable_error(t):
        return SERVICE_ALERT
    if looks_technical(t):
        return fallback
    return t


def friendly_spoken_alert(hazard, confidence: str = "") -> str:
    """TTS 告警文案：未知/失败/解析错误一律自然中文，不念内部状态。"""
    h = str(hazard or "").strip()
    c = str(confidence or "").strip()
    if is_transient_patrol_error(h):
        return TIMEOUT_SPOKEN
    if is_service_unavailable_error(h):
        return SERVICE_SPOKEN
    if c in ("未知", "unknown") or not h or looks_technical(h):
        return "巡检异常：画面暂时看不清，请人工确认。"
    return f"巡检提醒：{h}。"


def friendly_status(text, *, fallback: str = STATUS_FALLBACK) -> str:
    """状态栏/顶栏文案：技术异常转自然中文，正常业务文案原样保留。"""
    return _friendly(text, fallback)


def friendly_notice(text, *, fallback: str = NOTICE_FALLBACK) -> str:
    """短暂提示条文案。"""
    return _friendly(text, fallback)


def friendly_recipe_text(text, *, fallback: str = RECIPE_FALLBACK) -> str:
    """烹饪页提示/推荐说明文案。"""
    return _friendly(text, fallback)


def friendly_live_error(text) -> str:
    """实时画面失败提示：保留正常占位文案，脱敏抓帧/异常诊断。"""
    t = str(text or "").strip()
    if not t:
        return ""
    return LIVE_FALLBACK if looks_technical(t) else t


def friendly_omni_status(text, *, fallback: str = OMNI_FALLBACK) -> str:
    """实时问答状态：配对状态可保留；任何内部错误串统一成可恢复中文。"""
    t = str(text or "").strip()
    if not t:
        return ""
    low = t.lower()
    if low.startswith("实时问答失败"):
        return "实时问答失败，请稍后再试"
    if low.startswith("实时问答不可用"):
        return "实时问答不可用，请稍后再试"
    if not looks_technical(t) and not ("omni" in low and ("异常" in t or "失败" in t)):
        return t
    return fallback


def friendly_spoken_text(text, *, fallback: str = SPOKEN_FALLBACK) -> str:
    """任意 TTS 出口最后一道守门：含内部错误串时不念给用户。"""
    return _friendly(text, fallback)