#!/usr/bin/env python3
"""动作验证链内核：动作 → 实际执行验证 → 哈希链审计留痕。

解决「动作发出去了」和「动作真的生效了」之间的空档：
- 每个动作执行前抓 before 快照、执行后抓 after 快照；
- 验证方式只有两种硬口径：
  * `state_ok`：执行后状态快照满足明确谓词（例如 alert 已清、ack 时间窗已开、
    当前做菜任务已挂起/恢复）；
  * `ack`：外部通道返回了明确接收确认（例如语音/推送 sink 的回执）；
- 没有可验证证据时诚实标 `unverified`（不能冒充成功）；执行异常标 `failed`；
- 统一写入哈希链审计（meta.verify 里带 before/after/method/evidence/latency_ms
  与 action_id），后续 `audit_log.verify_audit_chain` 可复核未被篡改。
- 纯逻辑、可注入时钟与 audit_fn，不依赖硬件。
"""
from __future__ import annotations

import time
import uuid
from typing import Any, Callable

VERIFY_METHODS = ("ack", "state_ok", "failed", "unverified")


def _safe_copy(obj):
    """尽量安全复制快照，避免动作后续原地修改污染 before/after 证据。"""
    if obj is None or isinstance(obj, (str, int, float, bool)):
        return obj
    if isinstance(obj, dict):
        return {str(k): _safe_copy(v) for k, v in list(obj.items())[:40]}
    if isinstance(obj, (list, tuple)):
        return [_safe_copy(x) for x in list(obj)[:60]]
    try:
        return str(obj)[:200]
    except Exception:
        return None


def _call_snapshot(fn) -> Any:
    if not callable(fn):
        return None
    try:
        return _safe_copy(fn())
    except Exception as e:  # noqa: BLE001 — 快照失败不阻断动作执行
        return {"_snapshot_error": f"{type(e).__name__}: {e}"[:160]}


def _normalize_ack(value) -> tuple[bool, Any]:
    """把 ack_fn 返回值归一为 (是否确认, 证据)。"""
    if value is None:
        return False, None
    if isinstance(value, bool):
        return value, value
    if isinstance(value, dict):
        ev = _safe_copy(value)
        for key in ("ok", "ack", "accepted", "delivered", "queued", "enqueued"):
            if key in value:
                return bool(value.get(key)), ev
        return bool(value), ev
    return bool(value), _safe_copy(value)


def verify_state(before: Any, after: Any, *, predicate: Callable[[Any, Any], bool],
                 evidence: dict | None = None) -> dict:
    """构造一条 state_ok 验证块（供未走 Runner 的既有代码嵌入审计 meta）。"""
    try:
        ok = bool(predicate(before, after))
    except Exception as e:  # noqa: BLE001
        return {
            "verified": "unverified", "ok": False, "method": "state_ok",
            "before": _safe_copy(before), "after": _safe_copy(after),
            "evidence": {"predicate_error": f"{type(e).__name__}: {e}"[:160],
                         **(evidence or {})},
        }
    return {
        "verified": "state_ok" if ok else "unverified", "ok": ok,
        "method": "state_ok", "before": _safe_copy(before),
        "after": _safe_copy(after), "evidence": _safe_copy(evidence or {}),
    }


def summarize_verify(verify: dict | None) -> str:
    if not isinstance(verify, dict):
        return ""
    v = str(verify.get("verified") or "")
    return v if v in VERIFY_METHODS else "unverified"


