# VXO 审计报告 — 灶灵 ZaoLing 160.5s 竞赛投稿展示视频（3 技能厨房 Agent 版）

> Engine: `vxo-loss/1.0` · Platform: `competition` · L_VXO = **0.0757** · Grade: **healthy** (健康 / 可做增量优化)

## 0. 视频类型与优化模板

| 维度 | 结果 |
|---|---|
| 目的/变现分类 | 产品演示 / 教程 `product_demo` |
| 表现形式 | 混合形式 `mixed` |
| 时长带 / 平台角色 | 1–5 分钟：教程 / 测评 / 深度口播 |
| 视频任务（一件事） | 建立信任 / 成交（目标：explain） |
| 独立开发者适配 | recommended: 产品演示+录屏 / 口播+录屏 / 对比案例，真实、快、信任高 |
| 类型分类状态 | classified |

- **结构模板**：`hook → context → proof → proof → complication → payoff → cta` — 章节化：开头给结果/目录，每 15–30 秒一个信息峰值或小结论，中段给案例/步骤，结尾总结+一个动作。
- **形式规则**：按类型组合：口播 + 录屏 + 对比画面；一镜只讲一个意思。
- **类型要点**：
  - 真实功能、真实界面、真实录屏为主；AI 只做片头/转场/包装/配音，不冒充真实功能。
  - 先给结果，再回放 2–4 个关键步骤；一屏只演示一个动作。
  - 录屏放大关键区域/光标高亮，配屏幕文字写清动作与结果。
  - 标清环境与版本（真机/模拟器、系统、版本号），每个数字给可核实证据。
- **表现形式要点**：
  - 按最接近的形式套用规则，保持每 3–5 秒一个视觉变化。
- **提示**：`mixed` 不是 `product_demo` 的常见组合，可按实际形式优化，但需确认是否混搭。

## 0.5 蓝图审计（先看蓝图，再看分数；优化前必须先对齐）

| 蓝图模块 | 审计状态 | 现状证据 | 缺口 / 待对齐 |
|---|---|---|---|
| 视频类型（先判定） | ✅ ready | 产品演示 / 教程 / 混合形式 / 1–5 分钟：教程 / 测评 / 深度口播 | — |
| Timeline 时间线 | ✅ ready | 30 scenes · 160.50s · hook → context → context → proof → proof → proof → proof → proof → proof → proof → proo… | — |
| Audio 声音 | ✅ ready | modes=voice+music · BGM · ducking 30/30 · -14.9 LUFS · TP -1.5 dBTP | — |
| Scripts 脚本 | ✅ ready | VO 30/30 · 屏幕文字 30/30 · 字幕 30/30 | — |
| Scenes 文本 + Prompt | ✅ ready | text 30/30 · prompt 30/30 | — |
| Storyboard 分镜 | ✅ ready | 镜头 30/30 · 转场 30/30 · s01a:closeup → s01b:closeup → s02a:screen → s02b:screen → s03a:screen → s03b:screen → s… | — |
| Showcase 关键点 | ✅ ready | 8 个（显式）· s01_hook @0s 一个 Agent，3 个技能，帮你打理厨房；s02_overview @6s 3 技能总览 + 管理台 / 手机 capture / control / 真实食材 4 个 l… | — |

## 1. 总览

| 项 | 值 |
|---|---:|
| L_VXO（含护栏，越低越好） | **0.0757** |
| L_raw（未加护栏） | 0.0757 |
| Gate | PASS |
| Grade | healthy — 健康 / 可做增量优化 |
| Coverage / Confidence | 0.9955 / high |
| Evidence grade / feature coverage | E1-measured / 1.0 |
| λ (top-down 权重) / β (tech 权重) | 0.5 / 0.15 |
| L_top（自上而下） | 0.0529 (cov 1.0) |
| L_bottom（自下而上） | 0.0984 (scene 0.1158, tech 0.0, cov 0.991) |
| Guardrail penalty | 0.0 |

## 2. 自上而下（Top-down）：电影/故事整体

| 维度 | 得分 | Loss | 归一权重 | 加权贡献 | 证据/问题 |
|---|---:|---:|---:|---:|---|
| promise_clarity | 0.955 | 0.045 | 0.141 | 0.006 | — |
| hook_strength | 0.924 | 0.076 | 0.207 | 0.016 | — |
| story_arc | 1.000 | 0.000 | 0.141 | 0.000 | — |
| pacing_retention | 0.881 | 0.119 | 0.141 | 0.017 | — |
| proof_truth | 0.989 | 0.011 | 0.147 | 0.002 | — |
| cta_end | 0.858 | 0.142 | 0.079 | 0.011 | ending beat is 5.4s; trim to 2-3s |
| platform_fit | 1.000 | 0.000 | 0.094 | 0.000 | — |
| audio_design | 0.978 | 0.022 | 0.047 | 0.001 | — |

## 3. 自下而上（Bottom-up）：逐场景 + 技术交付

