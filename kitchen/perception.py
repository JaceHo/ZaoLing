#!/usr/bin/env python3
"""多模态感知融合：视觉事件 + 音频事件 -> 灶台/器具状态证据。

为什么需要融合（2026-12-18 真机探针结论，样本见 docs/PERCEPTION.md）：
- 单帧 RGB 视觉对「灶热」覆盖**不平衡**：燃气灶明火、电炉红热证据强；
  电磁炉/微波炉/空气炸锅在静态帧里几乎没有热特征（只能靠面板灯、沸腾、
  食物状态间接推断），且小模型对部分画面会烧光 token 输出为空。
- 市售标杆 Stovyn 同样没有只靠摄像头：热成像 + 摄像头 + 麦克风哨声检测三模态。
- 因此本模块的规则：**有证据才升级，无证据报 unknown，绝不假报 safe**
  （对齐打烊 Closing Guard 的 unsure 哲学）。

输入：
- vision_events: [{"appliance": "燃气灶|电炉盘|电磁炉|微波炉|空气炸锅",
                   "state": "running|warm|off|unknown", "evidence": str,
                   "confidence": "高|中|低"}]
- audio_events:  [{"kind": "sizzle|flame|hum|beep|whistle|speech",
                   "confidence": "高|中|低"}]   （板上由麦克风通道产生）
输出 fused: {"states": {器具: state}, "hot": 0..1, "cooking": bool,
             "confidence": "高/中/低/unknown"}
"""
from __future__ import annotations

import re

_STATE_SCORE = {"running": 0.95, "warm": 0.70, "off": 0.0}
_STATE_RANK = {"off": 0, "unknown": 1, "warm": 2, "running": 3}

# 热证据分级（2026-12-28 真板误报复盘 + SOTA 口径）：
# - 单帧 RGB 不能测「温度」；`hot` 只是视觉热态风险分，不是摄氏度/热度读数。
# - 只有**直接可见的加热证据**才算 running/warm 依据；锅具/剩菜/油膜反光/
#   焦痕/「面板状态不清」都不算。没有 active 证据时降级 unknown，不制造告警。
# - strong = 明火/红热/冒烟/起火等强可见热证据；medium = 沸腾/蒸汽/面板灯等
#   间接热证据（仍需连续两帧确认后才进 danger 阈值）；off = 明确关闭证据。
_HEAT_TARGET = (r"(?:明火|火焰|火光|蓝焰|火苗|红热|烧红|蒸汽|热气|冒烟|烟雾|"
                r"沸腾|油花|气泡|加热迹象|加热指示灯|加热灯|加热|指示灯|灯光|"
                r"数码管|显示|亮灯)")
_HEAT_NEGATION_RE = re.compile(
    r"(?:无|没有|未见|未发现|看不到|没看到|并无|不具备|不存在)\s*"
    r"(?:任何|明显|可见|亮起|亮着|面板|的|\s)*" + _HEAT_TARGET +
    r"(?:\s*(?:亮起|亮着|显示|或|和|及|\s)*" + _HEAT_TARGET + r")*")
_HEAT_STRONG_RE = re.compile(
    r"(?:明火|火焰|火光|蓝色?火(?:焰|苗)?|蓝焰|蓝火|火苗|红热|烧红|发红|炭火|起火|着火|"
    r"冒烟|浓烟|烟雾|油烟|焦烟)")
_HEAT_MEDIUM_RE = re.compile(
    r"(?:沸腾|滚沸|翻滚|气泡|蒸汽|热气|滋滋|嘶嘶|加热灯|指示灯|数码管|"
    r"面板灯|显示灯|加热中|正在加热|加热状态|炉火|余温|温热|发烫|烫手|热锅)")
_HEAT_OFF_RE = re.compile(
    r"(?:无灯光|没有灯光|无(?:可见)?指示灯|无(?:可见)?数码管|无显示|指示灯灭|面板.{0,5}(?:灭|黑|关闭|无显示)|"
    r"数码管.{0,5}(?:灭|无|不亮)|旋钮.{0,8}(?:关闭|关|off|指在关)|关闭位置|"
    r"已关闭|已关|关火|熄火|未点火|未打开|没开|无加热迹象|未见加热|"
    r"无明火|无火焰|没有火焰|无蒸汽|无热气|无烟|炉头无火焰|"
    r"未见.{0,4}(?:火焰|明火|烟雾|蒸汽|沸腾)|没有在工作|不在工作|静置|冷锅)")
