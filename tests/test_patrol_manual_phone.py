#!/usr/bin/env python3
"""手动巡检（手机补盲）：按钮/语音映射、PhotoInbox 完成信号、合并分析、UI 全链路。"""
from __future__ import annotations

import io
import json
import sys
import time
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from kitchen import board_ui, voice_flow  # noqa: E402
from kitchen.photo_inbox import PhotoInbox  # noqa: E402
from kitchen.patrol import manual_photo_patrol  # noqa: E402
from kitchen.state import KitchenState  # noqa: E402
from tests.test_board_ui import _make_ui  # noqa: E402


def _jpeg(color=(180, 90, 60), size=(80, 60)) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, format="JPEG")
    return buf.getvalue()


def _press(rect):
    x, y, w, h = rect
    cx, cy = x + w // 2, y + h // 2
    return [(cx, cy, True), (cx, cy, False)]


def test_manual_patrol_button_and_voice_commands(tmp_path):
    ui, _ = _make_ui(tmp_path)
    ui.page = "patrol"
    ui.render()
    texts = [t[2] for t in ui._disp.last.texts]
    assert "自动巡检" in texts and "手动巡检" in texts
    assert "立即巡检" not in texts
    rects = ui.button_rects()
    assert "patrol" in rects and "patrol_manual" in rects
    # 正常态三个按钮互不重叠且在屏内（「确认在场」只在异常未确认时临时出现）
    assert "ack" not in rects
    boxes = [rects[k] for k in ("patrol", "patrol_manual", "toggle_mode")]
    for x, y, w, h in boxes:
        assert x >= 0 and y >= 0 and x + w <= 640 and y + h <= 480
    assert boxes[0][0] + boxes[0][2] <= boxes[1][0]
    assert boxes[1][0] + boxes[1][2] <= boxes[2][0]
    ui.set_report({"ts": 1.0, "risk": "warn", "summary": "灶台温度偏高", "detail": []})
    ui.render()
    rects_u = ui.button_rects()
    assert "ack" in rects_u and "确认在场" in [t[2] for t in ui._disp.last.texts]
    boxes_u = [rects_u[k] for k in ("patrol", "patrol_manual", "toggle_mode", "ack")]
    for (x, y, w, h) in boxes_u:
        assert x >= 0 and y >= 0 and x + w <= 640 and y + h <= 480
    assert boxes_u[2][0] + boxes_u[2][2] <= boxes_u[3][0]
    assert voice_flow.classify_ui_command("确认在场") == ("ack", "")
    ui.acknowledged = False
    assert ui.hit((rects["patrol_manual"][0] + 2,
                   rects["patrol_manual"][1] + 2)) == "patrol_manual"

    assert voice_flow.classify_ui_command("自动巡检") == ("patrol", "")
    assert voice_flow.classify_ui_command("手动巡检") == ("patrol_manual", "")
    assert voice_flow.classify_ui_command("手机巡检") == ("patrol_manual", "")
    assert voice_flow.classify_ui_command("立即巡检") == ("patrol", "")


def test_photo_inbox_patrol_request_done_and_result(tmp_path):
    box = PhotoInbox(tmp_path / "inbox")
    rec = box.request("拍灶台和水槽", target="patrol_manual")
    assert rec["target"] == "patrol_manual"
    st = box.status()
    assert st["last_request"]["target"] == "patrol_manual"
    assert st["patrol_done_ts"] == 0.0
    out = box.receive(_jpeg(), "stove.jpg")
    assert out["ok"] and not out["duplicate"]
    time.sleep(0.002)
    done = box.mark_patrol_done()
    assert done["ok"]
    st = box.status()
    assert st["patrol_done_ts"] >= rec["ts"]
    assert st["waiting"] == 1
    res = box.record_patrol_result("safe", "今天家里一切正常。", photos=1)
    assert res["ok"]
    st = box.status()
    assert st["patrol_result"]["risk"] == "safe"
    assert "一切正常" in st["patrol_result"]["summary"]


