#!/usr/bin/env python3
"""动作验证链内核单测：state_ok / ack / failed / unverified + 哈希链审计。"""
from __future__ import annotations

from kitchen import action_verify, audit_log


def _runner(tmp_path):
    audit = audit_log.AuditLog(tmp_path / "audit.jsonl")
    calls = []

    def audit_fn(kind, action, **kw):
        calls.append((kind, action, kw))
        return audit.record(kind, action, title=kw.get("title", ""),
                            summary=kw.get("summary", ""),
                            photo=kw.get("photo"),
                            meta=kw.get("meta") or {})

    return action_verify.VerifiedActionRunner(audit_fn=audit_fn), audit, calls


def test_state_ok_action_verifies_after_state_and_writes_hash_chain(tmp_path):
    state = {"acknowledged": False, "acked_until": 0.0}
    runner, audit, calls = _runner(tmp_path)

    def act(p):
        state["acknowledged"] = True
        state["acked_until"] = 300.0
        return {"executed": True}

    rec = runner.run(
        "acknowledge_alert", act,
        before_fn=lambda: dict(state), after_fn=lambda: dict(state),
        predicate=lambda b, a, r: a["acknowledged"] and a["acked_until"] > b["acked_until"],
        audit_kind="patrol", audit_action="ack", title="确认在场",
        summary="90秒内降级")
    assert rec["executed"] is True and rec["ok"] is True
    assert rec["verify"]["verified"] == "state_ok" and rec["verify_ok"] is True
    assert rec["verify"]["before"]["acknowledged"] is False
    assert rec["verify"]["after"]["acknowledged"] is True
    assert len(calls) == 1 and calls[0][0] == "patrol" and calls[0][1] == "ack"
    assert rec["audit_hash"] and rec["audit"]["meta"]["verify"]["verified"] == "state_ok"
    assert rec["audit"]["meta"]["action_id"] == rec["action_id"]
    chain = audit.verify()
    assert chain["ok"] is True and chain["count"] == 1
    assert runner.describe()["stats"]["state_ok"] == 1


def test_ack_takes_precedence_over_state_ok_and_accepts_dict_receipt(tmp_path):
    runner, audit, _ = _runner(tmp_path)
    rec = runner.run(
        "announce", lambda p: {"sent": True},
        before_fn=lambda: {"q": 0}, after_fn=lambda: {"q": 1},
        predicate=lambda b, a, r: True,
        ack_fn=lambda res, b, a: {"queued": True, "queue": "voice"},
        audit_kind="cook", audit_action="announce")
    assert rec["verify"]["verified"] == "ack"
    assert rec["verify"]["ack"]["queue"] == "voice"
    assert rec["ok"] is True
    assert audit.verify()["ok"] is True


def test_action_exception_is_failed_and_still_audited(tmp_path):
    runner, audit, _ = _runner(tmp_path)
    rec = runner.run("push", lambda p: (_ for _ in ()).throw(RuntimeError("boom")),
                     before_fn=lambda: {"sent": 0},
                     after_fn=lambda: {"sent": 0},
                     predicate=lambda b, a, r: False)
    assert rec["executed"] is False and rec["ok"] is False
    assert rec["verify"]["verified"] == "failed"
    assert "boom" in rec["error"]
    assert rec["audit_hash"] and rec["audit"]["meta"]["verify"]["verified"] == "failed"
    assert audit.verify()["ok"] is True
    assert runner.stats["failed"] == 1


def test_no_ack_no_state_change_is_honest_unverified(tmp_path):
    runner, audit, _ = _runner(tmp_path)
    rec = runner.run("notice", lambda p: {"shown": False},
                     before_fn=lambda: {"visible": 0},
                     after_fn=lambda: {"visible": 0},
                     predicate=lambda b, a, r: a["visible"] > b["visible"])
    assert rec["executed"] is True and rec["ok"] is False
    assert rec["verify"]["verified"] == "unverified"
    assert rec["verify"]["ok"] is False
    # 即便 unverified，动作与验证证据仍进哈希审计，不能静默
    assert rec["audit"]["meta"]["verify"]["verified"] == "unverified"
    assert audit.verify()["ok"] is True