# 弱模型状态词漂移（同置信度漂移 M1）：实测网关/提示漂移会把 running 写成
# on / heating / 加热中、off 写成 关/closed。旧实现查表落空 → 0 分且 confidence
# 低，不是 unknown，to_state_inputs 反而返回 0.0；这里先归一到五档约定，
# 不认识的词保守归 unknown（无证据不许算冷）。
_STATE_ALIASES = {
    "running": "running", "on": "running", "active": "running",
    "heating": "running", "cooking": "running", "burning": "running",
    "开": "running", "开着": "running", "加热中": "running",
    "燃烧中": "running", "运行中": "running", "工作中": "running",
    "warm": "warm", "hot": "warm", "residual": "warm",
    "余温": "warm", "温热": "warm", "热": "warm",
    "off": "off", "closed": "off", "inactive": "off", "idle": "off",
    "关": "off", "关闭": "off", "熄火": "off", "停止": "off", "关机": "off",
    "unknown": "unknown",
}


def normalize_state(state) -> str:
    if not isinstance(state, str):
        return "unknown"
    return _STATE_ALIASES.get(state.strip().lower(), "unknown")
_CONF = {"高": 1.0, "中": 0.6, "低": 0.3}
# 弱模型语言漂移（探针 M1）：置信度写成英文 high/medium/low（或大写）时，
# 旧实现查表落空得 0 分 → 明火 running×0 = 0.0 → 假 safe。统一归一到中文档位。
_CONF_ALIASES = {
    "high": "高", "h": "高", "very high": "高",
    "medium": "中", "mid": "中", "med": "中", "normal": "中",
    "low": "低", "l": "低",
}


_PLACEHOLDER_HAZARDS = {
    "隐患名", "具体隐患", "隐患", "隐患名称", "隐患描述", "hazard", "hazard_name",
    "item", "name", "示例", "占位符", "待填写", "待补充", "xxx", "...", "…",
    "无", "无危险", "无隐患", "none", "null", "n/a", "na",
}


def is_placeholder_hazard(item):
    """模型把提示词示例词（如「隐患名」）当成真实隐患返回：识别占位/空泛词。"""
    if not isinstance(item, str):
        return False
    s = item.strip().strip("<>《》【】[]（）()\"'“”‘’ :：")
    if not s:
        return False
    low = "".join(s.split()).lower()
    if low in _PLACEHOLDER_HAZARDS:
        return True
    if low.startswith(("具体隐患", "隐患名", "隐患描述", "占位")):
        return True
    # 模板残留：<隐患> / {item} / 待填写...
    if (s[0], s[-1]) in (("<", ">"), ("{", "}"), ("[", "]")):
        return True
    return False


def repair_hazard_item(item, evidence="", action="", summary=""):
    """占位隐患项修复成可朗读的具体描述。

    优先用模型给的 evidence（画面依据），其次 action / summary；
    返回 (修复后的 item, 是否发生修复)。修不出来时返回 ("", True)，由调用方降级为低分。
    """
    if not is_placeholder_hazard(item):
        return (item.strip() if isinstance(item, str) else "", False)
    for cand in (evidence, action, summary):
        if not isinstance(cand, str):
            continue
        c = cand.strip().strip("<>《》【】[]（）()\"'“”‘’ :：")
        if not c or is_placeholder_hazard(c):
            continue
        c = re.split(r"[。；;\n]", c)[0].strip("，, ")
        if len(c) > 28:
            c = c[:28].rstrip("，,；; ")
        if c and not is_placeholder_hazard(c):
            return c, True
    return "", True


_CLUTTER_HAZARD_RE = re.compile(
    r"(?:药品|药瓶|药盒|药罐|保健品|瓶罐杂乱|瓶瓶罐罐|桌面杂物|杂物堆)")
_KITCHEN_DANGER_RE = re.compile(
    r"(?:明火|火焰|起火|冒烟|干烧|烧焦|燃气|煤气|泄漏|漏气|溢水|漏水|"
    r"积水|漏电|触电|烫伤|无人看管|离人|易燃|进水)")


