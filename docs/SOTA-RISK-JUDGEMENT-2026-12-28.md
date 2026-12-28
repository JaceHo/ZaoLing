# 灶灵风险判定 SOTA 复盘（2026-12-28）

## 1. 用户质疑与结论

用户收到飞书告警「厨房内无人看管，灶台热度 0.95（置信度高）」，质疑：画面里
没有做饭、正常，为什么报 0.95？**结论：这个 0.95 不是温度，也不是 20:18
当前的画面结论，而是 20:08 一帧 VLM 误判留下的陈旧记忆。**

真板事件链（`scratch/board_events_tail.jsonl` 复核）：

| 时间 | 板端实际输出 | 说明 |
|---|---|---|
| 20:08:07 / 20:08:33 | VLM：右侧黑色电磁炉上锅内有食材正在沸腾/油炸，油花翻滚（高） | 静置锅具/油花被当成沸腾；`fused.hot=0.95` |
| 20:17:10 | VLM：电磁炉 off、燃气灶 unknown；另报「锅具干烧风险」（evidence：锅内少量油渍/残渣，无法确认） | 旧提示词干烧专项把「状态不清」当干烧 |
| 20:18:32 | 状态机 danger：「无人看管，灶台热度 0.95」 | 同轮 fused 实际 `hot=0.0`、双灶 off/unknown；告警里的 0.95 是 10 分钟前的旧值 |
| 20:28:43 / 20:30:08 | 双灶明确 off（无灯、无火焰、旋钮关闭），`hot=0.0` | 仍报 warn/danger 0.93 / 0.88，因 `max(旧,新)` + 0.04/min 慢衰减 |

根因三条：
1. **把视觉风险分写成「热度」**，用户自然理解成温度；
2. **单帧 VLM 过度断言**：把静置锅、剩菜、油花/油膜反光当成沸腾/油炸，把
   「锅在灶上 + 看不清楚」当成干烧；
3. **时序状态机陈旧热度无法清热**：`update_state` 用 `max(stove_hot, hot_in)`
   且只按 0.04/min 衰减，off 也不清零，导致 0.95 挂 11 分钟；三个巡检目标
   各自抓帧时同一干烧还被复制到灶台/水槽/人在场三处。

## 2. 线上 SOTA 做法（摄像头 / 音频如何判 warn/risk）

| 来源 | 核心做法 | 对灶灵的启示 |
|---|---|---|
| NIST《Sensors and Machine Learning Models to Prevent Cooktop Ignition and Ignore Normal Cooking》<https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=932694> | 多传感器 + ML 区分「正常烹饪」与「点火前兆」，VOC 单传感器最佳 FAR 0.02、零漏报；强调不能靠单一信号 | 不能只凭一张 RGB 图断言正在加热/干烧；正常烹饪（蒸汽、油烟、沸腾声）是主要误报源 |
| NIST TN 1784 <https://nvlpubs.nist.gov/nistpubs/TechnicalNotes/NIST.TN.1784.pdf> | 正常烹饪本身会产生烟雾/误报 | 「有烟/有汽/有声音」不等于危险，必须结合持续性与上下文 |
| CPSC 报告 <https://www.cpsc.gov/s3fs-public/pdfs/35217a.pdf> | 锅底热电偶比室温/烟雾更接近点火前兆；烟雾/热电偶仍有误报，多输入融合是方向 | 真正测温/热成像最可靠；RGB 只能做证据分级与转人工 |
| Stovyn <https://stovyn.com/> | Standard = thermal-only + 哨声检测；Pro = thermal + camera AI；官网明确 thermal AI 用来排除热锅/蒸汽；响应窗口倒计时 +「我在这里」 | 摄像头是事件上下文与二次确认，不是主热传感器；告警要有响应窗口与确认动作 |
| Forgotten Stove <https://forgottenstove.com/> | 64 像素热成像阵列 + 24GHz mmWave 存在雷达，30s grace period，本地蜂鸣 + 远程提醒 | presence + context + 宽限窗口；无人在场不单独等于危险，要结合热源 |
| Smart Pot (CSUF AIMHC 2024) <https://www.fullerton.edu/ecs/faculty/apanangadan/publications/Smart_Pot-AIMHC-2024.pdf> | 炉灶上方 RGB + 红外热成像 + 温度传感器，CNN 分析连续图像序列判断烹饪阶段 | 连续帧序列 + 多传感器；单帧只做候选 |
| CSUF IEEE IRI 2025 智能烹饪助手 <https://www.fullerton.edu/ecs/faculty/apanangadan/publications/IEEE_IRI_2025__smart_cooking_assistant.pdf> | YOLO11 在 1339 张自定义炉灶图像上识别 6 种烹饪状态 | 输出应是离散状态（off/running/unknown）而非伪温度数值 |
| EPIC-SOUNDS <https://epic-kitchens.github.io/epic-sounds/site> / arXiv <https://arxiv.org/abs/2302.00646v1> | 100 小时家庭厨房音频、44 类声音（含 sizzling/boiling）；仍需数据驱动，环境噪声有歧义 | 音频可做旁证，不能单独把任何器具判 running |