def test_manual_photo_patrol_merges_scenes_and_risk(tmp_path):
    photos = [str(tmp_path / "a.jpg"), str(tmp_path / "b.jpg")]
    scenes = ["灶台", "水槽"]
    alerts = []

    def analyze(path):
        scene = scenes[0] if path.endswith("a.jpg") else scenes[1]
        return {"scene": scene, "normal": True, "confidence": "高",
                "hazards": [], "summary": "画面未见明确的厨房安全隐患。"}

    rep = manual_photo_patrol(photos, analyze, {"screen_alert": lambda m: alerts.append(m)})
    assert rep["risk"] == "safe"
    assert rep["points"] == 2
    assert [d["target_label"] for d in rep["detail"]] == ["灶台", "水槽"]
    assert rep["no_new_events"] is False
    assert rep["photo"] == photos[-1]
    assert rep["manual_photos"] == photos
    assert "一切正常" in rep["summary"]

    def bad_analyze(path):
        return {"scene": "灶台", "normal": False, "confidence": "高",
                "hazards": [{"item": "燃气灶明火未关", "confidence": "高",
                             "score": 0.95, "evidence": "炉头有明火"}],
                "summary": "灶台明火未关。"}

    alerts2 = []
    rep2 = manual_photo_patrol([photos[0]], bad_analyze,
                               {"screen_alert": lambda m: alerts2.append(m)})
    assert rep2["risk"] == "danger"
    assert rep2["abnormal"] == ["灶台"]
    assert alerts2, "异常手动巡检必须触达告警 sink"


def test_ui_manual_patrol_full_flow(tmp_path):
    box = PhotoInbox(tmp_path / "inbox")
    ui, _ = _make_ui(tmp_path)
    ui.page = "patrol"
    ui.render()
    rect = ui.button_rects()["patrol_manual"]
    ui._touch.events = _press(rect)
    seen = {"phase": 0, "start": time.time()}
    calls = {"n": 0}

    def analyze(path):
        calls["n"] += 1
        return {"scene": "灶台" if calls["n"] == 1 else "水槽",
                "normal": True, "confidence": "高", "hazards": [],
                "summary": "画面未见明确的厨房安全隐患。"}

    def need_exit():
        if time.time() - seen["start"] > 8.0:
            return True
        if seen["phase"] == 0:
            st = box.status()
            req = st.get("last_request") or {}
            if req.get("target") == "patrol_manual":
                i1 = box.receive(_jpeg((200, 80, 30)), "stove.jpg")
                i2 = box.receive(_jpeg((30, 120, 200)), "sink.jpg")
                assert i1["ok"] and i2["ok"]
                time.sleep(0.003)
                box.mark_patrol_done()
                seen["phase"] = 1
        elif seen["phase"] == 1 and ui.risk == "safe" and ui.detail:
            return True
        return False

    board_ui.run_ui_loop(
        ui, lambda t: str(tmp_path / "missing.jpg"), analyze,
        targets=[{"id": "stove", "label": "灶台"}],
        log_path=str(tmp_path / "events.jsonl"),
        state=KitchenState(mode="home"), mode="home", interval=999, rounds=0,
        sinks={"log_only": lambda m: None}, need_exit=need_exit,
        photo_inbox=box,
    )
    assert seen["phase"] == 1, "点击手动巡检后没有发出手机补拍请求"
    assert ui.risk == "safe"
    assert sorted(d.get("target_label") for d in ui.detail) == ["水槽", "灶台"]
    assert calls["n"] == 2
    log = (tmp_path / "ui_events.jsonl").read_text(encoding="utf-8")
    events = [json.loads(line) for line in log.splitlines() if line.strip()]
    names = [e.get("event") for e in events]
    assert "patrol_manual_phone_request" in names
    assert "patrol_manual_phone_analyze" in names
    st = box.status()
    assert st["patrol_result"] and st["patrol_result"]["risk"] == "safe"
    assert st["patrol_result"]["photos"] == 2
