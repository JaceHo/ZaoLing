#!/usr/bin/env python3
"""当前最新用户使用 case · 第四轮六角度真硬件声学回环（dev mode）。

承接 H1-H6 / C1-C6 / N1-N6 / P1-P6 / Q1-Q6，本轮只测 2026-12-25~26 最新落地
功能与真实声学链路的交叉，不重复已有轮次：

  R1 场景/用户旅程：顶栏只剩「语音」入口；真口述「教学模式」「实时对话」（加文本
       「问AI」）在巡检页直接进 Omni，绝不被误判成切页模式口令；菜谱页点「语音」
       说开放问题自动升级 Omni，mock 返回 handoff=map_omni_cam2 时必须压制切应用，
       留在灶灵 UI 提示不可用（无 omni_fallback_handoff）
  R2 场景/用户时序（唤醒词隔离）：真口述「小灵，为什么要先下锅」（SenseVoice 实测
       转成「小林为什么要先下锅？」）直接 voice_wake 进 Omni、首问去唤醒词、带上
       菜名/步骤/步数/食材/计时/偏好且步骤不前进；「你好小灵」裸唤醒无首问；
       真口述「下一步」仍走本地确定性步骤推进，不拉 Omni；「小灵通」不误唤醒
  R3 用户旅程/系统时序（共享食材本真口述闭环）：真口述「还有土豆」「没有鸡蛋」
       更新共享 pantry.json 且管理台 ConsoleApp.pantry_payload() 立即可见；
       移除鸡蛋后模拟相机识别到鸡蛋不复活，新 UI 重启加载共享本也不带回；
       pantry_loaded / voice_added / voice_removed 事件齐全
  R4 厨房时序/语义边界（L1.5 步骤常识 + 30s 接力窗）：真实菜谱「冬瓜排骨汤」第 1 步
       「排骨焯水」；真口述「排骨焯水用什么水」与 ASR 截短版「排骨焯水的水」都由
       culinary_tips 本地答冷水下锅（qa=True, intent=step_tip），不前进/不修复/不拉
       Omni；同一接力窗内真口述「为什么先炒鸡蛋」（ASR 带尾噪）自动 voice_auto
       升级，带菜/步骤上下文与 initial_question
  R5 厨房时序/用户时序（独立提醒最小惊讶）：真口述「四秒后提醒我」建 alarm_sec=4；
       「现在炒的咋样了」回答当前步与计时/提醒；「取消」只取消独立提醒、不取消步骤
       计时；随后步骤计时只响一次「该翻面了」，无 4 秒提醒播报，步骤不前进
  R6 无唤醒电视噪声护栏 + 真正向饮食记录：巡检页真口述「50个人」「为什么先炒鸡蛋」
       作为 ambient 输入不更新家庭档案、不启动 Omni、不播报；真口述「记一下这顿
       西红柿炒鸡蛋」正常写 diet_logged，饮食记录/审计链/默认 1 人档案正确

真实硬件链路：macOS `say`（Tingting）→ Mac mini Speakers → UGREEN USB 麦克风 →
真 SenseVoiceSmall ONNX ASR；VLM 识别 / 菜谱推荐 / 视觉核对 / 手机补图 / MiniCPM-o
全部确定性 mock，不调用远端模型。缺硬件/模型凭据时由 acoustic fixture 自动 skip。
运行：
  KITCHEN_ENV=dev KITCHEN_DEV_MIMIC=0 KITCHEN_TEST_HARDWARE=1 \
    pytest tests/test_latest_user_hardware_angles_round4.py -q -s
"""
from __future__ import annotations

import queue
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from kitchen import (  # noqa: E402
    audit_log, board_ui, cooking, diet_dialogue, diet_memory, pantry_store,
    recipe_qa, voice_attention,
)
from kitchen.console import ConsoleApp  # noqa: E402
from test_current_hardware_angles import acoustic  # noqa: E402,F401
from test_hardware_dev_angles import (  # noqa: E402
    _base_kwargs, _events, _make_ui, _press, _recipe_ready,
)
from test_latest_user_hardware_angles import _say  # noqa: E402

