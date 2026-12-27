"""会话内任务挂起/恢复栈内核单测（SOTA 第七轮）。"""
from __future__ import annotations

import json

from kitchen import task_stack


def test_suspend_phrases_cover_common_variants():
    for text in ("停一下", "先等等", "暂停一下", "先暂停", "挂起任务",
                 "先挂起", "等一下", "我接个电话", "停一下！", "先等等吧"):
        assert task_stack.is_suspend_request(text), text
    for text in ("下一步", "继续", "继续做", "今天吃什么", "结束烹饪模式",
                 "暂停计时", "暂停"):
        assert not task_stack.is_suspend_request(text), text


def test_stack_resume_phrases_do_not_steal_existing_continue_next():
    for text in ("回来继续", "回到刚才的任务", "恢复挂起的任务",
                 "继续刚才的任务", "任务恢复", "接着刚才的任务"):
        assert task_stack.is_stack_resume_request(text), text
    for text in ("继续", "继续吧", "继续做", "继续做吧", "下一步",
                 "继续刚才的", "上次做到哪一步"):
        assert not task_stack.is_stack_resume_request(text), text


def test_stack_status_and_drop_phrases():
    assert task_stack.is_stack_status_query("刚才做到第几步")
    assert task_stack.is_stack_status_query("挂起了什么")
    assert task_stack.is_stack_status_query("任务栈")
    assert task_stack.is_stack_status_query("做到哪了")
    assert not task_stack.is_stack_status_query("今天吃什么")
    assert task_stack.is_stack_drop_request("清空挂起的任务")
    assert task_stack.is_stack_drop_request("取消挂起任务")


def test_push_pop_and_describe_order_and_depth(tmp_path):
    t = [1000.0]
    stack = task_stack.TaskStack(path=tmp_path / "stack.json",
                                 max_depth=2, now_fn=lambda: t[0])
    a = stack.push(kind="cook", title="西红柿炒鸡蛋",
                   meta={"idx": 2, "total": 6})
    assert len(stack) == 1 and stack.peek()["title"] == "西红柿炒鸡蛋"
    assert "第2/6步" in task_stack.describe_task(a, now=1120.0)
    assert "2分钟" in task_stack.describe_task(a, now=1120.0)
    t[0] = 1100.0
    b = stack.push(kind="task", title="查菜谱", meta={})
    t[0] = 1200.0
    stack.push(kind="task", title="问AI", meta={})
    # 超过 max_depth 丢最旧，保留最近两项
    assert len(stack) == 2
    assert [x["title"] for x in stack.list()] == ["问AI", "查菜谱"]
    assert b["id"] != a["id"]
    line = stack.status_line(now=1260.0)
    assert "问AI" in line and "回来继续" in line
    reply = stack.status_reply(active_text="切菜", now=1260.0)
    assert "现在在做：切菜" in reply and "2项" in reply


def test_persistence_and_corrupt_file_tolerance(tmp_path):
    path = tmp_path / "task_stack.json"
    stack = task_stack.TaskStack(path=path)
    stack.push(kind="cook", title="番茄蛋汤",
               resume_state={"version": 1, "cook": {"snapshot": {"idx": 2}}},
               meta={"idx": 2, "total": 4})
    loaded = task_stack.TaskStack.load(path)
    assert len(loaded) == 1
    got = loaded.pop()
    assert got["title"] == "番茄蛋汤"
    assert got["resume_state"]["cook"]["snapshot"]["idx"] == 2
    assert not path.exists() or json.loads(path.read_text())["items"] == []

    bad = tmp_path / "bad.json"
    bad.write_text("{not json", encoding="utf-8")
    assert task_stack.TaskStack.load(bad).is_empty()
    bad.write_text(json.dumps({"version": 99, "items": [{"title": "x"}]}),
                   encoding="utf-8")
    assert task_stack.TaskStack.load(bad).is_empty()


