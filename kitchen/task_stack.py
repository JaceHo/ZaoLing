#!/usr/bin/env python3
"""会话内任务挂起 / 恢复栈（SOTA 第七轮·全双工可见性）。

与 `continuity.py` 的分工：
- `continuity` 负责「跨重启续做」：进程退出/断电后回到上次做到第几步；
- 本模块负责「同一次会话里临时离开当前任务、处理别的事、再回来」：
  用户说「停一下 / 先等等 / 暂停一下」→ 当前任务快照压栈；
  去问 AI、换一道菜或处理别的指令；说「回来继续 / 回到刚才的任务」→ 弹栈恢复。
- 口令明确区分，不抢既有语义：
  * 裸「继续 / 继续做 / 下一步」= 做菜下一步（`continuity.is_continue_next_phrase`）；
  * 「继续刚才的 / 上次做到哪」= 跨重启续做（`continuity`）；
  * 「回来继续 / 继续刚才的任务 / 状态查询含挂起」= 本栈。

栈是纯内核（可注入时钟与 JSON 文件），栈元素保存 `continuity.build_state()`
生成的可恢复状态（cook 快照 + 食材池 + 偏好），这样弹栈时复用板端现有
`CookSession.restore` / `rearm_current` 路径，不新造第二套做菜状态机。
"""
from __future__ import annotations

import json
import math
import os
import re
import tempfile
import time
import uuid
from pathlib import Path

TASK_STACK_VERSION = 1
MAX_DEPTH = 4
MAX_BYTES = 256 * 1024
DEFAULT_FILENAME = "task_stack.json"


def _clean(text) -> str:
    return re.sub(r"[\s，。！？!?、,.~～…]+", "", str(text or ""))


def _prep(text) -> str:
    t = _clean(text)
    return re.sub(r"^(?:那|嗯|好|行|请问|麻烦|帮我|我们|咱们|我|先)+", "", t)


# ---------------------------------------------------------------- 口令识别

_SUSPEND_RE = re.compile(
    r"^(?:"
    r"停一下|停一停|停停|先停一下|先停停|暂停|暂停一下|先暂停|先暂停一下|"
    r"挂起|挂起任务|先挂起|任务挂起|先挂起任务|"
    r"先等等|等等|等一下|等会儿|等一会|等会|先等一下|先等会儿|"
    r"先放一下|放一下|待会儿再做|等会儿再做|等会再做|待会再做|"
    r"(?:我)?先接个电话|接个电话|(?:我)?先处理(?:点|个)?(?:事|急事)"
    r")(?:吧|啊|呀|呢|哦|一下)?$"
)

_STACK_RESUME_RE = re.compile(
    r"^(?:那|嗯|好|好嘞|行|帮我|我们|咱们|就)?"
    r"(?:"
    r"回来继续|回来接着做|回来吧继续|"
    r"(?:继续|接着)(?:刚才|刚刚|之前|原来)(?:的)?(?:任务|那件事|这个任务|做菜|菜)|"
    r"(?:恢复|回到|返回)(?:刚才|刚刚|之前|原来)(?:的)?(?:任务|那件事|这个任务|做菜|菜)?|"
    r"(?:恢复|继续|接着)(?:挂起的|暂停的|被挂起的)(?:任务|做菜)?|"
    r"(?:把)?(?:刚才|刚刚)(?:的)?(?:任务|那件事)(?:继续|接着)(?:做|来)?|"
    r"任务恢复|恢复任务"
    r")(?:吧|啊|呀|呢|哦|一下)?$"
)

_STACK_STATUS_RE = re.compile(
    r"^(?:那|嗯|好|帮我|我们|咱们|我)?"
    r"(?:"
    r"挂起(?:了)?(?:什么|哪些|多少|的任务|任务)?|任务栈(?:里有什么|状态|里有哪些)?|"
    r"有哪些挂起(?:的)?任务?|还有哪些(?:挂起)?任务|还剩什么任务|"
    r"刚才停在哪(?:里|儿)?|暂停在哪(?:里|儿)?|刚才暂停到哪(?:一步|了)?|"
    r"刚才做到第几步(?:了)?|刚才做到哪(?:一步|里|儿)?(?:了)?|"
    r"做到第几步(?:了)?|做到哪(?:一步|里|儿)?(?:了)?|现在做到哪(?:一步|了)?|"
    r"任务进度(?:怎么样|如何)?"
    r")(?:来着)?$"
)

