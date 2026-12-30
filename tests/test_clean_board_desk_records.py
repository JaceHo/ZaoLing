from __future__ import annotations

from datetime import datetime

from scripts.clean_board_desk_records import (
    TZ, classify_event, in_desk_fallback_window, plan_cleanup, rechain, write_cleaned_copy)


def _ts(day: str, hms: str) -> float:
    y, m, d = map(int, day.split("-"))
    hh, mm, ss = map(int, hms.split(":"))
    return datetime(y, m, d, hh, mm, ss, tzinfo=TZ).timestamp()


def _audit(ts, action="round", photo="audit_photos/a.jpg", kind="patrol", **kw):
    r = {"ts": ts, "kind": kind, "action": action, "title": "巡检 · 安全",
         "summary": "今天家里一切正常。", "photo": photo, "photo_sha256": "x", "meta": {}}
    r.update(kw)
    return r


def _ev(ts, scene="", hazard="", summary=""):
    return {"ts": ts, "source": "patrol", "position": "kitchen", "scene": scene,
            "hazard": hazard, "confidence": "中", "score": 0, "verdict": {"summary": summary},
            "actions": [], "evidence": "", "note": ""}


def test_classify_event_kitchen_beats_desk_weak_words():
    assert classify_event(_ev(1, "厨房灶台区域", hazard="电线/线缆杂乱")) == "kitchen"
    assert classify_event(_ev(1, "厨房桌面")) == "kitchen"
    assert classify_event(_ev(1, "非厨房区域（疑似办公桌或工作台）")) == "desk"
    assert classify_event(_ev(1, "室内桌面或工作台区域，有塑料袋、线缆和电子设备")) == "desk"
    assert classify_event(_ev(1, "办公桌/工作区")) == "desk"
    assert classify_event(_ev(1, "", "", "")) == "ambiguous"


def test_fallback_windows_are_scoped():
    assert in_desk_fallback_window(_ts("2026-12-26", "10:00:00"))
    assert in_desk_fallback_window(_ts("2026-12-27", "12:00:00"))
    assert not in_desk_fallback_window(_ts("2026-12-27", "16:12:33"))  # 厨房
    assert in_desk_fallback_window(_ts("2026-12-29", "23:30:00"))
    assert not in_desk_fallback_window(_ts("2026-12-28", "12:00:00"))  # 全天厨房
    assert not in_desk_fallback_window(_ts("2026-12-29", "23:07:00"))  # 炉灶厨房


def test_plan_cleanup_keeps_kitchen_and_cooking_drops_desk_records_and_photos():
    t_kit = _ts("2026-12-29", "23:28:23")
    t_desk = _ts("2026-12-29", "23:37:11")
    t_amb_desk = _ts("2026-12-29", "23:45:47")
    t_cook = _ts("2026-12-29", "23:40:00")
    audit = [
        _audit(t_kit, photo="audit_photos/k.jpg"),
        _audit(t_desk, photo="audit_photos/d.jpg"),
        _audit(t_amb_desk, action="verify", photo="audit_photos/v.jpg"),
        _audit(t_cook, kind="cook", action="step", photo="audit_photos/cook.jpg"),
        _audit(t_desk + 2, kind="patrol", action="mode_switch", photo="audit_photos/ui.jpg"),
        _audit(t_desk + 3, photo=""),  # 无照片记录保留
    ]
    events = [
        _ev(t_kit, "厨房灶台区域", "", "正常"),
        _ev(t_desk, "室内桌面或工作台区域，有塑料袋、线缆和电子设备", "", "非厨房"),
        _ev(t_desk + 0.2, "室内桌面环境，可见笔记本电脑", "", "桌面"),
        _ev(t_amb_desk, "", "", ""),
        _ev(t_cook, "厨房灶台区域", "", "正常"),
    ]
    plan = plan_cleanup(audit, events)
    st = plan["stats"]
    assert st["audit_before"] == 6 and st["audit_after"] == 4 and st["audit_dropped"] == 2
    assert st["audit_dropped_by_action"] == {"round": 1, "verify": 1}
    assert st["events_before"] == 5 and st["events_after"] == 2
    kept_photos = {r["photo"] for r in plan["audit_keep"] if r.get("photo")}
    assert "audit_photos/k.jpg" in kept_photos and "audit_photos/cook.jpg" in kept_photos
    assert "audit_photos/ui.jpg" in kept_photos
    assert plan["drop_photos"] == {"d.jpg", "v.jpg"}


def test_rechain_and_written_copy_verify(tmp_path):
    audit = [
        {"ts": 1.0, "kind": "patrol", "action": "round", "summary": "k", "photo": "audit_photos/k.jpg"},
        {"ts": 2.0, "kind": "cook", "action": "step", "summary": "c", "photo": "audit_photos/c.jpg"},
    ]
    events = [
        {"ts": 1.0, "scene": "厨房灶台区域", "verdict": {"summary": "ok"}},
        {"ts": 1.1, "scene": "", "verdict": {"summary": ""}},
    ]
    chained_a = rechain(audit)
    chained_e = rechain(events)
    assert chained_a[0]["prev_hash"] == "" and chained_a[1]["prev_hash"] == chained_a[0]["hash"]
    assert chained_e[1]["prev_hash"] == chained_e[0]["hash"]
    plan = {"audit_keep": audit, "events_keep": events,
            "keep_photos": {"k.jpg", "c.jpg"}, "drop_photos": set(), "stats": {}}
    res = write_cleaned_copy(tmp_path, plan)
    assert res["audit_chain"]["ok"] is True
    assert res["events_chain"]["ok"] is True
    assert res["audit_chain"]["count"] == 2
    assert res["events_chain"]["count"] == 2