def test_clear_and_drop_specific_task(tmp_path):
    stack = task_stack.TaskStack(path=tmp_path / "s.json")
    a = stack.push(kind="cook", title="A", meta={})
    b = stack.push(kind="cook", title="B", meta={})
    assert stack.drop(a["id"]) is True
    assert [x["id"] for x in stack.list()] == [b["id"]]
    assert stack.drop("nope") is False
    assert stack.clear() == 1
    assert stack.is_empty()


# ---------- 板端 UI 集成：真 run_ui_loop + fake maix ----------

import queue as _queue
import sys
import time as _time
from pathlib import Path

from kitchen import board_ui, cooking
from kitchen.ingredient_pool import IngredientPool
from kitchen.state import KitchenState


class _Color:
    @staticmethod
    def from_rgb(*rgb):
        return rgb


class _Canvas:
    def __init__(self, w, h, bg=None):
        self.w, self.h = w, h
        self.texts, self.rects, self.images = [], [], []

    def draw_rect(self, x, y, w, h, color, thickness=-1):
        if x == 0 and y == 0 and w == self.w and h == self.h:
            self.texts.clear()
            self.rects.clear()
            self.images.clear()
        self.rects.append((x, y, w, h, color))

    def draw_string(self, x, y, text, color, scale=1):
        self.texts.append((x, y, str(text), color, scale))

    def draw_image(self, x, y, img):
        self.images.append((x, y, img))

    def save(self, path):
        Path(path).write_bytes(b"fake")


class _ImageMod:
    Color = _Color
    Image = _Canvas

    @staticmethod
    def load_font(name, path, size=22):
        return None

    @staticmethod
    def set_default_font(name):
        return None

    @staticmethod
    def load(path):
        return object() if Path(path).exists() else None


class _Disp:
    def __init__(self):
        self.last = None

    def width(self):
        return 640

    def height(self):
        return 480

    def show(self, c):
        self.last = c


class _Touch:
    def read(self):
        return (0, 0, False)


def _make_ui():
    disp, touch = _Disp(), _Touch()

    class Display:
        @staticmethod
        def Display():
            return disp

    class Touchscreen:
        @staticmethod
        def TouchScreen():
            return touch

    ui = board_ui.KitchenUI(_maix=(Display, _ImageMod, Touchscreen, None))
    ui._ensure()
    ui._touch = touch
    return ui


DISH = {"name": "计时回锅肉", "used": ["猪肉"], "missing": [],
        "mins": 10, "steps": ["备料", "下锅", "翻炒", "装盘"],
        "needs": ["猪肉"], "tags": [], "timers": [{"at": 2, "sec": 300}]}


def _ui_recipe(tmp_path):
    ui = _make_ui()
    ui.page = "recipe"
    ui.set_recipe(["猪肉"], [dict(DISH)])
    return ui


def _run_ui(ui, tmp_path, commands):
    q = _queue.Queue()
    for cmd in commands:
        q.put(cmd)
    return board_ui.run_ui_loop(
        ui, lambda t: "", lambda p: {"normal": True}, targets=[{"id": "stove"}],
        log_path=str(tmp_path / "events.jsonl"),
        state=KitchenState(mode="home"), mode="home", interval=999, rounds=0,
        sinks={"log_only": lambda m: None},
        voice_queue=q, need_exit=lambda: q.empty(), live_interval=0,
    )


def _read_events(tmp_path):
    p = tmp_path / "ui_events.jsonl"
    if not p.exists():
        return []
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x]