def test_verify_state_helper_and_tamper_detection(tmp_path):
    v = action_verify.verify_state({"n": 1}, {"n": 2},
                                   predicate=lambda b, a: a["n"] > b["n"])
    assert v["verified"] == "state_ok" and v["ok"] is True
    bad = action_verify.verify_state({"n": 2}, {"n": 1},
                                     predicate=lambda b, a: a["n"] > b["n"])
    assert bad["verified"] == "unverified" and bad["ok"] is False
    assert action_verify.summarize_verify(v) == "state_ok"

    runner, audit, _ = _runner(tmp_path)
    for i in range(3):
        runner.run(f"a{i}", lambda p: {"i": p.get("i")}, payload={"i": i},
                   before_fn=lambda: 0, after_fn=lambda: 1,
                   predicate=lambda b, a, r: True)
    p = tmp_path / "audit.jsonl"
    lines = p.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 3 and audit.verify()["ok"] is True
    # 篡改中间一条审计正文 -> 链校验必须失败
    lines[1] = lines[1].replace('"title": "a1"', '"title": "tampered"')
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    assert audit.verify()["ok"] is False


def test_meta_fn_merges_dynamic_evidence(tmp_path):
    runner, audit, _ = _runner(tmp_path)
    rec = runner.run("ack", lambda p: {"fb": {"cue": "ack"}},
                     before_fn=lambda: {"mode": "home"},
                     after_fn=lambda: {"mode": "home"},
                     predicate=lambda b, a, r: True,
                     meta_fn=lambda r, b, a: {"feedback": r["fb"], "mode": a["mode"]},
                     meta={"static": 1},
                     title="确认", summary="ok")
    meta = rec["audit"]["meta"]
    assert meta["static"] == 1 and meta["feedback"]["cue"] == "ack"
    assert meta["mode"] == "home" and "verify" in meta
    assert audit.verify()["ok"] is True


def test_ui_ack_action_verified_and_hash_chained(tmp_path):
    """真实 UI 主循环点「我在这里」→ harness 动作验证链（ack + state_ok）→ 审计链可复核。"""
    from tests.test_board_ui import _make_ui
    from kitchen import board_ui
    from kitchen.state import KitchenState

    ui, _ = _make_ui(tmp_path)
    ui.page = "patrol"
    ui.set_report({
        "ts": 1.0, "risk": "danger", "summary": "灶台明火离人，请立即查看",
        "detail": [{"target_label": "灶台", "normal": False,
                    "summary": "检测到明火且无人"}],
    })
    ui.alert_sink("灶台明火离人，请立即查看")
    ui.render()
    x, y, w, h = ui.button_rects()["ack"]
    cx, cy = x + w // 2, y + h // 2
    ui._touch.events = [(cx, cy, True), (cx, cy, False)]
    acked = {"v": False}
    board_ui.run_ui_loop(
        ui, lambda t: str(tmp_path / "missing.jpg"),
        lambda p: {"normal": True},
        targets=[{"id": "stove", "label": "灶台"}],
        log_path=str(tmp_path / "events.jsonl"),
        state=KitchenState(mode="home"), mode="home", interval=999, rounds=0,
        sinks={"log_only": lambda m: None},
        on_state=lambda s: acked.update(v=s.acked_until > 0),
        need_exit=lambda: acked["v"] and not ui._touch.events,
    )
    assert ui.alert is None and ui.acknowledged is True
    entries = audit_log.read_audit(tmp_path / "audit.jsonl")
    acks = [e for e in entries if e.get("action") == "ack"]
    assert acks, entries
    v = acks[-1]["meta"]["verify"]
    assert v["verified"] == "ack" and v["ok"] is True
    assert v["state_ok"] is True and v["ack"]["sink"] == "feedback_ack"
    assert v["before"]["acknowledged"] is False and v["after"]["acknowledged"] is True
    assert acks[-1]["meta"]["action_id"].startswith("act-")
    assert audit_log.verify_audit_chain(tmp_path / "audit.jsonl")["ok"] is True