def heat_evidence_level(evidence) -> str:
    """把一条可见依据归到 heat evidence 分级：strong / medium / off / none。

    先剔除否定短语（「无明火」「无蒸汽」）再找正向热证据，避免把否定句误判成
    有热；off 在原文上找（「无灯光亮起」本身就是 off 依据）。没有任何热证据的
    锅具/剩菜/油膜/「状态不清」返回 none，调用方必须降级 unknown。
    """
    raw = str(evidence or "").strip()
    if not raw:
        return "none"
    stripped = _HEAT_NEGATION_RE.sub(" ", raw)
    if _HEAT_STRONG_RE.search(stripped):
        return "strong"
    if _HEAT_MEDIUM_RE.search(stripped):
        return "medium"
    if _HEAT_OFF_RE.search(raw):
        return "off"
    return "none"


def evidence_supports_heat_state(state, evidence) -> bool:
    """器具 state 是否被可见依据支持（空 evidence 兼容旧适配层/合成夹具）。"""
    raw = str(evidence or "").strip()
    if not raw:
        return True
    lvl = heat_evidence_level(raw)
    if state in ("running", "warm"):
        return lvl in ("strong", "medium")
    if state == "off":
        return lvl == "off"
    return True


_HEAT_HAZARD_RE = re.compile(
    r"(?:明火|火焰|火光|热源|干烧|空烧|无人看管烹饪|无人看管的热锅|"
    r"离人|油温过高|油锅|糊锅|焦糊|过热|余热|烫伤|灶台仍热|灶台热)")


def heat_hazard_needs_active_evidence(item, evidence="") -> bool:
    """热相关隐患（干烧/热源/明火/无人看管烹饪）必须有热证据才可告警。

    真实板端 2026-12-28：模型把「锅在灶上 + 状态不清」写成锅具干烧，
    以及把「油花/残渣」当成沸腾；这里只约束有非空 evidence 的条目（旧
    适配层空证据保持兼容），燃气泄漏/漏气等非热隐患不受影响。
    """
    text = f"{item or ''} {evidence or ''}"
    if not _HEAT_HAZARD_RE.search(str(item or "")):
        return False
    if any(w in text for w in ("泄漏", "漏气", "燃气味", "煤气味")):
        return False
    return True


def hazard_is_actionable(h) -> bool:
    """隐患是否值得上屏/告警：低置信且无依据、或纯居家杂物的误报只留日志。

    真实板端 2026-12-26：MiniCPM-V 把桌上的药瓶/瓶罐当 hazards（confidence=低、
    evidence=""），旧逻辑仍进 abnormal/summary，UI 显示「需要留意：药品瓶罐」。
    契约：有证据才升级；低置信无依据的模型脑补与厨房安全无关的居家杂物
    不进入用户可见告警（调用方另存 _filtered_low_hazards 供审计排障）。
    2026-12-28：热相关隐患的证据必须包含 active 热证据（明火/红热/沸腾/
    蒸汽/冒烟/面板灯等），只有「锅在哪、残渣、状态不清」一律不告警。
    """
    if not isinstance(h, dict):
        return False
    item = str(h.get("item") or "").strip()
    if not item:
        return False
    if h.get("_from_string"):
        return True
    if h.get("_evidence_downgraded"):
        return False
    evidence = str(h.get("evidence") or "").strip()
    conf = normalize_confidence(h.get("confidence", ""))
    if (evidence and heat_hazard_needs_active_evidence(item, evidence)
            and heat_evidence_level(evidence) not in ("strong", "medium")):
        return False
    # 明确的厨房安全词（干烧/明火/燃气…）即使模型置信度字段畸形也必须保守告警；
    # 低置信且无依据只用来抑制非危险词的脑补（如药瓶杂物）。
    danger = bool(_KITCHEN_DANGER_RE.search(item + " " + evidence))
    if conf not in ("高", "中") and not evidence and not danger:
        return False
    if _CLUTTER_HAZARD_RE.search(item):
        blob = item + " " + evidence
        if not _KITCHEN_DANGER_RE.search(blob):
            return False
    return True


_SAFE_SUMMARY_RE = re.compile(
    r"(?:未见|无|没有|未发现)(?:明确|明显|任何)?(?:厨房)?(?:安全)?(?:隐患|异常)|"
    r"一切正常|未见异常|无危险")


def is_safe_summary(text) -> bool:
    """模型摘要是否明确表示没有厨房安全隐患（用于纠正 normal 布尔抖动）。"""
    return bool(_SAFE_SUMMARY_RE.search(str(text or "")))


