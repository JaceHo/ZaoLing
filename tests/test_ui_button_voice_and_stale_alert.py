#!/usr/bin/env python3
"""UI 按钮文字语音指令（二级指令）+ 巡检旧红条自动清除。

用户场景：
1. 说「立即巡检」必须等同于点「立即巡检」按钮（真正触发一轮手动巡检，而不是
   被模式分类吞掉只回一句「就在巡检模式」；已在巡检中则明确回应已在巡检）；
   「我在这里 / 切到离开厨房 / 切到在家 / 手机补图 / 随口说 / 上页 / 下页 / 记录 / 语音」
   等同点击当前页面同名按钮。
2. 画面恢复清晰、巡检明确 safe 且无异常点位后，旧的「暂时没看清画面…」红条要
   自动撤掉（含 no_new_events 的静态复检轮次），不能一直挂到用户点确认。
3. 裸「灶灵 / 造宁 / 小宁」也能在任意页面唤醒 Omni 语音模式；「灶灵，下一步」
   带后续口令仍走本地确定性路由。
"""
from __future__ import annotations

import queue
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import pytest  # noqa: E402

from kitchen import board_ui, voice_attention, voice_flow  # noqa: E402
from kitchen.state import KitchenState  # noqa: E402
from test_recipe_voice_sota_p0_p1 import (  # noqa: E402
    _base_kwargs, _events, _make_ui, _recipe_ready,
)
from test_xiaoling_omni_wake import _run_voice_case  # noqa: E402

SAFE_REPORT = {
    "ts": time.time(), "risk": "safe", "summary": "灶台和水槽都正常。",
    "detail": [{"target_label": "灶台", "normal": True},
               {"target_label": "水槽", "normal": True}],
    "abnormal": [], "points": 2, "new_events": 1,
}


def test_classify_ui_button_voice_commands():
    assert voice_flow.classify_ui_command("立即巡检") == ("patrol", "")
    # 真机 ASR 同音误写「立即训建。」也必须命中「立即巡检」按钮
    assert voice_flow.classify_ui_command("立即训建。") == ("patrol", "")
    assert voice_flow.classify_ui_command("马上寻建") == ("patrol", "")
    assert voice_flow.classify_ui_command("巡鉴一下") == ("patrol", "")
    assert voice_flow.classify_ui_command("巡检一下") == ("patrol", "")
    assert voice_flow.classify_ui_command("我在这里") == ("ack", "")
    assert voice_flow.classify_ui_command("切到离开厨房") == ("toggle_mode", "away")
    assert voice_flow.classify_ui_command("切到在家") == ("toggle_mode", "home")
    assert voice_flow.classify_ui_command("记录") == ("tab_audit", "")
    assert voice_flow.classify_ui_command("语音") == ("voice_btn", "")
    assert voice_flow.classify_ui_command("手机补图") == ("recipe_upload_btn", "")
    assert voice_flow.classify_ui_command("收补图") == ("recipe_upload_btn", "")
    assert voice_flow.classify_ui_command("随口说") == ("recipe_voice_btn", "")
    assert voice_flow.classify_ui_command("上页") == ("pool_prev", "")
    assert voice_flow.classify_ui_command("下页") == ("pool_next", "")
    # 普通聊天/既有模式切换口令不被二级指令吞掉
    assert voice_flow.classify_ui_command("今天天气怎么样") is None
    assert voice_flow.classify_ui_command("开始巡检") is None
    assert voice_flow.classify_ui_command("烹饪模式") is None
    assert voice_flow.classify_ui_command("正在训练模型") is None


def test_patrol_asr_homophones_route_everywhere():
    # 真机日志实锤：同音变体要同时覆盖按钮指令、常驻模式切换、语音模式口令。
    assert voice_flow.classify_mode_command("训建模式", ambient=True) == "patrol"
    assert voice_flow.classify_mode_command("训建", ambient=True) == "patrol"
    assert voice_flow.classify_voice_mode_command("训建模式") == "patrol"
    assert voice_flow.classify_ui_command("立即训建。") == ("patrol", "")