class VerifiedActionRunner:
    """执行动作并做 before/after 验证，然后写哈希链审计。

    Parameters
    ----------
    audit_fn : callable(kind, action, *, title, summary, meta, photo,
                        capture_photo) -> dict|None
        通常传 `board_ui._record_audit` 包装；返回审计记录（含 hash）。
    now_fn : callable() -> float
    """

    def __init__(self, *, audit_fn: Callable[..., Any] | None = None,
                 now_fn: Callable[[], float] | None = None,
                 history_limit: int = 80):
        self.audit_fn = audit_fn
        self.now = now_fn or time.time
        self.history_limit = max(8, int(history_limit))
        self.history: list[dict] = []
        self.stats = {"total": 0, "ack": 0, "state_ok": 0,
                      "failed": 0, "unverified": 0}

    def run(self, action: str, fn: Callable[[dict], Any], *,
            payload: dict | None = None,
            before_fn: Callable[[], Any] | None = None,
            after_fn: Callable[[], Any] | None = None,
            predicate: Callable[[Any, Any, Any], bool] | None = None,
            ack_fn: Callable[[Any, Any, Any], Any] | None = None,
            audit_kind: str | None = None,
            audit_action: str | None = None,
            title: str = "",
            summary: str = "",
            meta: dict | None = None,
            meta_fn: Callable[[Any, Any, Any], dict] | None = None,
            photo=None,
            capture_photo: bool = False) -> dict:
        """执行 `fn(payload)`，按 ack > state_ok > failed/unverified 判定并审计。

        返回 dict：`action` / `executed` / `result` / `error` / `verify` /
        `verify_ok` / `audit` / `audit_hash`。
        """
        name = str(action or "").strip() or "action"
        action_id = f"act-{self.now():.3f}-{uuid.uuid4().hex[:6]}"
        t0 = time.monotonic()
        before = _call_snapshot(before_fn)
        executed = False
        result = None
        error = ""
        try:
            result = fn(dict(payload or {}))
            executed = True
        except Exception as e:  # noqa: BLE001 — 动作异常转结构化失败
            error = f"{type(e).__name__}: {e}"[:240]
        after = _call_snapshot(after_fn)

        ack_ok = False
        ack_ev = None
        if executed and callable(ack_fn):
            try:
                ack_ok, ack_ev = _normalize_ack(ack_fn(result, before, after))
            except Exception as e:  # noqa: BLE001
                ack_ok, ack_ev = False, {"ack_error": f"{type(e).__name__}: {e}"[:160]}

        state_ok = False
        predicate_ev = None
        if executed and callable(predicate):
            try:
                state_ok = bool(predicate(before, after, result))
            except Exception as e:  # noqa: BLE001
                state_ok = False
                predicate_ev = {"predicate_error": f"{type(e).__name__}: {e}"[:160]}

        if not executed:
            verified, method = "failed", "failed"
        elif ack_ok:
            verified, method = "ack", "ack"
        elif state_ok:
            verified, method = "state_ok", "state_ok"
        else:
            verified, method = "unverified", "state_ok"

        latency_ms = round((time.monotonic() - t0) * 1000.0, 1)
        verify = {
            "verified": verified,
            "ok": verified in ("ack", "state_ok"),
            "method": method,
            "action_id": action_id,
            "latency_ms": latency_ms,
            "before": before,
            "after": after,
            "ack": ack_ev,
            "state_ok": state_ok,
            "evidence": _safe_copy(predicate_ev or {}),
            "error": error,
        }

        audit_meta = dict(meta or {})
        if callable(meta_fn):
            try:
                dyn = meta_fn(result, before, after)
                if isinstance(dyn, dict):
                    audit_meta.update(_safe_copy(dyn))
            except Exception as e:  # noqa: BLE001
                audit_meta["meta_fn_error"] = f"{type(e).__name__}: {e}"[:160]
        audit_meta["verify"] = verify
        audit_meta["action_id"] = action_id

        audit_rec = None
        if callable(self.audit_fn):
            try:
                audit_rec = self.audit_fn(
                    audit_kind or "patrol", audit_action or name,
                    title=title or name, summary=summary, meta=audit_meta,
                    photo=photo, capture_photo=bool(capture_photo))
            except Exception as e:  # noqa: BLE001 — 审计失败不掩盖动作结果
                audit_meta = dict(audit_meta)
                audit_meta["audit_error"] = f"{type(e).__name__}: {e}"[:160]

        record = {
            "action": name,
            "action_id": action_id,
            "executed": executed,
            "ok": executed and (verified in ("ack", "state_ok")),
            "result": result,
            "error": error,
            "verify": verify,
            "verify_ok": verified in ("ack", "state_ok"),
            "audit": audit_rec,
            "audit_hash": (audit_rec.get("hash")
                           if isinstance(audit_rec, dict) else None),
            "ts": float(self.now()),
        }
        self.stats["total"] += 1
        self.stats[verified] = int(self.stats.get(verified, 0)) + 1
        brief = {
            "ts": record["ts"], "action": name, "action_id": action_id,
            "verified": verified, "latency_ms": latency_ms,
            "audit_hash": record["audit_hash"], "error": error,
        }
        self.history.append(brief)
        if len(self.history) > self.history_limit:
            self.history = self.history[-self.history_limit:]
        return record

    def describe(self) -> dict:
        return {
            "stats": dict(self.stats),
            "recent": list(self.history[-10:]),
            "methods": list(VERIFY_METHODS),
        }