def is_clutter_only_summary(text) -> bool:
    """正常判定的一句话摘要是否只在描述居家杂物（药瓶/瓶罐/杂物）而无厨房危险。"""
    t = str(text or "")
    if not t:
        return False
    return bool(_CLUTTER_HAZARD_RE.search(t)) and not bool(_KITCHEN_DANGER_RE.search(t))


def normalize_confidence(conf):

    """英文/混合大小写置信度 → 高/中/低；不认识的原样返回（保守 0 分）。

    非字符串（模型偶发 confidenc=[]/{}/null）：不可哈希值归一为空串，避免
    后续 `_CONF.get(conf)` 抛 unhashable TypeError 打崩整轮巡检。
    """
    if not isinstance(conf, str):
        try:
            hash(conf)
        except TypeError:
            return ""
        return conf
    c = conf.strip()
    return _CONF_ALIASES.get(c.lower(), c)

# 音频 -> 推断（只在无人视觉确认时作为旁证；单独音频不足以定高危）
_AUDIO_HINT = {
    "sizzle": ("油锅/烹饪中", 0.6),
    "flame": ("燃气燃烧声", 0.7),
    "hum": ("电器风机运转（微波炉/炸锅类）", 0.5),
    "beep": ("定时器/蜂鸣", 0.4),
    "whistle": ("水开/哨笛", 0.6),
    "speech": ("有人声", 0.5),
}


def _event_list(raw) -> list:
    """把适配层的单路输入归一成事件列表。

    兼容单条 dict（简单适配器常把一路结论直接传进来）并拒绝脏容器；
    旧实现直接 `for ev in raw` 会把单 dict 拆成键名、把 int 迭代崩掉。
    """
    if raw is None:
        return []
    if isinstance(raw, dict):
        return [raw]
    if isinstance(raw, (list, tuple)):
        return list(raw)
    return []