DISH_TOMATO = {
    "name": "西红柿炒鸡蛋", "mins": 10,
    "needs": ["西红柿", "鸡蛋"], "missing": [],
    "used": ["西红柿", "鸡蛋"], "tags": ["家常", "快"],
    "steps": ["西红柿切块", "炒鸡蛋", "合炒调味"], "timers": [],
}
DISH_ALARM = {
    "name": "独立提醒测试菜", "mins": 5,
    "needs": ["鸡蛋"], "missing": [], "used": ["鸡蛋"],
    "tags": ["家常"], "steps": ["下锅", "炒匀", "装盘"],
    "timers": [{"at": 1, "sec": 5, "say": "该翻面了"}],
}
REAL_SOUP = "冬瓜排骨汤"


def _real_recipe(name: str) -> dict:
    return next(dict(r) for r in cooking.load_recipes()
                if r.get("name") == name)


def _has_event(tmp_path, event: str, **fields) -> bool:
    return any(
        e.get("event") == event
        and all(e.get(k) == v for k, v in fields.items())
        for e in _events(tmp_path)
    )


def _events_of(tmp_path, event: str) -> list[dict]:
    return [e for e in _events(tmp_path) if e.get("event") == event]


def _run_loop(tmp_path, ui, *, live_fn, done, extra=None, timeout=15.0,
              q=None, listen_fn=None):
    q = q if q is not None else queue.Queue()
    spoken: list[str] = []
    t0 = time.time()

    def _done():
        return time.time() - t0 > timeout or done(ui, spoken, q)

    kw = dict(
        live_frame_fn=live_fn, voice_queue=q,
        sinks={"voice_callout": spoken.append, "log_only": lambda m: None},
    )
    if listen_fn is not None:
        kw["listen_fn"] = listen_fn
    if extra:
        kw.update(extra)
    rep = board_ui.run_ui_loop(
        ui, lambda t: "", lambda p: {"normal": True}, need_exit=_done,
        **_base_kwargs(tmp_path, **kw),
    )
    return rep, spoken


def test_r1_single_voice_alias_and_auto_handoff_stays_in_zaoling(
        tmp_path, acoustic):
    teach_h = _say(acoustic, "教学模式", "r4_r1_teach")
    live_h = _say(acoustic, "实时对话", "r4_r1_live")
    why_h = _say(acoustic, "为什么先炒鸡蛋", "r4_r1_why")
    assert recipe_qa.is_explicit_ai_request(teach_h), teach_h
    assert recipe_qa.is_explicit_ai_request(live_h), live_h
    assert recipe_qa.is_explicit_ai_request(why_h) is False, why_h

    # 1) 顶栏唯一「语音」入口：真口述 AI 口令优先于模式切页；「问AI」补文本末检
    for idx, phrase in enumerate((teach_h, live_h, "问AI")):
        sub = tmp_path / f"alias_{idx}"
        sub.mkdir()
        ui, touch = _make_ui()
        ui.page = "patrol"
        ui.omni_available = True
        touch.events = _press(ui.button_rects()["voice_btn"])
        started: list[dict] = []

        def start_fn(ctx, started=started):
            started.append(dict(ctx))
            return {"ok": True, "session_id": 41 + idx, "mode": "inline"}

        def listen(on_tick=None, phrase=phrase):
            return phrase

        _, _ = _run_loop(
            sub, ui, live_fn=lambda: None,
            done=lambda u, s, q, started=started: bool(started),
            listen_fn=listen, timeout=8.0,
            extra={"omni_start_fn": start_fn, "omni_stop_fn": lambda: None},
        )
        assert started, f"{phrase!r} 应从唯一「语音」入口直接进 Omni"
        assert ui.page == "patrol", f"{phrase!r} 不得被误判为切菜谱页"
        assert started[0].get("trigger") == "explicit", started[0]
        evs = _events(sub)
        assert any(e["event"] == "omni_start" and e.get("trigger") == "voice"
                   for e in evs), evs
        assert any(e["event"] == "voice_ai_request"
                   and e.get("trigger") == "explicit" and e.get("ok")
                   for e in evs), evs
        assert not any(e["event"] == "voice_mode_switch" for e in evs), evs

    # 2) 菜谱页点「语音」问开放问题 → voice_auto；服务端要求切外部应用时压制并留 UI
    sub = tmp_path / "handoff_suppressed"
    sub.mkdir()
    ui, touch = _make_ui()
    _recipe_ready(ui, [dict(DISH_TOMATO)], ingredients=["西红柿", "鸡蛋"])
    ui.omni_available = True
    touch.events = _press(ui.button_rects()["voice_btn"])
    calls: list[dict] = []

    def start_fn_handoff(ctx):
        calls.append(dict(ctx))
        return {"ok": False, "handoff": "map_omni_cam2",
                "reason": "InvalidStatus: HTTP 404"}

    rep, _ = _run_loop(
        sub, ui, live_fn=lambda: None,
        done=lambda u, s, q: bool(calls), timeout=8.0,
        listen_fn=lambda on_tick=None: why_h,
        extra={"omni_start_fn": start_fn_handoff,
               "omni_stop_fn": lambda: None},
    )
    assert calls, "推荐态开放问题应尝试 voice_auto 升级"
    assert calls[0].get("trigger") == "auto", calls[0]
    assert calls[0].get("initial_question"), calls[0]
    assert not (isinstance(rep, dict) and rep.get("handoff_app")), rep
    assert ui.page == "recipe"
    evs = _events(sub)
    sup = _events_of(sub, "omni_handoff_suppressed")
    assert sup and sup[0].get("trigger") == "voice_auto", evs
    assert sup[0].get("app") == "map_omni_cam2", sup
    assert not _events_of(sub, "omni_fallback_handoff"), evs
    assert "实时问答不可用" in ui.recipe_status, ui.recipe_status