def test_ui_suspend_status_resume_flow_preserves_step_and_audit(tmp_path):
    ui = _ui_recipe(tmp_path)
    _run_ui(ui, tmp_path, ["第一个", "下一步"])
    assert ui.cook is not None and ui.cook.idx == 2
    assert len(ui.task_stack) == 0

    # 先等等 -> 挂起当前任务，退出做菜态，进度落栈并落盘
    _run_ui(ui, tmp_path, ["先等等"])
    assert ui.cook is None
    assert len(ui.task_stack) == 1
    top = ui.task_stack.peek()
    assert top["kind"] == "cook" and top["title"] == "计时回锅肉"
    assert top["meta"]["idx"] == 2 and top["meta"]["total"] == 4
    saved = json.loads((tmp_path / "task_stack.json").read_text(encoding="utf-8"))
    assert saved["items"][0]["meta"]["idx"] == 2
    # 挂起后 resume.json 不再保留活跃 cook（避免与跨重启续做冲突）
    from kitchen import continuity
    assert continuity.load_resume(tmp_path / "resume.json")["cook"] is None

    # 状态查询：报当前挂起与第2/4步，不弹栈
    _run_ui(ui, tmp_path, ["刚才做到第几步"])
    assert len(ui.task_stack) == 1
    assert "第2/4步" in ui.recipe_status and "回来继续" in ui.recipe_status

    # 回来继续：恢复第2步并重新计时；裸「下一步」仍走原语义到第3步
    _run_ui(ui, tmp_path, ["回来继续"])
    assert ui.cook is not None and ui.cook.idx == 2
    assert ui.task_stack.is_empty()
    assert ui.cook_total == 4
    assert ui.cook_step == "下锅"
    _run_ui(ui, tmp_path, ["下一步"])
    assert ui.cook is not None and ui.cook.idx == 3
    assert ui.cook_step == "翻炒"

    ev = _read_events(tmp_path)
    assert any(e.get("event") == "task_suspended" and e.get("ok") is True
               and e.get("idx") == 2 for e in ev)
    assert any(e.get("event") == "task_restored" and e.get("idx") == 2
               for e in ev)
    assert any(a.get("action") == "task_suspend" for a in ui.audit_entries)
    assert any(a.get("action") == "task_resume" for a in ui.audit_entries)
    # 动作验证链：挂起与恢复审计都带 verify 状态证据
    sus = next(a for a in ui.audit_entries if a.get("action") == "task_suspend")
    res = next(a for a in ui.audit_entries if a.get("action") == "task_resume")
    assert sus["meta"]["verify"]["verified"] == "state_ok"
    assert sus["meta"]["verify"]["ok"] is True
    assert sus["meta"]["verify"]["before"]["cook_active"] is True
    assert sus["meta"]["verify"]["after"]["cook_active"] is False
    assert res["meta"]["verify"]["verified"] == "state_ok"
    assert res["meta"]["verify"]["after"]["idx"] == 2


def test_ui_suspend_nested_switch_restores_previous_task(tmp_path):
    """做菜 A 挂起 -> 做菜 B -> 「回来继续」切换回 A，B 进栈。"""
    ui = _ui_recipe(tmp_path)
    _run_ui(ui, tmp_path, ["第一个", "下一步", "停一下"])
    assert len(ui.task_stack) == 1 and ui.cook is None
    # 切到同一个菜谱重新开始一个新任务（模拟另一件事）
    _run_ui(ui, tmp_path, ["今天吃什么"])
    assert ui.recipe_confirmed
    _run_ui(ui, tmp_path, ["第一个"])
    assert ui.cook is not None and ui.cook.idx == 1
    # 回来继续：目标为之前挂起的 A（第2步）；当前新任务 B 压栈
    _run_ui(ui, tmp_path, ["回来继续"])
    assert ui.cook is not None and ui.cook.idx == 2
    assert len(ui.task_stack) == 1
    assert ui.task_stack.peek()["meta"]["idx"] == 1


def test_ui_no_active_task_stop_keeps_existing_stop_behavior(tmp_path):
    """无做菜/无栈时「停一下」仍走既有停播口径，不被挂起栈吞掉。"""
    ui = _ui_recipe(tmp_path)
    _run_ui(ui, tmp_path, ["停一下"])
    ev = _read_events(tmp_path)
    assert any(e.get("event") == "voice_stop" for e in ev)
    assert ui.task_stack.is_empty() and ui.cook is None