def fuse(vision_events: list[dict] | None = None,
         audio_events: list[dict] | None = None) -> dict:
    """融合一帧视觉与一段音频，产出灶台级证据。

    `hot` 的口径自 2026-12-28 起明确为**视觉热态风险分（0..1，非温度）**：
    running=0.95 / warm=0.70 × 置信度；它只在有 active 热证据时成立。
    同时输出 `heat_evidence`（active/off/unknown/none）与 `heat_strength`
    （strong/medium），供状态机做清热、过期与中证据连续帧确认。
    """
    states: dict[str, dict] = {}
    for ev in _event_list(vision_events):
        if not isinstance(ev, dict):            # 脏条目（探针 O1）：跳过不崩
            continue
        # 真实视觉链路（vision.parse_verdict）器具键是 name；合成/旧事件用
        # appliance。两套命名都认，否则全部塌缩成「未知」一条（探针 K1）。
        name_raw = ev.get("appliance") or ev.get("name") or "未知"
        # 探针 I3：字段类型漂移（name 写成 list/dict）曾是 unhashable TypeError，
        # 整个巡检崩掉；非字符串名称不给器具结论，跳过。
        if not isinstance(name_raw, str):
            continue
        name = name_raw.strip() or "未知"
        if name.lower() == "none":
            continue                      # 提示词约定：拿不准填 none（大小写/空白同义）
        st = normalize_state(ev.get("state", "unknown"))
        conf = normalize_confidence(ev.get("confidence", "低"))
        evid = str(ev.get("evidence") or "").strip()
        lvl = heat_evidence_level(evid) if evid else ""
        original_st = st
        # 证据门控：非空 evidence 若不支持该状态，一律降级 unknown。
        # 兼容旧适配层/合成夹具的空 evidence（旧行为保留），但真实 VLM 输出
        # 均带 evidence，锅具/剩菜/油膜/状态不清不会再被当成 running/warm/off。
        if evid and not evidence_supports_heat_state(st, evid):
            st = "unknown"
        prev = states.get(name)
        new_c = _CONF.get(conf, 0)
        prev_c = _CONF.get(prev["confidence"], 0) if prev else -1
        # 同置信度冲突取更保守（unknown 高于 off）：一条 off 与一条 unknown
        # 并存时应保持存疑；真正的明确 off 会由 heat_evidence=off 清热。
        rank = _STATE_RANK.get(st, 0)
        prev_rank = _STATE_RANK.get(prev["state"], 0) if prev else -99
        # 同置信度冲突（VLM 抖动：同一器具两条相反状态）：取更保守（更热/更
        # 存疑）的那个，结果与证据顺序无关（探针 K1，旧实现先到先得）
        if (prev is None or new_c > prev_c
                or (new_c == prev_c and rank > prev_rank)):
            rec = {"state": st, "evidence": ev.get("evidence", ""),
                   "confidence": conf}
            if st != original_st:
                rec["original_state"] = original_st
                rec["_evidence_downgraded"] = True
                rec["evidence_level"] = lvl or "none"
            states[name] = rec

    # 音频只作旁证：标注「听到」，不单独把任何器具判 running
    heard = []
    for a in _event_list(audio_events):
        if not isinstance(a, dict):
            continue
        kind = a.get("kind", "")
        if not isinstance(kind, str):
            continue                              # 探针 I3：list/dict kind 不崩
        kind = kind.strip().lower()
        if kind in _AUDIO_HINT:
            heard.append({"kind": kind, "hint": _AUDIO_HINT[kind][0],
                          "confidence": normalize_confidence(a.get("confidence", "低"))})

    hot = max((_STATE_SCORE.get(s["state"], 0.0) * _CONF.get(s["confidence"], 0.0)
               for s in states.values()), default=0.0)
    cooking = any(s["state"] == "running" for s in states.values()) or \
        any(h["kind"] in ("sizzle", "whistle") for h in heard)
    has_unknown = any(s["state"] == "unknown" for s in states.values())
    if not states and not heard:
        conf = "unknown"
    elif hot > 0:
        conf = "高" if hot >= 0.7 else ("中" if hot >= 0.4 else "低")
    elif has_unknown:
        conf = "unknown"
    else:
        conf = "低"

    # 灶台级热证据分类：active / off / unknown / none
    active_states = [s for s in states.values() if s["state"] in ("running", "warm")]
    if active_states:
        heat_evidence = "active"
        strength = "medium"
        for s in active_states:
            evid = str(s.get("evidence") or "").strip()
            lvl = heat_evidence_level(evid) if evid else "strong"  # 空证据兼容旧夹具
            if lvl == "strong":
                strength = "strong"
                break
        heat_strength = strength
    elif states and all(s["state"] == "off"
                        and normalize_confidence(s.get("confidence")) in ("高", "中")
                        for s in states.values()):
        heat_evidence = "off"
        heat_strength = ""
    elif states:
        heat_evidence = "unknown"
        heat_strength = ""
    elif heard:
        # 仅音频旁证（无视觉器具结论）：既不宣告热，也不能清零旧热（探针 L1）；
        # 与「有画面但看不清」的 unknown 区分，避免部署后误清已确认热态。
        heat_evidence = "audio"
        heat_strength = ""
    else:
        heat_evidence = "none"
        heat_strength = ""
    out = {"states": states, "heard": heard, "hot": round(hot, 3),
           "cooking": cooking, "confidence": conf}
    # 空/脏容器（探针 X1）保持旧返回形状，避免破坏既有精确断言；
    # 无有效器具结论时上层按 unknown 处理即可。
    if states or heard:
        out["heat_evidence"] = heat_evidence
        out["heat_strength"] = heat_strength
    return out


def to_state_inputs(fused: dict, person_present: bool) -> tuple[float, bool]:
    """把融合结果映射到 state.py 的 (stove_hot, person_present) 输入。

    注意：unknown 不进状态机——保持上一轮状态，由上层记 unknown 事件。
    音频只是旁证（探针 L1）：有声音没画面时既不宣告热、也不宣告冷——
    旧实现 confidence 为「低」会让 hot=0 把上一轮已确认的灶热清零（假 safe）。
    只有视觉 states 真有器具判定时才返回数值热度；否则一律 -1 沿用旧值。
    """
    if fused.get("confidence") == "unknown" or not fused.get("states"):
        return -1.0, person_present        # -1 = 无有效证据（调用方保持旧值）
    return float(fused.get("hot", 0.0)), person_present


if __name__ == "__main__":
    import json
    demo = fuse(
        [{"appliance": "燃气灶", "state": "running",
          "evidence": "蓝色火焰", "confidence": "高"}],
        [{"kind": "flame", "confidence": "中"}])
    print(json.dumps(demo, ensure_ascii=False))
    print(to_state_inputs(demo, person_present=True))