def test_bare_brand_wake_and_asr_variants(tmp_path, monkeypatch):
    monkeypatch.setattr(board_ui, "OMNI_WAKE_FOLLOWUP_GRACE_S", 0.05)
    assert voice_attention.is_bare_brand_wake("灶灵")
    assert voice_attention.is_bare_brand_wake("造宁")
    assert not voice_attention.is_bare_brand_wake("灶灵，下一步")
    assert voice_attention.is_omni_wake_word("小宁")
    assert voice_attention.strip_omni_wake_word("小宁，下一步") == (True, "下一步")
    for i, (phrase, want_wake) in enumerate((
            ("灶灵", "灶灵"), ("造宁", "灶灵"), ("小宁", "小灵"))):
        d = tmp_path / str(i)
        d.mkdir()
        ui, started, spoken, evs = _run_voice_case(d, phrase, page="patrol")
        assert started, f"巡检页裸唤醒 {phrase} 应拉起 Omni"
        ctx = started[0]
        assert ctx["page"] == "patrol"
        assert ctx["wake_word"] == want_wake
        assert ctx["trigger"] == "wake"
        assert any(e["event"] == "omni_start" for e in evs)


def test_voice_immediate_patrol_runs_once_and_busy_replies(tmp_path, monkeypatch):
    ui, _touch = _make_ui()
    ui.page = "patrol"
    q: queue.Queue = queue.Queue()
    q.put("立即巡检")
    spoken: list[str] = []
    started = threading.Event()
    release = threading.Event()
    calls: list[dict] = []

    def fake_patrol(*_a, **kw):
        calls.append(dict(kw))
        started.set()
        release.wait(3.0)
        return dict(SAFE_REPORT)

    monkeypatch.setattr(board_ui, "patrol", fake_patrol)
    sent_second = {"v": False}

    def live():
        if started.is_set() and not sent_second["v"]:
            sent_second["v"] = True
            q.put("立即巡检")
        return None

    try:
        board_ui.run_ui_loop(
            ui, lambda t: "", lambda p: {"normal": True},
            need_exit=lambda: (
                sent_second["v"]
                and any("马上开始巡检" in s for s in spoken)
                and any("已经在巡检了" in s for s in spoken)),
            **_base_kwargs(tmp_path, live_frame_fn=live, voice_queue=q,
                           sinks={"voice_callout": spoken.append,
                                  "log_only": lambda m: None}),
        )
    finally:
        release.set()
    evs = _events(tmp_path)
    assert any(e["event"] == "voice_ui_command" and e.get("action") == "patrol"
               and e.get("outcome") == "started" for e in evs), evs
    assert any(e["event"] == "voice_ui_command" and e.get("action") == "patrol"
               and e.get("outcome") == "already_running" for e in evs), evs
    assert len(calls) == 1, "巡检进行中说立即巡检不得并发开第二轮"
    assert any("马上开始巡检" in s for s in spoken), spoken
    assert any("已经在巡检了" in s for s in spoken), spoken


def test_voice_immediate_patrol_accepts_asr_homophone(tmp_path, monkeypatch):
    """真机复现：ASR 把「立即巡检」识别成「立即训建。」仍要触发手动巡检。"""
    ui, _touch = _make_ui()
    ui.page = "patrol"
    q: queue.Queue = queue.Queue()
    q.put("立即训建。")
    spoken: list[str] = []
    calls: list[dict] = []

    def fake_patrol(*_a, **kw):
        calls.append(dict(kw))
        return dict(SAFE_REPORT)

    monkeypatch.setattr(board_ui, "patrol", fake_patrol)
    board_ui.run_ui_loop(
        ui, lambda t: "", lambda p: {"normal": True},
        need_exit=lambda: (
            any("马上开始巡检" in s for s in spoken)
            and any(e["event"] == "voice_ui_command" for e in _events(tmp_path))),
        **_base_kwargs(tmp_path, voice_queue=q,
                       sinks={"voice_callout": spoken.append,
                              "log_only": lambda m: None}),
    )
    evs = _events(tmp_path)
    assert any(e["event"] == "voice_ui_command" and e.get("action") == "patrol"
               and e.get("outcome") == "started" for e in evs), evs
    assert len(calls) == 1, calls
    assert any("马上开始巡检" in s for s in spoken), spoken


