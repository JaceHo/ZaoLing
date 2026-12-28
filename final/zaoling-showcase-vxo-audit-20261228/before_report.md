# VXO 审计报告 — 灶灵 ZaoLing 160.5s 竞赛投稿展示视频（3 技能厨房 Agent 版）

> Engine: `vxo-loss/1.0` · Platform: `competition` · L_VXO = **0.1254** · Grade: **healthy** (健康 / 可做增量优化)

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
| Timeline 时间线 | ✅ ready | 12 scenes · 160.50s · hook → context → proof → proof → proof → proof → proof → proof → proof → payoff → proof… | — |
| Audio 声音 | ✅ ready | modes=voice+music · BGM · ducking 12/12 · -14.9 LUFS · TP -1.5 dBTP | — |
| Scripts 脚本 | ✅ ready | VO 12/12 · 屏幕文字 12/12 · 字幕 12/12 | — |
| Scenes 文本 + Prompt | ✅ ready | text 12/12 · prompt 12/12 | — |
| Storyboard 分镜 | ✅ ready | 镜头 12/12 · 转场 12/12 · s01_hook:closeup → s02_overview:screen → s03_patrol_auto:screen → s04_patrol_manual:scr… | — |
| Showcase 关键点 | ✅ ready | 8 个（显式）· s01_hook @0s 一个 Agent，3 个技能，帮你打理厨房；s02_overview @6s 3 技能总览 + 管理台 / 手机 capture / control / 真实食材 4 个 l… | — |

## 1. 总览

| 项 | 值 |
|---|---:|
| L_VXO（含护栏，越低越好） | **0.1254** |
| L_raw（未加护栏） | 0.1254 |
| Gate | PASS |
| Grade | healthy — 健康 / 可做增量优化 |
| Coverage / Confidence | 0.9955 / high |
| Evidence grade / feature coverage | E1-measured / 1.0 |
| λ (top-down 权重) / β (tech 权重) | 0.5 / 0.15 |
| L_top（自上而下） | 0.1062 (cov 1.0) |
| L_bottom（自下而上） | 0.1447 (scene 0.1702, tech 0.0, cov 0.991) |
| Guardrail penalty | 0.0 |

## 2. 自上而下（Top-down）：电影/故事整体

| 维度 | 得分 | Loss | 归一权重 | 加权贡献 | 证据/问题 |
|---|---:|---:|---:|---:|---|
| promise_clarity | 0.955 | 0.045 | 0.141 | 0.006 | — |
| hook_strength | 0.859 | 0.141 | 0.207 | 0.029 | first scene is 6.0s; hook must land inside 3s |
| story_arc | 1.000 | 0.000 | 0.141 | 0.000 | — |
| pacing_retention | 0.604 | 0.396 | 0.141 | 0.056 | 11 scene(s) exceed 8s; likely retention risk |
| proof_truth | 0.985 | 0.015 | 0.147 | 0.002 | — |
| cta_end | 0.858 | 0.142 | 0.079 | 0.011 | ending beat is 9.0s; trim to 2-3s |
| platform_fit | 1.000 | 0.000 | 0.094 | 0.000 | — |
| audio_design | 0.979 | 0.021 | 0.047 | 0.001 | — |

## 3. 自下而上（Bottom-up）：逐场景 + 技术交付