def test_r2_xiaoling_real_asr_wake_context_vs_local_next(tmp_path, acoustic):
    wake_q = _say(acoustic, "小灵，为什么要先下锅", "r4_r2_wake_q")
    bare_wake = _say(acoustic, "你好小灵", "r4_r2_bare")
    next_h = _say(acoustic, "下一步", "r4_r2_next")
    assert voice_attention.is_omni_wake_word(wake_q), wake_q
    assert voice_attention.strip_omni_wake_word(wake_q)[1].startswith("为什么"), wake_q
    assert voice_attention.is_omni_wake_word(bare_wake), bare_wake
    assert voice_attention.is_omni_wake_word("小灵通") is False
    assert cooking.parse_command(next_h, strict=True) == ("next", None), next_h

    # 1) 带首问的唤醒：直接 voice_wake，不推进步骤，上下文完整
    sub = tmp_path / "wake_context"
    sub.mkdir()
    ui, touch = _make_ui()
    _recipe_ready(ui, [dict(DISH_ALARM)], ingredients=["鸡蛋"])
    ui.preferences.add(avoid_tags=["辣"], avoid_ingredients=["香菜"])
    touch.events = _press(ui.button_rects()["recipe_step"])
    q = queue.Queue()
    started: list[dict] = []
    st = {"sent": False}

    def live_send_wake():
        if ui.cook is not None and ui.cook_step and not st["sent"]:
            q.put(wake_q)
            st["sent"] = True
        return None

    def start_fn(ctx):
        started.append(dict(ctx))
        return {"ok": True, "session_id": 42, "mode": "inline"}

    _, _ = _run_loop(
        sub, ui, q=q, live_fn=live_send_wake,
        done=lambda u, s, qq: bool(started), timeout=8.0,
        extra={"omni_start_fn": start_fn, "omni_stop_fn": lambda: None},
    )
    assert started, "真实「小灵…」转写应触发 Omni 唤醒"
    ctx = started[0]
    assert ctx.get("trigger") == "wake", ctx
    assert ctx.get("wake_word") == "小灵", ctx
    iq = str(ctx.get("initial_question") or "")
    assert "为什么" in iq and "先下锅" in iq and "小林" not in iq, ctx
    assert ctx.get("dish") == DISH_ALARM["name"], ctx
    assert ctx.get("step") == "下锅" and ctx.get("step_index") == 1, ctx
    assert ctx.get("step_total") == 3, ctx
    assert ctx.get("ingredients") == ["鸡蛋"], ctx
    assert "计时" in str(ctx.get("timer") or ""), ctx
    prefs = ctx.get("preferences") or {}
    assert "辣" in (prefs.get("tags") or []), prefs
    assert "香菜" in (prefs.get("ingredients") or []), prefs
    assert ui.cook_idx == 1 and ui.cook_step == "下锅", (ui.cook_idx, ui.cook_step)
    evs = _events(sub)
    wakes = _events_of(sub, "voice_wake")
    assert wakes and wakes[0].get("wake") == "小灵"
    assert wakes[0].get("has_followup") is True
    assert any(e.get("trigger") == "voice_wake"
               and e.get("has_initial_question") is True
               for e in _events_of(sub, "omni_start")), evs
    assert "小灵已唤醒" in ui.recipe_status, ui.recipe_status

    # 2) 裸唤醒：「你好小灵」→ 你好，小林；无 initial_question，直接等用户说
    sub2 = tmp_path / "bare_wake"
    sub2.mkdir()
    ui2, _ = _make_ui()
    ui2.page = "patrol"
    q2 = queue.Queue()
    started2: list[dict] = []
    st2 = {"sent": False}

    def live_send_bare():
        if not st2["sent"]:
            q2.put(bare_wake)
            st2["sent"] = True
        return None

    _, _ = _run_loop(
        sub2, ui2, q=q2, live_fn=live_send_bare,
        done=lambda u, s, qq: bool(started2), timeout=8.0,
        extra={"omni_start_fn": lambda ctx: (
            started2.append(dict(ctx)) or {"ok": True, "session_id": 43}),
            "omni_stop_fn": lambda: None},
    )
    assert started2
    assert started2[0].get("trigger") == "wake"
    assert not started2[0].get("initial_question"), started2[0]
    assert "我在听" in ui2.recipe_status, ui2.recipe_status
    wakes2 = _events_of(sub2, "voice_wake")
    assert wakes2 and wakes2[0].get("has_followup") is False
    assert any(e.get("trigger") == "voice_wake"
               and e.get("has_initial_question") is False
               for e in _events_of(sub2, "omni_start"))

    # 3) 真口述「下一步」仍走本地步骤推进，不启动 Omni
    sub3 = tmp_path / "local_next"
    sub3.mkdir()
    ui3, touch3 = _make_ui()
    _recipe_ready(ui3, [dict(DISH_ALARM)], ingredients=["鸡蛋"])
    touch3.events = _press(ui3.button_rects()["recipe_step"])
    q3 = queue.Queue()
    st3 = {"sent": False}

    def live_send_next():
        if ui3.cook is not None and ui3.cook_step == "下锅" and not st3["sent"]:
            q3.put(next_h)
            st3["sent"] = True
        return None

    _, spoken3 = _run_loop(
        sub3, ui3, q=q3, live_fn=live_send_next,
        done=lambda u, s, qq: (u.cook_idx == 2 and any(
            "第2步" in str(x) or "炒匀" in str(x) for x in s)), timeout=8.0,
        extra={"omni_start_fn": lambda ctx: {"ok": True, "session_id": 44},
               "omni_stop_fn": lambda: None},
    )
    assert ui3.cook_idx == 2 and ui3.cook_step == "炒匀", (
        ui3.cook_idx, ui3.cook_step)
    evs3 = _events(sub3)
    assert not _events_of(sub3, "omni_start"), evs3
    assert not _events_of(sub3, "voice_wake"), evs3
    assert any("第2步" in str(x) or "炒匀" in str(x) for x in spoken3), spoken3


