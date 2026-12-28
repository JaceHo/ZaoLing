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


def test_manual_photo_patrol_dual_stoves_same_image_and_sink_other_image(tmp_path):
    """双灶同帧（燃气灶+电磁炉，两条隐患）+ 另一张水槽：都要进入同一份报告与摘要。"""
    from kitchen.vision import PROMPT

    photos = [str(tmp_path / "dual_stove.jpg"), str(tmp_path / "sink.jpg")]
    alerts = []

    def analyze(path):
        if path.endswith("dual_stove.jpg"):
            return {
                "scene": "灶台", "normal": False, "confidence": "高",
                "person_present": False,
                "appliances": [
                    {"name": "燃气灶", "state": "running", "confidence": "高",
                     "evidence": "左炉头有明火"},
                    {"name": "电磁炉", "state": "running", "confidence": "中",
                     "evidence": "右炉头面板灯亮、锅冒蒸汽"},
                ],
                "hazards": [
                    {"item": "燃气灶明火未关", "confidence": "高", "score": 0.95,
                     "evidence": "左炉头蓝色火焰可见"},
                    {"item": "电磁炉锅具干烧", "confidence": "高", "score": 0.9,
                     "evidence": "右炉头锅冒大量蒸汽且无人看管"},
                ],
                "summary": "灶台双灶均有隐患。",
            }
        return {
            "scene": "水槽", "normal": False, "confidence": "中",
            "hazards": [{"item": "水槽积水未关", "confidence": "中", "score": 0.6,
                         "evidence": "水槽内有积水且水龙头未关紧"}],
            "summary": "水槽积水未关。",
        }

    rep = manual_photo_patrol(photos, analyze, {"screen_alert": lambda m: alerts.append(m)})
    assert rep["points"] == 2
    assert [d["target_label"] for d in rep["detail"]] == ["灶台", "水槽"]
    assert rep["risk"] == "danger"
    assert rep["abnormal"] == ["灶台", "水槽"]
    assert rep["detail"][0]["normal"] is False
    assert {a["name"] for a in rep["detail"][0]["appliances"]} == {"燃气灶", "电磁炉"}
    # 同一张灶台图的两条隐患 + 水槽图的一条隐患，都必须写进摘要（旧实现只报每组第 1 条）
    assert "燃气灶明火未关" in rep["summary"]
    assert "电磁炉锅具干烧" in rep["summary"]
    assert "水槽积水未关" in rep["summary"]
    assert "3 处需要留意" in rep["summary"]
    assert alerts and len(alerts) >= 2
    # 提示词本身明确支持同帧多器具/多炉头与多条隐患
    for token in ("煤气灶", "每个可见炉头/器具都要单独列一条", "不要只报第一个"):
        assert token in PROMPT


def test_manual_photo_patrol_three_images_two_stoves_and_sink(tmp_path):
    """三张图分布在两个灶台 / 一个水槽：各自独立分析，标签区分同名灶台，风险取最高级。"""
    photos = [str(tmp_path / "stove_a.jpg"), str(tmp_path / "stove_b.jpg"),
              str(tmp_path / "sink.jpg")]
    scenes = {photos[0]: "灶台", photos[1]: "灶台", photos[2]: "水槽"}

    def analyze(path):
        scene = scenes[path]
        if path.endswith("stove_b.jpg"):
            return {"scene": scene, "normal": False, "confidence": "中",
                    "hazards": [{"item": "电磁炉未关", "confidence": "中", "score": 0.6,
                                 "evidence": "面板灯亮"}],
                    "summary": "电磁炉未关。"}
        return {"scene": scene, "normal": True, "confidence": "高", "hazards": [],
                "summary": "画面未见明确的厨房安全隐患。"}

    rep = manual_photo_patrol(photos, analyze, {"screen_alert": lambda m: None})
    assert rep["points"] == 3
    assert [d["target_label"] for d in rep["detail"]] == ["灶台1", "灶台2", "水槽"]
    assert rep["risk"] == "warn"
    assert rep["abnormal"] == ["灶台2"]
    assert "电磁炉未关" in rep["summary"]
    assert "2 张" not in rep["summary"] and "一切正常" not in rep["summary"]


def test_prompt_has_sota_heat_evidence_rules_for_induction_empty_pan():
    """2026-12-28 真板误报复盘（SOTA 口径）：
    单帧 RGB 不是温度计；静置锅具/剩菜/油膜/残渣/面板状态不清不能当 running
    或干烧；只有 active 热证据（明火/红热/沸腾/蒸汽/冒烟/亮灯）才可判加热，
    干烧需同时有 active 热证据与空锅/焦痕迹象；无人看管由状态机宽限窗口判断。"""
    from kitchen.vision import PROMPT

    for token in ("单帧不是温度计", "【干烧/空烧专项】",
                  "静置锅具、锅里有剩菜/蛋/汤、油膜反光、油花、锅底焦痕",
                  "不算正在加热", "不要因为锅具在灶上或状态看不清就写",
                  "不要仅因画面没人就写",
                  "只有同时看到「锅具在灶上且确实有 active 热证据」",
                  "confidence 最高给中"):
        assert token in PROMPT, token
    assert "必须按干烧处理" not in PROMPT
    assert "不要因为没火焰/没蒸汽/像静置就判正常" not in PROMPT