| Scene | Role | 时间 | 权重占比 | Loss | Coverage | 最差分项 |
|---|---|---|---:|---:|---:|---|
| s01a | hook | 0.00–3.40s | 0.02 | 0.079 | 1.000 | retention_risk 0.22 |
| s01b | context | 3.40–6.00s | 0.02 | 0.095 | 1.000 | retention_risk 0.26 |
| s02a | context | 6.00–10.40s | 0.03 | 0.112 | 1.000 | retention_risk 0.32 |
| s02b | proof | 10.40–18.00s | 0.05 | 0.096 | 1.000 | retention_risk 0.28 |
| s03a | proof | 18.00–24.30s | 0.04 | 0.117 | 1.000 | appeal 0.31 |
| s03b | proof | 24.30–27.40s | 0.02 | 0.124 | 1.000 | appeal 0.35 |
| s03c | proof | 27.40–33.00s | 0.04 | 0.117 | 1.000 | appeal 0.33 |
| s04a | proof | 33.00–37.10s | 0.03 | 0.104 | 1.000 | appeal 0.31 |
| s04b | proof | 37.10–41.90s | 0.03 | 0.108 | 1.000 | appeal 0.32 |
| s04c | proof | 41.90–46.00s | 0.03 | 0.127 | 1.000 | appeal 0.34 |
| s05a | proof | 46.00–49.10s | 0.02 | 0.109 | 1.000 | retention_risk 0.30 |
| s05b | proof | 49.10–54.70s | 0.03 | 0.094 | 1.000 | retention_risk 0.26 |
| s05c | proof | 54.70–61.00s | 0.04 | 0.120 | 1.000 | appeal 0.35 |
| s06a | proof | 61.00–68.30s | 0.05 | 0.103 | 1.000 | retention_risk 0.30 |
| s06b | proof | 68.30–76.00s | 0.05 | 0.092 | 1.000 | retention_risk 0.26 |
| s07a | proof | 76.00–84.00s | 0.05 | 0.123 | 1.000 | retention_risk 0.34 |
| s07b | complication | 84.00–92.00s | 0.05 | 0.125 | 1.000 | retention_risk 0.34 |
| s08a | proof | 92.00–97.20s | 0.03 | 0.138 | 1.000 | appeal 0.37 |
| s08b | proof | 97.20–104.50s | 0.04 | 0.138 | 1.000 | appeal 0.38 |
| s08c | proof | 104.50–108.00s | 0.02 | 0.145 | 1.000 | appeal 0.41 |
| s09a | proof | 108.00–114.70s | 0.04 | 0.113 | 1.000 | appeal 0.31 |
| s09b | proof | 114.70–117.20s | 0.01 | 0.120 | 1.000 | appeal 0.35 |
| s09c | proof | 117.20–121.70s | 0.03 | 0.116 | 1.000 | appeal 0.36 |
| s09d | proof | 121.70–125.50s | 0.02 | 0.107 | 1.000 | appeal 0.35 |
| s10a | payoff | 125.50–133.00s | 0.05 | 0.111 | 1.000 | appeal 0.35 |
| s10b | payoff | 133.00–137.50s | 0.03 | 0.119 | 1.000 | appeal 0.38 |
| s11a | proof | 137.50–144.40s | 0.04 | 0.147 | 1.000 | appeal 0.38 |
| s11b | proof | 144.40–151.50s | 0.04 | 0.147 | 1.000 | appeal 0.39 |
| s12a | payoff | 151.50–155.10s | 0.02 | 0.120 | 1.000 | appeal 0.25 |
| s12b | cta | 155.10–160.50s | 0.04 | 0.107 | 1.000 | appeal 0.27 |

**场景分项聚合**

| 分项 | Loss | 归一权重 | 贡献 |
|---|---:|---:|---:|
| clarity | 0.012 | 0.180 | 0.002 |
| appeal | 0.050 | 0.156 | 0.008 |
| resource_fit | 0.001 | 0.180 | 0.000 |
| audio_sync | 0.004 | 0.137 | 0.001 |
| continuity | 0.001 | 0.098 | 0.000 |
| retention_risk | 0.041 | 0.137 | 0.006 |
| credibility | 0.008 | 0.112 | 0.001 |

### 技术交付 QA

Tech loss: **0.0** · coverage: 0.94

| 检查项 | 得分 | Loss | 贡献 | 细节 |
|---|---:|---:|---:|---|
| resolution | 1.000 | 0.000 | 0.000 | — |
| fps | 1.000 | 0.000 | 0.000 | — |
| codecs | 1.000 | 0.000 | 0.000 | — |
| duration | 1.000 | 0.000 | 0.000 | — |
| loudness | 1.000 | 0.000 | 0.000 | — |
| true_peak | 1.000 | 0.000 | 0.000 | — |
| black_frames | 1.000 | 0.000 | 0.000 | — |
| silence | 1.000 | 0.000 | 0.000 | — |
| captions | 1.000 | 0.000 | 0.000 | — |
| av_sync | — | — | — | — |

## 4. 修复队列（按优先级）

无明显待修项（或证据不足无法定位）。

## 5. 下一步（优化闭环）

1. 先修 P0 与 P1 中加权贡献最大的 1–3 项；不要同时改所有维度。
2. 用 `vxo_optimize.py` 生成重排 timeline / storyboard，按 `storyboard.md` 重剪或重拍缺口镜头。
3. 重渲染后重新跑 `vxo_ingest.py`（补齐真实 ffprobe/loudness/黑帧/静音/字幕测量）→ `vxo_loss.py`，确认 L_VXO 下降且 gate 通过。
4. 发布后接入真实留存数据（3s / 25% / 50% / 完播 / 互动），回填 `evaluation.predicted_retention` 或真实 curve 校准权重与门限。

---
*VXO-Loss 是决策辅助与版式/故事验收工具，不预测精确播放量或转化率。没有真实留存/行为数据时，retention 分数只是证据代理。*