def test_r3_shared_pantry_real_voice_add_remove_camera_and_restart(
        tmp_path, acoustic):
    add_h = _say(acoustic, "还有土豆", "r4_r3_add")
    rm_h = _say(acoustic, "没有鸡蛋", "r4_r3_rm")
    path = tmp_path / "pantry.json"
    pantry_store.add_items(
        path, ["西红柿", "鸡蛋"], source="manual", note="冰箱里", now=100.0)
    console = ConsoleApp(tmp_path, now_fn=lambda: 1000.0)

    ui, _ = _make_ui()
    ui.page = "recipe"
    q = queue.Queue()
    stage = {"n": 0}

    def live():
        evs = _events(tmp_path)
        if stage["n"] == 0 and any(e["event"] == "pantry_loaded" for e in evs):
            q.put(add_h)
            stage["n"] = 1
        elif (stage["n"] == 1
              and any(e["event"] == "voice_added" for e in evs)
              and "土豆" in ui.pool.active_names()):
            q.put(rm_h)
            stage["n"] = 2
        return None

    _, spoken = _run_loop(
        tmp_path, ui, q=q, live_fn=live,
        done=lambda u, s, qq: (stage["n"] == 2
                               and _has_event(tmp_path, "voice_removed")
                               and any("已加入" in str(x) and "土豆" in str(x)
                                       for x in s)
                               and any("去掉" in str(x) and "鸡蛋" in str(x)
                                       for x in s)),
        timeout=10.0,
    )
    assert stage["n"] == 2
    assert "土豆" in ui.pool.active_names()
    assert ui.pool.sources_of("土豆") == ["voice"], ui.pool.sources_of("土豆")
    assert "鸡蛋" not in ui.pool.active_names()
    assert ui.pool.is_excluded("鸡蛋") is True
    assert any("土豆" in str(x) for x in spoken), spoken
    assert any("鸡蛋" in str(x) for x in spoken), spoken
    assert "去掉" in ui.recipe_status and "鸡蛋" in ui.recipe_status, ui.recipe_status

    evs = _events(tmp_path)
    assert any(e["event"] == "pantry_loaded" for e in evs), evs
    added = _events_of(tmp_path, "voice_added")
    removed = _events_of(tmp_path, "voice_removed")
    assert added and "土豆" in (added[0].get("ingredients") or []), added
    assert removed and "鸡蛋" in (removed[0].get("ingredients") or []), removed

    items = {x["name"]: x for x in console.pantry_payload()["items"]}
    assert "土豆" in items and items["土豆"]["source"] == "voice", items
    assert "鸡蛋" not in items, items
    assert items["西红柿"]["source"] == "manual", items
    assert items["西红柿"]["note"] == "冰箱里", items

    # 移除后相机再识别到鸡蛋：不得复活进共享本或活跃池
    added_cam = ui.add_ingredients(["鸡蛋"], "camera")
    assert added_cam == [], added_cam
    assert "鸡蛋" not in ui.pool.active_names()
    assert "鸡蛋" not in {x["name"] for x in console.pantry_payload()["items"]}

    # 新 UI 实例重启加载共享本：仍只有西红柿+土豆，不带回鸡蛋
    sub_restart = tmp_path / "restart"
    sub_restart.mkdir()
    # 共享本路径随 log_path 同目录：把共享本复制到重启子目录模拟同一块板
    import shutil
    shutil.copy2(path, sub_restart / "pantry.json")
    ui2, _ = _make_ui()
    _run_loop(
        sub_restart, ui2, live_fn=lambda: None,
        done=lambda u, s, qq: _has_event(sub_restart, "pantry_loaded"),
        timeout=5.0,
    )
    assert "鸡蛋" not in ui2.pool.active_names(), ui2.pool.active_names()
    assert {"西红柿", "土豆"} <= set(ui2.pool.active_names())
    assert any(e["event"] == "pantry_loaded" and e.get("count") == 2
               for e in _events(sub_restart))