_STACK_DROP_RE = re.compile(
    r"^(?:那|嗯|好|行)?"
    r"(?:清空|清除|丢掉|丢弃|取消)(?:挂起|暂停)(?:的)?(?:任务|任务栈)?$"
)


def is_suspend_request(text: str) -> bool:
    """「停一下 / 先等等 / 暂停一下 / 先挂起」——挂起当前任务。"""
    raw = _clean(text)
    if raw == "暂停":
        return False  # 裸「暂停」保留给做菜计时暂停（voice_stop）
    t = _prep(text)
    return bool(t and _SUSPEND_RE.match(t))


def is_stack_resume_request(text: str) -> bool:
    """「回来继续 / 回到刚才的任务 / 恢复挂起的任务」——弹栈恢复。"""
    t = _clean(text)
    if not t:
        return False
    return bool(_STACK_RESUME_RE.match(t))


def is_stack_status_query(text: str) -> bool:
    """「刚才做到第几步 / 挂起了什么 / 任务栈」——状态查询。"""
    t = _clean(text)
    if not t:
        return False
    return bool(_STACK_STATUS_RE.match(t))


def is_stack_drop_request(text: str) -> bool:
    """「清空挂起的任务」——只清栈，不影响当前任务与偏好。"""
    t = _clean(text)
    return bool(t and _STACK_DROP_RE.match(t))


# ---------------------------------------------------------------- 栈实现

def _json_copy(obj):
    if obj is None:
        return None
    try:
        return json.loads(json.dumps(obj, ensure_ascii=False))
    except Exception:
        return None


def _clean_task(raw) -> dict | None:
    if not isinstance(raw, dict):
        return None
    kind = str(raw.get("kind") or "task").strip().lower()[:24] or "task"
    title = str(raw.get("title") or "").strip()[:80] or "未命名任务"
    try:
        suspended_at = float(raw.get("suspended_at") or 0.0)
    except (TypeError, ValueError, OverflowError):
        suspended_at = 0.0
    if not math.isfinite(suspended_at) or suspended_at <= 0:
        suspended_at = time.time()
    meta = raw.get("meta") if isinstance(raw.get("meta"), dict) else {}
    safe_meta = _json_copy(meta) or {}
    resume_state = raw.get("resume_state")
    resume_state = _json_copy(resume_state) if isinstance(resume_state, dict) else None
    tid = str(raw.get("id") or "").strip()[:40] or uuid.uuid4().hex[:8]
    return {
        "id": tid,
        "kind": kind,
        "title": title,
        "resume_state": resume_state,
        "meta": safe_meta,
        "suspended_at": suspended_at,
        "source_text": str(raw.get("source_text") or "")[:120],
    }


