#!/usr/bin/env python3
"""多模态感知融合的单测（确定性，无网络）。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from kitchen.perception import (fuse, hazard_is_actionable, heat_evidence_level,
                                to_state_inputs)
from kitchen.vision import parse_verdict


def test_gas_flame_high():
    r = fuse([{"appliance": "燃气灶", "state": "running",
               "evidence": "蓝色火焰", "confidence": "高"}])
    assert r["hot"] == 0.95 and r["confidence"] == "高" and r["cooking"]


def test_induction_boiling_medium():
    r = fuse([{"appliance": "电磁炉", "state": "running",
               "evidence": "锅内沸腾", "confidence": "中"}])
    assert abs(r["hot"] - 0.57) < 1e-6 and r["confidence"] == "中"


def test_all_off_low():
    r = fuse([{"appliance": "微波炉", "state": "off",
               "evidence": "无指示灯", "confidence": "高"}])
    assert r["hot"] == 0.0 and r["confidence"] == "低"


def test_unknown_stays_unknown():
    r = fuse([{"appliance": "电炉盘", "state": "unknown", "confidence": "低"}])
    assert r["confidence"] == "unknown"
    hot, present = to_state_inputs(r, person_present=False)
    assert hot == -1.0                      # 调用方保持旧值，不伪造


def test_empty_is_unknown():
    r = fuse([], [])
    assert r["confidence"] == "unknown"


def test_audio_is_circumstantial_only():
    r = fuse([], [{"kind": "sizzle", "confidence": "高"}])
    assert r["hot"] == 0.0                  # 单独声音不升级高危
    assert r["cooking"]                     # 但记「在烹饪」


def test_audio_never_marks_running():
    r = fuse([], [{"kind": "hum", "confidence": "高"}])
    assert all(s["state"] != "running" for s in r["states"].values())


def test_parse_verdict_scores_appliances():
    v = parse_verdict('{"normal":true,"appliances":[{"name":"燃气灶",'
                      '"state":"running","confidence":"高"}]}')
    assert v["appliances"][0]["score"] == 0.9


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"{name} OK")


def test_leftover_cookware_not_running_and_not_heat_evidence():
    """2026-12-28 真板误报：锅内剩菜/油渍/旋钮看不清 → running 降 unknown，
    不产生 active 热证据，hot=0。"""
    r = fuse([{"name": "燃气灶", "state": "running", "confidence": "高",
               "evidence": "右侧灶具上放置有锅具，锅内有少量剩菜和油渍，旋钮状态看不清"}])
    assert r["states"]["燃气灶"]["state"] == "unknown"
    assert r["states"]["燃气灶"]["_evidence_downgraded"] is True
    assert r["hot"] == 0.0
    assert r["heat_evidence"] == "unknown"


def test_explicit_off_evidence_is_off_heat():
    r = fuse([{"name": "电磁炉", "state": "off", "confidence": "高",
               "evidence": "面板无灯光亮起，无加热迹象"},
              {"name": "燃气灶", "state": "off", "confidence": "高",
               "evidence": "炉头无火焰，旋钮处于关闭位置"}])
    assert r["heat_evidence"] == "off"
    assert r["hot"] == 0.0


def test_dry_burn_hazard_requires_active_heat_evidence():
    cookware_only = {"item": "锅具干烧风险", "confidence": "高", "score": 0.9,
                     "evidence": "右侧灶具上锅内有少量油渍或残渣，灶具是否开启无法确认"}
    assert heat_evidence_level(cookware_only["evidence"]) == "none"
    assert hazard_is_actionable(cookware_only) is False

    smoking = {"item": "锅具干烧风险", "confidence": "中", "score": 0.6,
               "evidence": "锅内油膜冒烟，面板加热指示灯亮"}
    assert heat_evidence_level(smoking["evidence"]) == "strong"
    assert hazard_is_actionable(smoking) is True


def test_blue_flame_counts_as_strong_heat():
    assert heat_evidence_level("燃气灶右炉头可见蓝色火焰") == "strong"


def test_negated_flame_is_not_strong_heat():
    assert heat_evidence_level("炉头无火焰，面板无灯光亮起") == "off"


def test_real_board_off_phrases_are_off_not_heat():
    """真板 22:13 实际输出：面板无亮起指示灯/无可见数码管/无蒸汽或热气
    应判 off，不得被「指示灯」「亮灯」残留词误判成 medium 热证据。"""
    for ev in (
        "左侧白色面板电磁炉，面板无亮起指示灯，无蒸汽或热气迹象",
        "左侧白色电磁炉面板无可见指示灯亮起或数码管显示",
        "左侧白色电磁炉，面板上有十字定位线，无可见数码管亮起或指示灯",
        "右侧黑色电磁炉上放有炒锅，但无明火、无红热、无蒸汽、无面板亮灯等 active 热证据",
        "左侧白色面板电磁炉，无可见加热指示灯亮起，无蒸汽或冒烟",
    ):
        assert heat_evidence_level(ev) == "off", ev
        assert fuse([{"name": "电磁炉", "state": "off", "confidence": "高",
                      "evidence": ev}])["heat_evidence"] in ("off", "unknown"), ev