def test_r4_step_tip_real_asr_and_followup_window_auto_omni(tmp_path, acoustic):
    tip_h = _say(acoustic, "排骨焯水用什么水", "r4_r4_tip")
    tip_short_h = _say(acoustic, "排骨焯水的水", "r4_r4_tip_short")
    why_h = _say(acoustic, "为什么先炒鸡蛋", "r4_r4_why")
    assert "焯水" in tip_h and "焯水" in tip_short_h, (tip_h, tip_short_h)
    assert recipe_qa.is_open_question(why_h) is True, why_h

    ui, touch = _make_ui()
    _recipe_ready(ui, [_real_recipe(REAL_SOUP)], ingredients=["排骨", "冬瓜"])
    touch.events = _press(ui.button_rects()["recipe_step"])
    q = queue.Queue()
    stage = {"n": 0}
    started: list[dict] = []

    def start_fn(ctx):
        started.append(dict(ctx))
        return {"ok": True, "session_id": 45, "mode": "inline"}

    def live():
        if ui.cook is None or ui.cook_step != "排骨焯水":
            return None
        if stage["n"] == 0 and ui.cook_idx == 1:
            q.put(tip_h)
            stage["n"] = 1
        elif stage["n"] == 1 and ui.cook_voice_until > time.time():
            tips = [e for e in _events_of(tmp_path, "voice_cook_cmd")
                    if e.get("qa")]
            if tips:
                q.put(tip_short_h)
                stage["n"] = 2
        elif stage["n"] == 2 and len(
                [e for e in _events_of(tmp_path, "voice_cook_cmd")
                 if e.get("qa")]) >= 2:
            q.put(why_h)
            stage["n"] = 3
        return None

    _, spoken = _run_loop(
        tmp_path, ui, q=q, live_fn=live,
        done=lambda u, s, qq: (stage["n"] == 3 and bool(started)
                               and sum("冷水下锅" in str(x) for x in s) >= 2),
        timeout=12.0,
        extra={"omni_start_fn": start_fn, "omni_stop_fn": lambda: None},
    )
    assert stage["n"] == 3
    assert ui.cook_idx == 1 and ui.cook_step == "排骨焯水", (
        ui.cook_idx, ui.cook_step)
    assert ui.cook_total == 4
    cmd_evs = _events_of(tmp_path, "voice_cook_cmd")
    tips = [e for e in cmd_evs if e.get("qa")]
    assert len(tips) >= 2, cmd_evs
    for e in tips[:2]:
        assert e.get("intent") == "step_tip", e
        assert e.get("unknown") is False, e
    assert any("冷水下锅" in str(x) for x in spoken), spoken
    assert not any("没听懂" in str(x) for x in spoken), spoken
    assert started, "接力窗内开放问题应自动升级 Omni"
    ctx = started[0]
    assert ctx.get("trigger") == "auto", ctx
    assert ctx.get("dish") == REAL_SOUP, ctx
    assert ctx.get("step") == "排骨焯水" and ctx.get("step_index") == 1, ctx
    iq = str(ctx.get("initial_question") or "")
    assert "为什么" in iq and "先炒鸡蛋" in iq, ctx
    assert any(e.get("trigger") == "auto" and e.get("ok")
               for e in _events_of(tmp_path, "voice_ai_request"))
    assert not _events_of(tmp_path, "voice_ignored_noise"), _events(tmp_path)
    assert ui.cook_idx == 1 and ui.cook_step == "排骨焯水"