def describe_task(task: dict | None, *, now: float | None = None) -> str:
    """一行可播报的任务描述：菜名 + 第i/n步 + 挂起多久。"""
    if not isinstance(task, dict):
        return ""
    title = str(task.get("title") or "任务")
    meta = task.get("meta") if isinstance(task.get("meta"), dict) else {}
    idx = meta.get("idx")
    total = meta.get("total")
    step = ""
    if idx and total:
        step = f" 第{idx}/{total}步"
    age_txt = ""
    if now is not None:
        try:
            age = max(0.0, float(now) - float(task.get("suspended_at") or 0.0))
        except (TypeError, ValueError, OverflowError):
            age = 0.0
        if age >= 60:
            mins = int(age // 60)
            age_txt = f"（已挂起约{mins}分钟）" if mins < 60 else "（已挂起超过1小时）"
    return f"「{title}」{step}{age_txt}"


class TaskStack:
    """LIFO 任务挂起栈；默认最多 4 层，防止无限堆积。"""

    def __init__(self, *, path: str | Path | None = None, max_depth: int = MAX_DEPTH,
                 now_fn=time.time):
        self.path = Path(path) if path else None
        self.max_depth = max(1, int(max_depth))
        self._now = now_fn or time.time
        self._items: list[dict] = []

    def __len__(self) -> int:
        return len(self._items)

    def is_empty(self) -> bool:
        return not self._items

    def peek(self) -> dict | None:
        return _json_copy(self._items[-1]) if self._items else None

    def list(self) -> list[dict]:
        """最新挂起的在前（给 UI / 播报用）。"""
        return [_json_copy(t) for t in reversed(self._items)]

    def push(self, *, kind: str, title: str, resume_state: dict | None = None,
             meta: dict | None = None, source_text: str = "") -> dict:
        task = _clean_task({
            "id": uuid.uuid4().hex[:8],
            "kind": kind,
            "title": title,
            "resume_state": resume_state,
            "meta": meta,
            "suspended_at": float(self._now()),
            "source_text": source_text,
        })
        assert task is not None
        self._items.append(task)
        # 超过上限丢最旧的（保留最近挂起的工作；不静默丢掉当前）
        while len(self._items) > self.max_depth:
            self._items.pop(0)
        self.save()
        return _json_copy(task)

    def pop(self, task_id: str | None = None) -> dict | None:
        if not self._items:
            return None
        if task_id:
            for i in range(len(self._items) - 1, -1, -1):
                if self._items[i].get("id") == task_id:
                    out = self._items.pop(i)
                    self.save()
                    return _json_copy(out)
            return None
        out = self._items.pop()
        self.save()
        return _json_copy(out)

    def drop(self, task_id: str) -> bool:
        for i in range(len(self._items) - 1, -1, -1):
            if self._items[i].get("id") == task_id:
                self._items.pop(i)
                self.save()
                return True
        return False

    def clear(self) -> int:
        n = len(self._items)
        self._items = []
        self.save()
        return n

    def snapshot(self) -> dict:
        return {"version": TASK_STACK_VERSION,
                "items": _json_copy(self._items) or []}

    def status_line(self, *, now: float | None = None) -> str:
        if not self._items:
            return ""
        top = self._items[-1]
        now_v = float(now if now is not None else self._now())
        extra = f"（共{len(self._items)}项）" if len(self._items) > 1 else ""
        return (f"⏸ 已挂起：{describe_task(top, now=now_v)}{extra}"
                " · 说「回来继续」")

    def status_reply(self, *, active_text: str = "", now: float | None = None) -> str:
        now_v = float(now if now is not None else self._now())
        parts: list[str] = []
        if active_text:
            parts.append(f"现在在做：{active_text}。")
        if not self._items:
            parts.append("现在没有挂起的任务。")
            return "".join(parts)
        parts.append(f"任务栈里还有{len(self._items)}项：")
        for i, task in enumerate(reversed(self._items), 1):
            parts.append(f"{i}. {describe_task(task, now=now_v)}。")
        parts.append("说「回来继续」恢复最近挂起的那项。")
        return "".join(parts)

    def save(self) -> bool:
        if self.path is None:
            return True
        payload = json.dumps(self.snapshot(), ensure_ascii=False)
        if len(payload.encode("utf-8")) > MAX_BYTES:
            return False
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            fd, tmp = tempfile.mkstemp(prefix=".task_stack.", suffix=".tmp",
                                       dir=str(self.path.parent))
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as f:
                    f.write(payload)
                    f.flush()
                    os.fsync(f.fileno())
                os.replace(tmp, self.path)
            finally:
                if os.path.exists(tmp):
                    try:
                        os.unlink(tmp)
                    except OSError:
                        pass
            return True
        except OSError:
            return False

    @classmethod
    def load(cls, path: str | Path, *, now_fn=time.time,
             max_depth: int = MAX_DEPTH) -> "TaskStack":
        stack = cls(path=path, now_fn=now_fn, max_depth=max_depth)
        p = Path(path)
        try:
            if not p.is_file():
                return stack
            if p.stat().st_size > MAX_BYTES:
                return stack
            raw = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            return stack
        if not isinstance(raw, dict) or raw.get("version") != TASK_STACK_VERSION:
            return stack
        items = raw.get("items")
        if not isinstance(items, list):
            return stack
        seen: set[str] = set()
        for entry in items[-stack.max_depth:]:
            t = _clean_task(entry)
            if t is None or t["id"] in seen:
                continue
            seen.add(t["id"])
            stack._items.append(t)
        return stack