### 归纳的 SOTA 判定原则

1. **单帧 RGB 不是温度计**：只输出离散状态 + 可见证据，不输出「温度/热度」；
2. **active 热证据分级**：明火/蓝焰/红热/沸腾/大量蒸汽/冒烟/明确亮灯才算
   active；静置锅具、剩菜、油膜反光、油花、锅底焦痕、旋钮标识、金属反光
   都不算；
3. **双证据干烧**：只有「锅在灶上且确实有 active 热证据」+ 空锅/焦糊迹象，
   才报干烧，且单帧 confidence 最高给中；
4. **presence 由状态机判断**：单帧没人不写「无人看管烹饪/热源离人」，由
   宽限窗口 + 持续热证据决定；
5. **时序要有 TTL 和清热**：新 active 证据 90s 内有效；明确 off 立即清热；
   中等证据需连续两帧确认；陈旧风险分不能靠慢衰减挂 10 分钟；
6. **当前硬件边界**：板端是 RGB + 麦克风 + 本地 YOLO/远端 VLM，无热成像 /
   电流 / 温度传感器，音频分类接口未接巡检。因此只能叫「视觉热态风险分」，
   不能宣称实测温度或热成像测温；完整 SOTA 方案需要热成像/电流传感/音频
   旁证 + 响应窗口 + 摄像头事件快照。

## 3. 已实施修复（工作区）

- `kitchen/perception.py`：`heat_evidence_level`（strong/medium/off/none）+
  否定词剔除；`evidence_supports_heat_state` 非空证据门控；热隐患
  `heat_hazard_needs_active_evidence`；`hazard_is_actionable` 拒绝无 active
  证据的热隐患；`fuse()` 输出 `heat_evidence`/`heat_strength`，无证据保持
  旧形状；
- `kitchen/vision.py`：提示词改为「只报可见证据，单帧不是温度计」；明确静置
  锅具/剩菜/油膜/油花/焦痕不算加热；干烧需 active 热证据 + 空锅迹象；不要
  仅因画面没人写无人看管；`_normalize_verdict` 对无热证据的 running/warm
  与热隐患做降级审计；
- `kitchen/state.py`：`HOT_EVIDENCE_TTL_SEC=90`、`HOT_CONFIRM_WINDOW_SEC=120`；
  `heat_evidence=off` 立即清热；`active` strong 立即生效、medium 需连续两帧；
  `hot_seen_ts` 超 TTL 自动过期；
- `kitchen/patrol.py`：状态机使用 `heat_evidence/heat_strength`；告警文案改
  「灶台仍热（视觉判断，非实测温度）」；`report["state"]` 标注
  `heat_is_measured: false`、`heat_basis: "visual"`；热隐患归属跨目标去重；
  无人看管/离人无明火等强证据时单帧只算 warn，不直接 danger；
- `kitchen/console.py`：模拟/离厨回复文案去掉「热度/温度」误导；
- 测试：`tests/test_state.py`、`tests/test_perception.py`、
  `tests/test_patrol_manual_phone.py` 新增 TTL/off 清热、medium 两帧确认、
  剩菜锅不判 running、干烧需 active 证据、锅具-only 不告警回归；
- 文档：`docs/PERCEPTION.md` 同步新口径。

## 4. 验证与限制

- 定向 + 全量单测见提交记录；`scripts/claims_lint.py` 必须 PASS。
- 真板旧版本仍可能继续报旧式告警；部署新代码后需用同一场景复测：
  - 静置锅具/剩菜（无明火/无蒸汽/无亮灯）→ 不告警、appliance=unknown/off；
  - 明确双灶 off → 立即清热；
  - 真实明火/沸腾 + 人离开超宽限 → 才有 warn/danger；
  - 告警中不再出现「灶台热度 0.95」。
- 未接热成像/电流传感/音频分类是本代硬件的诚实边界；后续若要达到 Stovyn
  Pro 级别，应补热成像或电流传感作为主热证据，RGB 做事件上下文与二次确认。
