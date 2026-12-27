#!/usr/bin/env python3
"""语音模式三项用户反馈回归：
1) 「今天吃点啥」按菜品推荐回答，不再误答今日营养统计；
2) 用户语音整句经本地 ASR 实时上屏到右侧「你问」；
3) 顶栏「语音」按钮回到原始左侧次级位置与轻量样式，不占主模式 Tab 队列。
"""
from __future__ import annotations

import struct
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from kitchen import board_ui, cooking, omni_realtime  # noqa: E402
from kitchen.voice_flow import classify_voice_mode_command  # noqa: E402
from kitchen import voice_attention  # noqa: E402
from test_recipe_voice_sota_p0_p1 import (  # noqa: E402
    _base_kwargs, _events, _make_ui, _press,
)


def _frame(amp: int) -> bytes:
    return struct.pack("<1600h", *([amp] * 1600))


def test_dish_question_prompt_has_recommendation_rule_and_suggestions():
    ctx = {
        "page": "patrol",
        "voice_mode": True,
        "return_page": "patrol",
        "ingredients": ["鸡蛋", "番茄", "冬瓜", "排骨"],
        "dish_suggestions": ["番茄炒蛋", "冬瓜排骨汤"],
        "diet": "今天粗估吃了369千卡，蔬菜300克，蛋白质16克",
        "dish": "冬瓜排骨汤",
    }
    prompt = omni_realtime.build_system_prompt(ctx)
    assert "今天吃点啥" in prompt and "是在让你推荐菜" in prompt
    assert "不是问已经吃了什么" in prompt
    assert "不要回答营养摄入或今日饮食统计" in prompt
    assert "今日饮食记录（仅当用户明确问吃了什么/热量/营养时使用" in prompt
    assert "按现有食材和口味可推荐的菜：番茄炒蛋、冬瓜排骨汤" in prompt


def test_voice_mode_context_carries_local_dish_suggestions(tmp_path):
    ui, touch = _make_ui()
    ui.pool.clear()
    ui.add_ingredients(["鸡蛋", "番茄"], "camera")
    touch.events = _press(ui.button_rects()["voice_btn"])
    captured = []
    state = {"t0": time.time()}

    def start_fn(ctx):
        captured.append(dict(ctx))
        sid = 51
        ctx["on_event"](sid, "ready", {})
        return {"ok": True, "session_id": sid, "mode": "inline"}

    board_ui.run_ui_loop(
        ui, lambda t: "", lambda p: {"normal": True},
        need_exit=lambda: (bool(captured) and time.time() - state["t0"] > 0.1)
                          or time.time() - state["t0"] > 6.0,
        **_base_kwargs(
            tmp_path, voice_mode_button=True, first_use_guide=False,
            sinks={"voice_callout": lambda m: None, "log_only": lambda m: None},
            listen_fn=lambda on_tick=None: "语音模式",
            omni_start_fn=start_fn, omni_stop_fn=lambda: None,
        ),
    )
    assert captured
    names = list(ui.pool.active_names())
    expect = [d["name"] for d in cooking.recommend_or_tell(
        names, top_k=3)["dishes"]]
    assert expect, "应能用鸡蛋+番茄本地推荐出菜"
    assert captured[0]["dish_suggestions"] == expect
    assert captured[0]["ingredients"] == names


def test_user_speech_tap_segments_utterance():
    tap = omni_realtime.UserSpeechTap(threshold=550.0)
    silence = _frame(0)
    speech = _frame(2500)
    assert tap.feed(silence) == []
    segs = []
    for _ in range(5):  # 0.5s 说话
        segs.extend(tap.feed(speech))
    for _ in range(6):  # 0.6s 静音后收句
        segs.extend(tap.feed(silence))
    assert len(segs) == 1
    assert len(segs[0]) >= 5 * 3200
    # 打断/播报期间 can_listen=False 会清空状态，不留半句
    tap.feed(speech * 3)
    assert tap.feed(speech, can_listen=False) == []
    assert tap.feed(silence * 8) == []


def test_user_speech_tap_short_noise_is_not_transcribed():
    tap = omni_realtime.UserSpeechTap(threshold=550.0)
    speech = _frame(2500)
    silence = _frame(0)
    segs = []
    segs.extend(tap.feed(speech))  # 仅 0.1s 噪声
    for _ in range(7):
        segs.extend(tap.feed(silence))
    assert segs == []