| Scene | Role | 时间 | 权重占比 | Loss | Coverage | 最差分项 |
|---|---|---|---:|---:|---:|---|
| s01_hook | hook | 0.00–6.00s | 0.04 | 0.116 | 1.000 | retention_risk 0.35 |
| s02_overview | context | 6.00–18.00s | 0.08 | 0.159 | 1.000 | retention_risk 0.48 |
| s03_patrol_auto | proof | 18.00–33.00s | 0.10 | 0.166 | 1.000 | retention_risk 0.45 |
| s04_patrol_manual | proof | 33.00–46.00s | 0.09 | 0.166 | 1.000 | retention_risk 0.50 |
| s05_patrol_loop | proof | 46.00–61.00s | 0.09 | 0.167 | 1.000 | retention_risk 0.50 |
| s06_cook_pool | proof | 61.00–76.00s | 0.10 | 0.143 | 1.000 | retention_risk 0.42 |
| s07_cook_teach | proof | 76.00–92.00s | 0.09 | 0.182 | 1.000 | retention_risk 0.55 |
| s08_cook_home | proof | 92.00–108.00s | 0.09 | 0.208 | 1.000 | retention_risk 0.58 |
| s09_voice | proof | 108.00–125.50s | 0.10 | 0.167 | 1.000 | retention_risk 0.48 |
| s10_evidence | payoff | 125.50–137.50s | 0.08 | 0.172 | 1.000 | retention_risk 0.50 |
| s11_arch | proof | 137.50–151.50s | 0.08 | 0.220 | 1.000 | retention_risk 0.60 |
| s12_outro | cta | 151.50–160.50s | 0.06 | 0.148 | 1.000 | appeal 0.36 |

**场景分项聚合**

| 分项 | Loss | 归一权重 | 贡献 |
|---|---:|---:|---:|
| clarity | 0.032 | 0.180 | 0.006 |
| appeal | 0.058 | 0.156 | 0.009 |
| resource_fit | 0.001 | 0.180 | 0.000 |
| audio_sync | 0.004 | 0.137 | 0.001 |
| continuity | 0.000 | 0.098 | 0.000 |
| retention_risk | 0.066 | 0.137 | 0.009 |
| credibility | 0.011 | 0.112 | 0.001 |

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

| 优先级 | 范围 | Scene | 维度 | 问题 | 动作 | 验收 |
|---|---|---|---|---|---|---|
| P1 | top_down | — | pacing_retention | pacing_retention loss 0.40 (weighted contribution 0.056) | 按语音时长（不是字数）定场景时长；前 5 秒每 1.2–2.5 秒给一次新信息，删除 >8 秒无新信息的段落，确保总时长贴近目标。 | pacing_retention loss 降到 ≤0.20 或写清不适用原因 |
| P1 | scene | s08_cook_home | clarity | beat s08_cook_home on-screen text is long (31 units) | 一个场景只讲一个意思；屏幕文字缩短到 3–8 个词/≤20 个中文字，旁白按每秒不超过 ~5 个中文字写。 | 该场景的对应 loss 分项降到 ≤0.2 或明确记录不适用 |
| P1 | scene | s08_cook_home | retention_risk | beat s08_cook_home has high retention risk | 这一场有掉线风险：缩短到 1.5–4 秒、换新画面或删掉解释性铺垫；用结果/冲突/证据重新抓住注意力。 | 该场景的对应 loss 分项降到 ≤0.2 或明确记录不适用 |
| P1 | scene | s11_arch | clarity | beat s11_arch on-screen text is long (30 units) | 一个场景只讲一个意思；屏幕文字缩短到 3–8 个词/≤20 个中文字，旁白按每秒不超过 ~5 个中文字写。 | 该场景的对应 loss 分项降到 ≤0.2 或明确记录不适用 |
| P1 | scene | s11_arch | retention_risk | beat s11_arch has high retention risk | 这一场有掉线风险：缩短到 1.5–4 秒、换新画面或删掉解释性铺垫；用结果/冲突/证据重新抓住注意力。 | 该场景的对应 loss 分项降到 ≤0.2 或明确记录不适用 |

## 5. 下一步（优化闭环）

1. 先修 P0 与 P1 中加权贡献最大的 1–3 项；不要同时改所有维度。
2. 用 `vxo_optimize.py` 生成重排 timeline / storyboard，按 `storyboard.md` 重剪或重拍缺口镜头。
3. 重渲染后重新跑 `vxo_ingest.py`（补齐真实 ffprobe/loudness/黑帧/静音/字幕测量）→ `vxo_loss.py`，确认 L_VXO 下降且 gate 通过。
4. 发布后接入真实留存数据（3s / 25% / 50% / 完播 / 互动），回填 `evaluation.predicted_retention` 或真实 curve 校准权重与门限。

---
*VXO-Loss 是决策辅助与版式/故事验收工具，不预测精确播放量或转化率。没有真实留存/行为数据时，retention 分数只是证据代理。*
