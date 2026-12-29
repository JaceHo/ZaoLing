#!/usr/bin/env python3
"""巡检上游瞬时超时：不冒充「画面看不清」，不冷却 120s，快速重试。"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from kitchen import board_ui, user_text  # noqa: E402


def test_transient_timeout_copy_says_service_retry_not_camera_unclear():
    raw = "采集/判定失败（TimeoutError），转人工确认"
    assert user_text.is_transient_patrol_error(raw) is True
    assert user_text.friendly_patrol_detail(raw) == user_text.TIMEOUT_DETAIL
    assert user_text.friendly_patrol_summary("判定失败（TimeoutError）") == \
        user_text.TIMEOUT_SUMMARY
    assert "看不清" not in user_text.friendly_patrol_alert(raw)
    assert "重试" in user_text.friendly_spoken_alert("TimeoutError", "未知")
    # 非瞬时错误仍按旧口径脱敏，不能被误判成超时
    assert user_text.is_transient_patrol_error("判定失败（RuntimeError）") is False
    assert user_text.friendly_patrol_detail("采集/判定失败（RuntimeError），转人工确认") == \
        user_text.DETAIL_FALLBACK


def test_board_ui_detects_transient_failure_from_detail_and_summary():
    assert board_ui.patrol_report_transient_failure({
        "summary": "巡检发现 3 处需要留意：判定存疑（无具体条目，见事件链）。",
        "detail": [{"target_label": "灶台", "normal": False,
                    "summary": "判定失败（TimeoutError）"}],
    }) is True
    assert board_ui.patrol_report_transient_failure({
        "summary": "上一轮超时", "transient_error": True}) is True
    assert board_ui.patrol_report_transient_failure({
        "summary": "巡检发现 1 处需要留意：灶台锅具干烧风险。",
        "detail": [{"target_label": "灶台", "normal": False,
                    "summary": "右侧炒锅存在干烧风险"}],
    }) is False
    assert board_ui.patrol_report_transient_failure(None) is False


def test_prefilter_never_reuses_transient_timeout_for_120s(tmp_path):
    from PIL import Image
    from kitchen.prefilter import PrefilterState

    img = tmp_path / "static.jpg"
    Image.new("RGB", (64, 64), (90, 90, 90)).save(img, "JPEG")
    now = [1000.0]
    gate = PrefilterState(threshold=6.0, unknown_retry_sec=120.0,
                          clock=lambda: now[0])
    assert gate.lookup("stove", str(img)) is None
    gate.save("stove", {"normal": False, "confidence": "未知",
                        "summary": "判定失败（TimeoutError）"})
    now[0] = 1060.0
    # 同画面也必须重新请求 VLM，不进 unknown 冷却
    assert gate.lookup("stove", str(img)) is None
    assert gate.summary()["unknown_reused"] == 0
    assert gate.summary()["analyzed"] == 2

    # 非瞬时（JSON 损坏）仍遵守既有 unknown 冷却契约
    gate.save("stove", {"normal": False, "confidence": "未知",
                        "summary": "JSON 损坏"})
    now[0] = 1090.0
    reused = gate.lookup("stove", str(img))
    assert reused and reused["_prefilter"]["reused_unknown"] is True

def test_service_quota_error_is_not_camera_unclear_copy():
    raw = "判定失败（HTTPError） HTTPError: HTTP Error 402: Payment Required"
    assert user_text.is_service_unavailable_error(raw) is True
    assert user_text.friendly_patrol_summary(raw) == user_text.SERVICE_SUMMARY
    assert user_text.friendly_patrol_detail(raw) == user_text.SERVICE_DETAIL
    assert user_text.friendly_patrol_alert(raw) == user_text.SERVICE_ALERT
    assert "看不清" not in user_text.friendly_patrol_alert(raw)
    assert user_text.friendly_spoken_alert(raw, "未知") == user_text.SERVICE_SPOKEN
    # 普通代码异常/坏图仍不是「服务余额受限」，保持原有脱敏口径
    assert user_text.is_service_unavailable_error("判定失败（RuntimeError）") is False
    assert user_text.is_service_unavailable_error("判定失败（FileNotFoundError）") is False