def test_r5_independent_reminder_progress_cancel_keeps_step_timer(
        tmp_path, acoustic):
    alarm_h = _say(acoustic, "四秒后提醒我", "r4_r5_alarm")
    prog_h = _say(acoustic, "现在炒的咋样了", "r4_r5_progress")
    cancel_h = _say(acoustic, "取消", "r4_r5_cancel")
    assert cooking.parse_command(alarm_h, strict=True) == ("set_timer", 4), alarm_h
    assert cooking.parse_command(prog_h, strict=True) == ("status", None), prog_h
    assert cooking.parse_command(cancel_h, strict=True) == ("negated", None), cancel_h

    ui, touch = _make_ui()
    _recipe_ready(ui, [dict(DISH_ALARM)], ingredients=["鸡蛋"])
    touch.events = _press(ui.button_rects()["recipe_step"])
    q = queue.Queue()
    stage = {"n": 0}

    def live():
        evs = _events(tmp_path)
        if ui.cook is None or ui.cook_step != "下锅":
            return None
        if stage["n"] == 0:
            q.put(alarm_h)
            stage["n"] = 1
        elif stage["n"] == 1 and any(
                e["event"] == "cook_timer_set" and e.get("ok") for e in evs):
            q.put(prog_h)
            stage["n"] = 2
        elif stage["n"] == 2 and any(
                e["event"] == "voice_cook_cmd" and prog_h in str(e.get("text"))
                for e in evs):
            q.put(cancel_h)
            stage["n"] = 3
        return None

    def _r5_spoken_ok(s):
        return (any("4秒" in str(x) and "叫你" in str(x) for x in s)
                and any("第1步" in str(x) for x in s)
                and any("提醒已取消" in str(x) for x in s)
                and any("计时到了" in str(x) and "该翻面了" in str(x)
                        for x in s))

    _, spoken = _run_loop(
        tmp_path, ui, q=q, live_fn=live,
        done=lambda u, s, qq: (stage["n"] == 3
                               and _has_event(tmp_path, "cook_timer")
                               and _r5_spoken_ok(s)),
        timeout=18.0,
    )
    assert stage["n"] == 3
    evs = _events(tmp_path)
    sets = _events_of(tmp_path, "cook_timer_set")
    assert len(sets) == 1 and sets[0].get("ok") is True, sets
    assert float(sets[0].get("alarm_sec") or 0) == 4.0, sets[0]
    cancels = _events_of(tmp_path, "cook_timer_cancel")
    assert len(cancels) == 1 and cancels[0].get("ok") is True, cancels
    assert cancels[0].get("alarm_cancelled") is True, cancels[0]
    assert cancels[0].get("timer_cancelled") is False, cancels[0]
    assert any(prog_h in str(e.get("text") or "")
               for e in _events_of(tmp_path, "voice_cook_cmd")), evs
    fired = _events_of(tmp_path, "cook_timer")
    assert len(fired) == 1 and fired[0].get("fired") == [1], fired
    assert not _events_of(tmp_path, "cook_alarm"), evs
    assert any("4秒" in str(x) and "叫你" in str(x) for x in spoken), spoken
    assert any("第1步" in str(x) for x in spoken), spoken
    assert any("提醒已取消" in str(x) for x in spoken), spoken
    assert any("计时到了" in str(x) and "该翻面了" in str(x)
               for x in spoken), spoken
    assert not any("4秒到了" in str(x) for x in spoken), spoken
    assert ui.cook_idx == 1 and ui.cook_step == "下锅", (
        ui.cook_idx, ui.cook_step)
    alarm_view = getattr(ui.cook, "_alarm_view_at", None)
    if callable(alarm_view):
        assert alarm_view(time.time()) is None