def test_auto_patrol_same_frame_dry_burn_only_stove_and_not_safe(tmp_path):
    """真板 2026-12-27 实测：三目标共用同一帧时，右侧空炒锅干烧被 VLM 判
    normal=false + 锅具干烧风险，旧实现把它复制给灶台/水槽/人在场三处、
    且状态机灶热=0 让整轮 risk=safe（审计标题仍写「巡检 · 安全」）。
    必须只归给灶台、整轮风险升到 warn、且只产生一条干烧事件。"""
    from kitchen.patrol import KITCHEN_TARGETS, patrol

    frame = tmp_path / "dry_burn.jpg"
    frame.write_bytes(_jpeg())
    log = tmp_path / "events.jsonl"
    alerts: list[str] = []

    def analyze(_frame):
        return {
            "scene": "厨房灶台区域", "person_present": False, "normal": False,
            "confidence": "中",
            "appliances": [
                {"name": "电磁炉", "state": "unknown", "confidence": "中",
                 "evidence": "右侧黑色电磁炉面板状态无法确认"},
            ],
            "hazards": [{
                "item": "锅具干烧风险", "confidence": "中", "score": 0.6,
                "evidence": "右侧黑色电磁炉上的炒锅空锅，锅内油膜冒烟，面板加热指示灯亮",
            }],
            "summary": "右侧炒锅存在干烧风险，需确认灶具状态。",
        }

    sinks = {
        "screen_alert": lambda msg: alerts.append(str(msg)),
        "manual_confirm": lambda msg: True,
    }
    rep = patrol(lambda t: str(frame), analyze, sinks, log_path=str(log),
                 targets=KITCHEN_TARGETS, state=KitchenState(mode="home"))
    assert rep["risk"] == "warn", rep["risk"]
    assert rep["abnormal"] == ["灶台"]
    assert [d["normal"] for d in rep["detail"]] == [False, True, True]
    assert all(not d.get("hazards") for d in rep["detail"][1:])
    assert "1 处需要留意" in rep["summary"]
    assert "灶台锅具干烧风险" in rep["summary"]
    assert "水槽锅具干烧风险" not in rep["summary"]
    assert "人在场锅具干烧风险" not in rep["summary"]
    rows = [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines()]
    assert sum(1 for r in rows if "锅具干烧风险" in str(r.get("hazard"))) == 1
    assert alerts


def test_cookware_only_without_active_heat_is_not_alerted(tmp_path):
    """2026-12-28 真板误报复现：锅具/剩菜/残渣在灶上但无 active 热证据
    （无明火/红热/沸腾蒸汽/冒烟/面板亮灯）→ 不得报干烧/无人看管烹饪，
    appliance 降 unknown，整轮保持安全。"""
    from kitchen.patrol import KITCHEN_TARGETS, patrol
    frame = tmp_path / "leftover_pan.jpg"
    frame.write_bytes(_jpeg())
    log = tmp_path / "events.jsonl"
    alerts: list[str] = []
    calls = []

    def analyze(_frame):
        calls.append(1)
        return {
            "scene": "厨房灶台区域", "person_present": False, "normal": False,
            "confidence": "高",
            "appliances": [
                {"name": "电磁炉", "state": "off", "confidence": "高",
                 "evidence": "左侧白色方形电磁炉面板无灯光亮起，无加热迹象"},
                {"name": "燃气灶", "state": "running", "confidence": "高",
                 "evidence": "右侧黑色灶具上放置有锅具，锅内有少量剩菜和油渍，旋钮状态看不清"},
            ],
            "hazards": [{
                "item": "锅具干烧风险", "confidence": "高", "score": 0.9,
                "evidence": "右侧灶具上锅内有少量油渍或残渣，灶具是否开启无法确认",
            }],
            "summary": "右侧锅具疑似干烧，状态不明。",
        }

    rep = patrol(lambda t: str(frame), analyze, {
        "screen_alert": lambda msg: alerts.append(str(msg)),
        "manual_confirm": lambda msg: True,
    }, log_path=str(log), targets=KITCHEN_TARGETS,
        state=KitchenState(mode="home"))

    assert calls
    assert rep["risk"] == "safe", rep
    assert rep["abnormal"] == []
    fused = rep.get("fused") or {}
    assert fused.get("hot") == 0.0
    assert fused.get("heat_evidence") != "active"
    states = fused.get("states") or {}
    gas = states.get("燃气灶")
    assert gas is not None and gas["state"] == "unknown", states
    assert alerts == []
    rows = [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines()]
    assert not any("干烧" in str(r.get("hazard", "")) for r in rows)