def test_realtime_engine_emits_user_text_and_filters_echo():
    got = []
    evt = threading.Event()

    def on_event(kind, payload):
        got.append((kind, dict(payload or {})))
        evt.set()

    eng = omni_realtime.RealtimeEngine(
        config=omni_realtime.OmniConfig(),
        frame_fn=lambda: None,
        audio_factory=lambda: None,
        on_event=on_event,
        user_asr_fn=lambda pcm: "今天吃点啥",
    )
    eng._transcribe_user_segment(_frame(2500) * 6)
    assert evt.wait(2.0)
    assert ("user_text", {"text": "今天吃点啥"}) in got

    # 助手回答文本被回声误收时不上屏为用户问题
    got.clear()
    evt.clear()
    eng._user_asr_busy = False
    eng._user_last_text = ""
    eng._text_buf = "今天吃点啥都行，冰箱里有鸡蛋和番茄。"
    eng._user_asr_fn = lambda pcm: "今天吃点啥都行"
    eng._transcribe_user_segment(_frame(2500) * 6)
    time.sleep(0.25)
    assert not any(k == "user_text" for k, _ in got)


def test_voice_user_text_updates_question_and_renders_live(tmp_path):
    ui, touch = _make_ui()
    ui.omni_available = True
    ui.pool.clear()
    ui.add_ingredients(["鸡蛋", "番茄"], "camera")
    touch.events = _press(ui.button_rects()["voice_btn"])
    state = {"t0": time.time()}

    def start_fn(ctx):
        sid = 52
        ctx["on_event"](sid, "ready", {})
        ctx["on_event"](sid, "text", {"text": "我在，你说。"})
        # MAP 不返回用户转写；本地 ASR 回传后右侧「你问」必须实时更新并清掉旧答
        ctx["on_event"](sid, "user_text", {"text": "今天吃点啥"})
        ctx["on_event"](sid, "text", {"text": "推荐番茄炒蛋或蒸蛋。"})
        return {"ok": True, "session_id": sid, "mode": "inline"}

    board_ui.run_ui_loop(
        ui, lambda t: "", lambda p: {"normal": True},
        need_exit=lambda: (ui.omni_question == "今天吃点啥"
                           and ui.omni_reply == "推荐番茄炒蛋或蒸蛋。")
                          or time.time() - state["t0"] > 6.0,
        **_base_kwargs(
            tmp_path, voice_mode_button=True, first_use_guide=False,
            sinks={"voice_callout": lambda m: None, "log_only": lambda m: None},
            omni_start_fn=start_fn, omni_stop_fn=lambda: None,
        ),
    )
    assert ui.omni_question == "今天吃点啥"
    assert ui.omni_reply == "推荐番茄炒蛋或蒸蛋。"
    ui.render()
    texts = [t[2] for t in ui._canvas.texts]
    assert "你问" in texts and "灶灵回答" in texts
    q_y = min(t[1] for t in ui._canvas.texts if "今天吃点啥" in t[2])
    a_y = min(t[1] for t in ui._canvas.texts if "推荐番茄炒蛋" in t[2])
    assert q_y < a_y
    evs = _events(tmp_path)
    assert any(e.get("event") == "omni_user_text"
               and e.get("text") == "今天吃点啥" for e in evs)


def test_voice_button_keeps_original_secondary_position_and_light_style():
    ui, _ = _make_ui()
    ui.page = "patrol"
    rects = ui.button_rects()
    w = ui.w
    assert rects["voice_btn"] == (w - 472, 4, 112, 44)
    assert rects["tab_patrol"] == (w - 336, 4, 84, 44)
    assert rects["tab_recipe"] == (w - 246, 4, 84, 44)
    ui.render()
    assert any(r[:4] == (w - 472, 4, 112, 44)
               and r[4] == board_ui.CARD_LIGHT for r in ui._canvas.rects)
    voice_text = [t for t in ui._canvas.texts if t[2] == "语音"]
    assert voice_text and voice_text[0][3] == board_ui.BLUE
    # 有记录页时：巡检/烹饪/记录三 Tab，语音按钮仍在原位、仍为轻量样式
    ui.audit_path = "/tmp/audit.jsonl"
    rects2 = ui.button_rects()
    assert rects2["voice_btn"] == (w - 472, 4, 112, 44)
    assert rects2["tab_audit"] == (w - 216, 4, 54, 44)
    # 语音模式激活：按钮保持原位，仅高亮、不带 ON 角标
    ui.omni_state = "active"
    ui.omni_status = "正在听你说…"
    rects3 = ui.button_rects()
    assert rects3["voice_btn"] == (w - 472, 4, 112, 44)
    assert {"tab_patrol", "tab_recipe", "tab_audit", "omni_stop"} <= set(rects3)
    ui.render()
    assert any(r[:4] == (w - 472, 4, 112, 44)
               and r[4] == board_ui.ACCENT for r in ui._canvas.rects)
    assert not any(t[2] == "ON" for t in ui._canvas.texts)