def test_r6_tv_noise_guard_then_true_diet_log_and_profile_intact(
        tmp_path, acoustic):
    tv_count = _say(acoustic, "50个人", "r4_r6_tv_count")
    tv_question = _say(acoustic, "为什么先炒鸡蛋", "r4_r6_tv_q")
    log_h = _say(acoustic, "记一下这顿 西红柿炒鸡蛋", "r4_r6_log")
    assert diet_dialogue.classify_diet_intent(tv_count) == "none", tv_count
    assert recipe_qa.is_open_question(tv_question) is True, tv_question
    assert diet_dialogue.classify_diet_intent(log_h) == "diet_log", log_h

    ui, _ = _make_ui()
    ui.page = "patrol"
    ui.omni_available = True
    q = queue.Queue()
    spoken: list[str] = []
    st = {"n": 0, "spoken_before_log": None}
    omni_calls: list[dict] = []

    def start_fn(ctx):
        omni_calls.append(dict(ctx))
        return {"ok": True, "session_id": 46, "mode": "inline"}

    def live():
        if st["n"] == 0:
            q.put(tv_count)
            q.put(tv_question)
            st["n"] = 1
            st["t"] = time.time()
        elif st["n"] == 1 and time.time() - st["t"] > 0.35:
            st["spoken_before_log"] = list(spoken)
            q.put(log_h)
            st["n"] = 2
        return None

    _run_loop(
        tmp_path, ui, q=q, live_fn=live,
        done=lambda u, s, qq: (st["n"] == 2
                               and _has_event(tmp_path, "diet_logged")
                               and any("西红柿炒鸡蛋" in str(x) for x in s)),
        timeout=10.0,
        extra={"omni_start_fn": start_fn, "omni_stop_fn": lambda: None,
               "sinks": {"voice_callout": spoken.append,
                         "log_only": lambda m: None}},
    )
    assert st["n"] == 2
    evs = _events(tmp_path)
    assert not omni_calls, omni_calls
    assert not _events_of(tmp_path, "omni_start"), evs
    assert not _events_of(tmp_path, "voice_ai_request"), evs
    assert not _events_of(tmp_path, "diet_profile_updated"), evs
    assert not any(e["event"] in ("omni_fallback_handoff",)
                   for e in evs), evs
    heard = [str(e.get("text") or "") for e in _events_of(tmp_path, "voice_heard")]
    assert tv_count in heard, heard
    assert tv_question in heard, heard
    logs = _events_of(tmp_path, "diet_logged")
    assert len(logs) == 1 and logs[0].get("changed") is True, logs
    assert "西红柿炒鸡蛋" in str(logs[0].get("text") or ""), logs[0]
    # 电视噪声阶段不能有播报；开饭记账后的回复才允许出现
    assert st["spoken_before_log"] == [], st["spoken_before_log"]
    assert any("西红柿炒鸡蛋" in str(x) for x in spoken), spoken

    store = diet_memory.DietMemory(tmp_path / "diet_log.jsonl")
    assert store.members() == ["adult_general"], store.members()
    assert store.verify().get("ok") is True
    assert any(e.get("dish") == "西红柿炒鸡蛋" for e in store.entries())
    audit_path = tmp_path / "audit.jsonl"
    assert audit_log.verify_audit_chain(audit_path)["ok"] is True
    assert any(e.get("kind") == "diet" and e.get("action") == "log"
               for e in audit_log.read_audit(audit_path))