def test_voice_ack_button_text_clears_alert_like_tap(tmp_path, monkeypatch):
    ui, _touch = _make_ui()
    ui.page = "patrol"
    ui.alert = "暂时没看清画面，请留意现场，稍后会再确认。"
    ui.risk = "unknown"
    q: queue.Queue = queue.Queue()
    q.put("我在这里")
    spoken: list[str] = []
    release = threading.Event()

    def fake_patrol(*_a, **_kw):
        release.wait(3.0)
        return dict(SAFE_REPORT)

    monkeypatch.setattr(board_ui, "patrol", fake_patrol)
    try:
        board_ui.run_ui_loop(
            ui, lambda t: "", lambda p: {"normal": True},
            need_exit=lambda: (
                ui.alert is None and ui.acknowledged
                and any("确认你在场" in s for s in spoken)),
            **_base_kwargs(tmp_path, voice_queue=q,
                           sinks={"voice_callout": spoken.append,
                                  "log_only": lambda m: None}),
        )
    finally:
        release.set()
    assert ui.alert is None and ui.acknowledged is True
    evs = _events(tmp_path)
    assert any(e["event"] == "voice_ui_command" and e.get("action") == "ack"
               for e in evs), evs
    assert any(e["event"] == "ack" and e.get("source") == "voice"
               for e in evs), evs
    assert any("确认你在场" in s for s in spoken), spoken


def test_voice_toggle_mode_uses_explicit_target_not_blind_toggle(tmp_path, monkeypatch):
    ui, _touch = _make_ui()
    ui.page = "patrol"
    q: queue.Queue = queue.Queue()
    q.put("切到离开厨房")
    spoken: list[str] = []
    release = threading.Event()
    seen_modes: list[str] = []

    def fake_patrol(*_a, **_kw):
        release.wait(3.0)
        return dict(SAFE_REPORT)

    monkeypatch.setattr(board_ui, "patrol", fake_patrol)
    sent_repeat = {"v": False}

    def live():
        if ui.mode == "away" and not sent_repeat["v"]:
            # 已在离开厨房模式时再说一次「切到离开厨房」不得被 toggle 成在家
            sent_repeat["v"] = True
            q.put("切到离开厨房")
        return None

    try:
        board_ui.run_ui_loop(
            ui, lambda t: "", lambda p: {"normal": True},
            on_state=lambda s: seen_modes.append(s.mode),
            need_exit=lambda: (
                sent_repeat["v"] and any("已经在离开厨房模式了" in s for s in spoken)),
            **_base_kwargs(tmp_path, live_frame_fn=live, voice_queue=q,
                           sinks={"voice_callout": spoken.append,
                                  "log_only": lambda m: None}),
        )
    finally:
        release.set()
    assert ui.mode == "away"
    assert seen_modes and seen_modes[-1] == "away"
    evs = _events(tmp_path)
    assert any(e["event"] == "voice_ui_command"
               and e.get("action") == "toggle_mode"
               and e.get("outcome") == "already" for e in evs), evs
    assert any("已经在离开厨房模式了" in s for s in spoken), spoken


def test_recipe_upload_button_voice_dispatches_like_tap(tmp_path):
    ui, _touch = _make_ui()
    ui.page = "recipe"
    ui.pool.clear()
    ui.add_ingredients(["西红柿", "鸡蛋"], "camera")
    ui.pool_confirm = True
    ui.recipe_confirmed = False
    assert "recipe_upload_btn" in ui.button_rects()
    q: queue.Queue = queue.Queue()
    q.put("手机补图")
    requests: list[tuple] = []

    def request_upload(reason, dishes):
        requests.append((reason, list(dishes)))

    board_ui.run_ui_loop(
        ui, lambda t: "", lambda p: {"normal": True},
        need_exit=lambda: bool(requests),
        **_base_kwargs(tmp_path, voice_queue=q, request_upload_fn=request_upload,
                       collect_upload_fn=lambda names: {"recognized": [], "sources": 0},
                       sinks={"log_only": lambda m: None}),
    )
    assert requests, "说「手机补图」应与点击同名按钮一样发补图请求"
    assert ui.upload_waiting is True
    evs = _events(tmp_path)
    assert any(e["event"] == "voice_ui_command"
               and e.get("action") == "recipe_upload_btn" for e in evs), evs
    assert any(e["event"] == "upload_requested" for e in evs), evs


