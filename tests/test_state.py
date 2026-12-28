#!/usr/bin/env python3
"""时序状态机 v2：离家/在家双模式 × 灶热 × 「我在这里」确认。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kitchen.state import (AWAY_RETURN_GRACE_SEC, HOT_EVIDENCE_TTL_SEC,
                           PERSON_GRACE_SEC, KitchenState, acknowledge,
                           risk_level, update_state)

T0 = 1700000000.0


def test_home_mode_attended_is_safe():
    st = update_state(KitchenState(), stove_hot=0.9, person_present=True, ts=T0)
    assert risk_level(st, ts=T0) == "safe"


def test_home_mode_absence_escalates():
    st = update_state(KitchenState(), 0.9, True, ts=T0)
    st = update_state(st, 0.9, False, ts=T0)
    assert risk_level(st, ts=T0) == "warn"                       # 刚离开，可能拿调料
    assert risk_level(st, ts=T0 + PERSON_GRACE_SEC + 5) == "danger"
    assert risk_level(st, ts=T0 + PERSON_GRACE_SEC - 5) == "warn"


def test_away_mode_immediate_danger():
    """核心语义修正：人不在『家』里才是真风险，而非不在画面里。"""
    st = update_state(KitchenState(), 0.9, True, ts=T0)
    st = update_state(st, 0.9, False, ts=T0, mode="away")
    assert st.mode == "away"
    assert risk_level(st, ts=T0) == "warn"                       # 折返宽限内
    assert risk_level(st, ts=T0 + AWAY_RETURN_GRACE_SEC + 5) == "danger"


def test_away_mode_person_back_is_safe():
    """刁钻探针 C（2026-12-18）：人已折返站在灶台边、未切回 home，也不该报 danger。"""
    st = update_state(KitchenState(), 0.9, True, ts=T0)
    st = update_state(st, 0.9, False, ts=T0, mode="away")
    assert risk_level(st, ts=T0 + AWAY_RETURN_GRACE_SEC + 5) == "danger"  # 无人超宽限
    st_back = update_state(st, 0.9, True, ts=T0 + AWAY_RETURN_GRACE_SEC + 6)
    assert risk_level(st_back, ts=T0 + AWAY_RETURN_GRACE_SEC + 7) == "safe"


def test_acknowledge_downgrades():
    st = update_state(KitchenState(), 0.9, False, ts=T0, mode="away")
    st = acknowledge(st, ts=T0)
    assert risk_level(st, ts=T0) == "safe"                       # 「我在这里」
    assert risk_level(st, ts=T0 + PERSON_GRACE_SEC) == "safe"    # 窗口内保持


def test_stove_cools_down():
    st = update_state(KitchenState(), 0.9, False, ts=T0, mode="away")
    late = T0 + 60 * 40                                          # 40 分钟无新证据
    assert risk_level(st, ts=late) == "safe"                     # 0.9-0.04*40 < 0.5


def test_explicit_off_clears_stale_visual_heat():
    """真板 2026-12-28：20:08 的 0.95 到 20:28 双灶明确 off 仍挂 0.93。
    新链路下 heat_evidence=off 必须立即清热。"""
    st = update_state(KitchenState(), 0.9, False, ts=T0, mode="away",
                      heat_evidence="active", heat_strength="strong")
    assert st.stove_hot == 0.9
    cleared = update_state(st, 0.0, False, ts=T0 + 100, mode="away",
                           heat_evidence="off")
    assert cleared.stove_hot == 0.0
    assert cleared.hot_seen_ts is None
    assert risk_level(cleared, ts=T0 + 100) == "safe"


def test_active_heat_expires_without_fresh_evidence():
    """单帧 active 证据只有 90s TTL，不再按 0.04/min 拖 11 分钟。"""
    st = update_state(KitchenState(), 0.9, False, ts=T0, mode="away",
                      heat_evidence="active", heat_strength="strong")
    assert risk_level(st, ts=T0 + AWAY_RETURN_GRACE_SEC + 5) == "danger"
    # TTL 内 unknown 帧仍保守保留；TTL 后过期转 safe
    held = update_state(st, -1, False, ts=T0 + 80, mode="away",
                        heat_evidence="unknown")
    assert held.stove_hot > 0.5
    later = update_state(held, -1, False,
                         ts=T0 + HOT_EVIDENCE_TTL_SEC + 10, mode="away",
                         heat_evidence="unknown")
    assert later.stove_hot == 0.0
    assert risk_level(later, ts=T0 + HOT_EVIDENCE_TTL_SEC + 10) == "safe"


def test_single_medium_evidence_needs_second_frame():
    """单帧中等热证据（静态图蒸汽/面板灯）先到待确认档 <0.5，
    连续第二帧在 120s 内才越过阈值。"""
    st = update_state(KitchenState(), 0.7, False, ts=T0, mode="away",
                      heat_evidence="active", heat_strength="medium")
    assert st.stove_hot < 0.5
    assert st.hot_streak == 1
    st2 = update_state(st, 0.7, False, ts=T0 + 30, mode="away",
                       heat_evidence="active", heat_strength="medium")
    assert st2.stove_hot >= 0.5
    assert st2.hot_streak == 2


def test_legacy_persisted_hot_without_provenance_is_cleared():
    """升级前 board_state.json 里只有 stove_hot、没有 hot_seen_ts：
    部署后第一轮 unknown 必须立即把旧 0.95 作废；单帧 medium 也不能继承。"""
    legacy = KitchenState(stove_hot=0.95, person_present=False,
                          updated_ts=T0, mode="away")
    assert legacy.hot_seen_ts is None
    # TTL 内旧格式状态仍保留（兼容既有调用）；超过 90s 的持久化旧热作废
    held = update_state(legacy, -1, False, ts=T0 + 5, mode="away",
                        heat_evidence="unknown")
    assert held.stove_hot > 0.5
    out = update_state(legacy, -1, False,
                       ts=T0 + HOT_EVIDENCE_TTL_SEC + 10, mode="away",
                       heat_evidence="unknown")
    assert out.stove_hot == 0.0
    med = update_state(legacy, 0.7, False, ts=T0 + 5, mode="away",
                       heat_evidence="active", heat_strength="medium")
    assert med.stove_hot < 0.5
    assert med.hot_streak == 1


if __name__ == "__main__":
    test_home_mode_attended_is_safe()
    test_home_mode_absence_escalates()
    test_away_mode_immediate_danger()
    test_away_mode_person_back_is_safe()
    test_acknowledge_downgrades()
    test_stove_cools_down()
    print("test_state OK")