def test_voice_mode_control_command_classifier_is_narrow():
    assert classify_voice_mode_command("烹饪模式") == "recipe"
    assert classify_voice_mode_command("切到烹饪模式") == "recipe"
    assert classify_voice_mode_command("回到烹饪模式") == "recipe"
    assert classify_voice_mode_command("小灵，烹饪模式") == "recipe"
    assert classify_voice_mode_command("巡检模式") == "patrol"
    assert classify_voice_mode_command("切换到巡检模式") == "patrol"
    assert classify_voice_mode_command("结束烹饪模式") == "patrol"
    assert classify_voice_mode_command("退出语音模式") == "exit"
    assert classify_voice_mode_command("结束语音对话") == "exit"
    # 自由问答不能被当成切页口令，否则语音模式里问菜会直接被踢回烹饪页
    for q in ("今天吃点啥", "今天吃什么", "推荐一道菜", "烹饪模式里有什么菜",
              "西红柿炒蛋要炒多久", "语音模式", "小灵", "今天天气怎么样"):
        assert classify_voice_mode_command(q) is None, q


def test_voice_mode_cooking_command_really_stops_omni_and_switches_ui(tmp_path):
    ui, touch = _make_ui()
    ui.omni_available = True
    ui.page = "patrol"
    ui.last_main_page = "patrol"
    touch.events = _press(ui.button_rects()["voice_btn"])
    stopped, spoken, started = [], [], []
    state = {"t0": time.time()}

    def start_fn(ctx):
        started.append(dict(ctx))
        sid = 61
        ctx["on_event"](sid, "ready", {})
        # 用户说的模式口令先经本地 ASR 上屏；即使模型随后嘴上说已切换，
        # 也必须已停止 Omni 并真实切到烹饪页，模型短句不能再上屏/播报。
        ctx["on_event"](sid, "user_text", {"text": "烹饪模式"})
        ctx["on_event"](sid, "text", {"text": "好的，已经切换到烹饪模式。"})
        return {"ok": True, "session_id": sid, "mode": "inline"}

    def stop_fn():
        stopped.append(ui.omni_state)

    board_ui.run_ui_loop(
        ui, lambda t: "", lambda p: {"normal": True},
        need_exit=lambda: (ui.page == "recipe" and not ui.omni_state)
                          or time.time() - state["t0"] > 6.0,
        **_base_kwargs(
            tmp_path, voice_mode_button=True, first_use_guide=False,
            sinks={"voice_callout": spoken.append, "log_only": lambda m: None},
            omni_start_fn=start_fn, omni_stop_fn=stop_fn,
        ),
    )
    assert started and started[0]["page"] == "patrol"
    assert stopped == ["active"], "模式口令必须停止 Omni 实时会话"
    assert ui.page == "recipe" and ui.last_main_page == "recipe"
    assert ui.omni_state == "" and ui.omni_question == "" and ui.omni_reply == ""
    assert not any("已经切换" in s for s in spoken), spoken
    ui.render()
    texts = [t[2] for t in ui._canvas.texts]
    assert "灶灵回答" not in texts, "切页后不应还停留在语音模式右栏"
    ev = _events(tmp_path)
    assert any(e.get("event") == "omni_mode_switch"
               and e.get("text") == "烹饪模式" and e.get("target") == "recipe"
               for e in ev), ev
    assert any(e.get("event") == "voice_mode_switch"
               and e.get("target") == "recipe" and e.get("source") == "omni"
               for e in ev), ev
    assert any(e.get("event") == "omni_stop"
               and e.get("reason") == "mode_switch" for e in ev), ev
    assert not any(e.get("event") == "omni_user_text"
                   and e.get("text") == "烹饪模式" for e in ev), \
        "模式口令应走 omni_mode_switch，不应被当作普通提问"