def test_safe_report_clears_stale_unclear_alert_but_keeps_danger_alert():
    ui, _touch = _make_ui()
    ui.page = "patrol"
    ui.alert = "暂时没看清画面，请留意现场，稍后会再确认。"
    ui.risk = "unknown"
    ui.set_report(dict(SAFE_REPORT))
    assert ui.alert is None

    ui.alert = "灶台明火离人，请立即查看"
    ui.set_report({
        "ts": time.time(), "risk": "danger",
        "summary": "灶台明火离人，请立即查看",
        "detail": [{"target_label": "灶台", "normal": False,
                    "summary": "检测到明火且无人"}],
        "abnormal": ["stove"],
    })
    assert ui.alert == "灶台明火离人，请立即查看", "非 safe 报告不得自动清真实告警"


@pytest.mark.parametrize("no_new,reason", [
    (True, "patrol_no_new"),
    (False, "patrol_clear"),
])
def test_patrol_clear_frame_auto_clears_old_red_alert(tmp_path, monkeypatch,
                                                      no_new, reason):
    ui, _touch = _make_ui()
    ui.page = "patrol"
    ui.alert = "暂时没看清画面，请留意现场，稍后会再确认。"
    ui.risk = "unknown"
    ui.render()

    def fake_patrol(*_a, **_kw):
        rep = dict(SAFE_REPORT)
        rep["no_new_events"] = bool(no_new)
        if not no_new:
            rep["new_events"] = 1
        return rep

    monkeypatch.setattr(board_ui, "patrol", fake_patrol)
    board_ui.run_ui_loop(
        ui, lambda t: "", lambda p: {"normal": True},
        need_exit=lambda: (
            ui.alert is None
            and any(e["event"] == "alert_auto_cleared" and e.get("reason") == reason
                    for e in _events(tmp_path))),
        **_base_kwargs(tmp_path, sinks={"log_only": lambda m: None}),
    )
    assert ui.alert is None
    evs = _events(tmp_path)
    cleared = [e for e in evs if e["event"] == "alert_auto_cleared"]
    assert cleared and cleared[0].get("reason") == reason, evs


def test_service_quota_failure_degrades_without_red_alert_on_recipe(tmp_path, monkeypatch):
    """真实复现：视觉接口 402 时不能显示「暂时没看清画面」红条，也不能挡住烹饪页。"""
    ui, _touch = _make_ui()
    ui.page = "patrol"
    raw_report = {
        "ts": time.time(), "risk": "unknown", "points": 1,
        "summary": "巡检发现 1 处需要留意：判定存疑（无具体条目，见事件链）。",
        "detail": [{
            "target_label": "灶台", "target_id": "stove", "normal": False,
            "confidence": "未知", "summary": "判定失败（HTTPError）",
            "hazards": [], "_error": "HTTPError: HTTP Error 402: Payment Required",
        }],
        "abnormal": ["灶台"], "new_events": 1, "no_new_events": False,
    }
    monkeypatch.setattr(board_ui, "patrol", lambda *a, **kw: dict(raw_report))
    board_ui.run_ui_loop(
        ui, lambda t: "", lambda p: {"normal": True},
        need_exit=lambda: (
            bool(ui.service_issue)
            and any(e["event"] == "patrol_service_degraded"
                    for e in _events(tmp_path))),
        **_base_kwargs(tmp_path, sinks={"log_only": lambda m: None}),
    )
    assert ui.alert is None
    assert ui.service_issue == board_ui.SERVICE_ALERT
    assert ui.summary == board_ui.SERVICE_SUMMARY
    assert ui.detail and ui.detail[0]["summary"] == board_ui.SERVICE_DETAIL
    # 巡检页只显示服务降级状态，不弹「没看清画面」红条
    assert ui.status == board_ui.SERVICE_STATUS
    ui.render()
    patrol_text = "\n".join(t[2] for t in ui._disp.last.texts)
    assert "暂时没看清画面" not in patrol_text, patrol_text
    # 切回烹饪页后不能被巡检服务状态红条遮挡
    ui.page = "recipe"
    ui.render()
    recipe_text = "\n".join(t[2] for t in ui._disp.last.texts)
    assert "巡检服务暂时不可用" not in recipe_text, recipe_text
    assert "暂时没看清画面" not in recipe_text, recipe_text
    evs = _events(tmp_path)
    assert not any(e["event"].startswith("patrol_failed") for e in evs), evs