def test_voice_mode_patrol_command_exits_overlay_to_patrol_page(tmp_path):
    ui, touch = _make_ui()
    ui.omni_available = True
    ui.page = "recipe"
    ui.last_main_page = "recipe"
    touch.events = _press(ui.button_rects()["voice_btn"])
    stopped = []
    state = {"t0": time.time()}

    def start_fn(ctx):
        sid = 62
        ctx["on_event"](sid, "ready", {})
        ctx["on_event"](sid, "user_text", {"text": "巡检模式"})
        return {"ok": True, "session_id": sid, "mode": "inline"}

    def stop_fn():
        stopped.append(ui.omni_state)

    board_ui.run_ui_loop(
        ui, lambda t: "", lambda p: {"normal": True},
        need_exit=lambda: (ui.page == "patrol" and not ui.omni_state)
                          or time.time() - state["t0"] > 6.0,
        **_base_kwargs(
            tmp_path, voice_mode_button=True, first_use_guide=False,
            sinks={"voice_callout": lambda m: None, "log_only": lambda m: None},
            omni_start_fn=start_fn, omni_stop_fn=stop_fn,
        ),
    )
    assert stopped == ["active"]
    assert ui.page == "patrol" and ui.last_main_page == "patrol"
    assert ui.omni_state == ""
    ev = _events(tmp_path)
    assert any(e.get("event") == "omni_mode_switch"
               and e.get("target") == "patrol" for e in ev), ev
    assert any(e.get("event") == "voice_mode_switch"
               and e.get("target") == "patrol" and e.get("source") == "omni"
               for e in ev), ev


def test_echo_text_matcher_catches_previous_reply_but_not_new_question():
    reply = "今天可以吃番茄炒蛋或者蒸蛋，冰箱里有鸡蛋和番茄。"
    assert voice_attention.looks_like_echo_text("可以吃番茄炒蛋或者蒸蛋", reply)
    assert voice_attention.looks_like_echo_text("今天可以吃番茄炒蛋或者蒸蛋", reply)
    # ASR 小噪声（个别字错/多字）仍应判回声
    assert voice_attention.looks_like_echo_text("可以吃番茄炒蛋或者蒸蛋呢", reply)
    assert not voice_attention.looks_like_echo_text("今天吃点啥", reply)
    assert not voice_attention.looks_like_echo_text("那要炒几分钟", reply)
    assert not voice_attention.looks_like_echo_text("好", reply)


def test_realtime_engine_filters_previous_reply_echo_after_listen_cleared():
    got = []
    evt = threading.Event()

    def on_event(kind, payload):
        got.append((kind, dict(payload or {})))
        evt.set()

    def asr(_pcm):
        return asr.next_text

    eng = omni_realtime.RealtimeEngine(
        config=omni_realtime.OmniConfig(),
        frame_fn=lambda: None,
        audio_factory=lambda: None,
        on_event=on_event,
        user_asr_fn=asr,
    )
    reply = "今天可以吃番茄炒蛋或者蒸蛋，冰箱里有鸡蛋和番茄。"
    # 模拟 listen 事件已经清空 _text_buf，但上一轮回答快照仍在 8s 回声窗内
    eng._assistant_echo_history.append((time.monotonic(), reply))

    asr.next_text = "可以吃番茄炒蛋或者蒸蛋"
    eng._transcribe_user_segment(_frame(2500) * 6)
    time.sleep(0.25)
    assert not any(k == "user_text" for k, _ in got), got
    assert any(k == "user_text" for k, _ in got) is False

    # 新的真实问题不能被误过滤
    eng._user_asr_busy = False
    evt.clear()
    asr.next_text = "那需要炒几分钟"
    eng._transcribe_user_segment(_frame(2500) * 6)
    assert evt.wait(2.0)
    assert any(k == "user_text" and p.get("text") == "那需要炒几分钟"
               for k, p in got), got

    # 模式口令即使与上一轮回答文本有重叠也必须放行
    got.clear()
    evt.clear()
    eng._user_asr_busy = False
    eng._assistant_echo_history.append((time.monotonic(), "你可以说烹饪模式来切换。"))
    asr.next_text = "烹饪模式"
    eng._transcribe_user_segment(_frame(2500) * 6)
    assert evt.wait(2.0)
    assert any(k == "user_text" and p.get("text") == "烹饪模式" for k, p in got), got


def test_voice_ui_does_not_write_assistant_echo_into_question_area(tmp_path):
    ui, touch = _make_ui()
    ui.omni_available = True
    ui.pool.clear()
    ui.add_ingredients(["鸡蛋", "番茄"], "camera")
    touch.events = _press(ui.button_rects()["voice_btn"])
    state = {"t0": time.time()}

    def start_fn(ctx):
        sid = 71
        ctx["on_event"](sid, "ready", {})
        ctx["on_event"](sid, "text", {
            "text": "今天可以吃番茄炒蛋或者蒸蛋，冰箱里有鸡蛋和番茄。"})
        # 上一轮回答被扬声器回收后本地 ASR 误识别成「用户问题」：引擎已过滤，
        # UI 再兜底一次，绝不能写入「你问」并清空「灶灵回答」。
        ctx["on_event"](sid, "user_text", {"text": "可以吃番茄炒蛋或者蒸蛋"})
        return {"ok": True, "session_id": sid, "mode": "inline"}

    board_ui.run_ui_loop(
        ui, lambda t: "", lambda p: {"normal": True},
        need_exit=lambda: time.time() - state["t0"] > 0.4,
        **_base_kwargs(
            tmp_path, voice_mode_button=True, first_use_guide=False,
            sinks={"voice_callout": lambda m: None, "log_only": lambda m: None},
            omni_start_fn=start_fn, omni_stop_fn=lambda: None,
        ),
    )
    assert ui.omni_question == "", "回答回声不得出现在「你问」"
    assert "番茄炒蛋" in ui.omni_reply, "上一轮 AI 回答应保留在「灶灵回答」"
    ev = _events(tmp_path)
    assert any(e.get("event") == "omni_user_text_echo"
               and e.get("text") == "可以吃番茄炒蛋或者蒸蛋" for e in ev), ev
    assert not any(e.get("event") == "omni_user_text"
                   and e.get("text") == "可以吃番茄炒蛋或者蒸蛋" for e in ev), ev


def test_send_loop_blocks_user_asr_while_speaker_plays_and_after_tail():
    import asyncio

    async def go():
        jpeg = b"\xff\xd8kitchen\xff\xd9"

        class Session:
            async def send_input(self, pcm, frame, *, force_listen=False):
                return None

        class Audio:
            def mic_healthy(self):
                return True

        class Player:
            def __init__(self):
                self.until = time.monotonic() + 0.10

            def playing(self):
                return time.monotonic() < self.until

        cfg = omni_realtime.OmniConfig(input_pace_s=0.0, poll_s=0.01)
        stop = threading.Event()
        eng = omni_realtime.RealtimeEngine(
            config=cfg, frame_fn=lambda: jpeg, audio_factory=None,
            ws_connect=lambda _k, _u: None, stop_event=stop,
        )
        eng._send_lock = asyncio.Lock()
        eng._user_tap = object()
        seen = []
        eng._feed_user_asr = lambda pcm, can_listen: seen.append(bool(can_listen))
        units: asyncio.Queue = asyncio.Queue()
        recv_task = asyncio.create_task(asyncio.sleep(60))

        async def feed():
            for _ in range(30):
                units.put_nowait(b"\x01\x00" * 16000)
                await asyncio.sleep(0.10)
            stop.set()

        feeder = asyncio.create_task(feed())
        try:
            await asyncio.wait_for(
                eng._send_loop(Session(), Audio(), units, recv_task, player=Player()),
                timeout=5.0)
        finally:
            feeder.cancel()
            recv_task.cancel()
        assert len(seen) >= 8, seen
        assert seen[0] is False, "扬声器播放期间绝不能采本地用户 ASR"
        assert seen[-1] is True, "播放结束并过尾音窗后应恢复采集"
        first_ok = seen.index(True)
        assert first_ok >= 3, f"尾音窗未生效：{seen}"

    asyncio.run(go())
