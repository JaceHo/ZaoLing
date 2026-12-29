# VXO 审计报告 — 灶灵 ZaoLing 175.9s 竞赛投稿展示视频（32 拍微切版）

> Engine: `vxo-loss/1.2` · Platform: `competition` · L_VXO = **0.0782** · Grade: **healthy** (健康 / 可做增量优化)

## 0. 视频类型与优化模板

| 维度 | 结果 |
|---|---|
| 目的/变现分类 | 产品演示 / 教程 `product_demo` |
| 表现形式 | 混合形式 `mixed` |
| 时长带 / 平台角色 | 1–5 分钟：教程 / 测评 / 深度口播 |
| Topic（主题/对象） | 灶灵 ZaoLing 175.9s 竞赛投稿展示视频（32 拍微切版） `derived:title` |
| Idea（核心想法/角度） | 一个 Agent，帮你打理厨房。 `derived:video:s01a.script.vo` |
| 主蓝图（Main Blueprint） | `derived`（derived；explicit 最佳） |
| 处理确定性 | `medium`（显式 main_blueprint=high；项目上下文推导=medium；最佳匹配草案=low） |
| 项目上下文审计 | 379 处来源：video:s01a.script.vo；video:s01a.script.on_screen_text；video:s01a.script.captions；video:s01a.visual.description；video:s01a.visual.prompt |
| 视频任务（一件事） | 建立信任 / 成交（目标：explain） |
| 独立开发者适配 | recommended: 产品演示+录屏 / 口播+录屏 / 对比案例，真实、快、信任高 |
| 类型分类状态 | classified |

- **结构模板**：`hook → context → proof → proof → complication → payoff → cta` — 章节化：开头给结果/目录，每 15–30 秒一个信息峰值或小结论，中段给案例/步骤，结尾总结+一个动作。
- **形式规则**：按类型组合：口播 + 录屏 + 对比画面；一镜只讲一个意思。
- **类型要点**：
  - 真实功能、真实界面、真实录屏为主；AI 只做片头/转场/包装/配音，不冒充真实功能。
  - 先给结果，再回放 2–4 个关键步骤；一屏只演示一个动作。
  - 录屏放大关键区域/光标高亮，配屏幕文字写清动作与结果。
  - 产品蓝图/案例讲解：PPT 蓝图页只讲结构与机制（简化示意），必须切真实设备/用户场景和真实结果 proof；蓝图页不能替代真实界面证明。
  - 标清环境与版本（真机/模拟器、系统、版本号），每个数字给可核实证据。
- **表现形式要点**：
  - 按最接近的形式套用规则，保持每 3–5 秒一个视觉变化。
- **提示**：`mixed` 不是 `product_demo` 的常见组合，可按实际形式优化，但需确认是否混搭。

### 建议的 Main Blueprint 草案（自动审计/匹配生成，待用户确认）
- **Topic**：灶灵 ZaoLing 175.9s 竞赛投稿展示视频（32 拍微切版） `derived:title`
- **Idea**：一个 Agent，帮你打理厨房。 `derived:video:s01a.script.vo`
- **Promise**：灶灵用一个 Agent、3 个技能帮你打理厨房，真实 live 页面与证据链可复核
- **Objective**：建立信任 · **Key message**：一个 Agent，帮你打理厨房。
- **Must include**：一个 Agent，3 个技能，帮你打理厨房；3 技能总览 + 管理台 / 手机 capture / control / 真实食材；真板巡检屏实拍：同帧三目标全部 [OK]；真板警告（中）水渍 → 真飞书推送 → 板端确认在场 90s；食材池 + 真实冰箱/冻柜照片 + 163 道菜谱推荐 + 真板挂起/恢复；真板实拍先停一下挂起 / 回来继续恢复，计时 10:00→9:41
- **依据**：derived:title；derived:video:s01a.script.vo；video:s01a.script.vo；video:s01a.script.on_screen_text；video:s01a.script.captions；video:s01a.visual.description；video:s01a.visual.prompt；video:s01b.script.vo
- 确认后写回 `main_blueprint`（explicit 最佳，流程更确定）；未确认前不把草案当成用户意图。

## 0.5 蓝图审计（先看蓝图，再看分数；优化前必须先对齐）

| 蓝图模块 | 审计状态 | 现状证据 | 缺口 / 待对齐 |
|---|---|---|---|
| 视频类型（先判定） | ✅ ready | 产品演示 / 教程 / 混合形式 / 1–5 分钟：教程 / 测评 / 深度口播 | — |
| Main Blueprint（主蓝图：Topic + Idea） | 🟡 partial | source=derived · status=derived · certainty=medium · topic=灶灵 ZaoLing 175.9s 竞赛投稿展示视频（32 拍微切版） · idea=一个 Agen… | 未提供显式 main_blueprint；已审计项目上下文（derived:title / derived:video:s01a.script.vo）推导 T… |
| Timeline 时间线 | ✅ ready | 32 scenes · 175.90s · hook → context → context → proof → proof → proof → proof → proof → proof → proof → proo… | — |
| Audio 声音 | ✅ ready | modes=voice+music · BGM · ducking 32/32 · -14.1 LUFS · TP -1.3 dBTP | — |
| Scripts 脚本 | ✅ ready | VO 32/32 · 屏幕文字 32/32 · 字幕 32/32 | — |
| Scenes 文本 + Prompt | ✅ ready | text 32/32 · prompt 32/32 | — |
| Storyboard 分镜 | ✅ ready | 镜头 32/32 · 转场 32/32 · s01a:closeup → s01b:closeup → s02a:screen → s02b:screen → s03a:screen → s03b:screen → s… | — |
| Showcase 关键点 | ✅ ready | 8 个（显式）· s01_hook @0s 一个 Agent，3 个技能，帮你打理厨房；s02_overview @6s 3 技能总览 + 管理台 / 手机 capture / control / 真实食材；s03_p… | — |

- **Main Blueprint**：`derived` · topic=`灶灵 ZaoLing 175.9s 竞赛投稿展示视频（32 拍微切版）` · idea=`一个 Agent，帮你打理厨房。`（显式 `main_blueprint` 最佳）

## 0.8 SOTA 诊断快照（Topic/Idea · 前 5 秒/Peak–End · 素材健康）

| 诊断项 | 值 | 说明 |
|---|---|---|
| Idea / Topic 强度 | 0.768 | source=derived · topic=derived:title · idea=derived:video:s01a.script.vo |
| 前 5 秒 / ECR5 代理 | 0.900 | source=scene-attention-proxy · 早段留存越稳越能撑总观看深度 |
| Peak–End 得分 | 0.904 | peak=0.920 · end=0.880（强峰 + 强结尾） |
| 素材重复率 | 0.125 | 重复使用 4 次；未用素材 13；无素材场景 0 |
| 时长偏差 | 0.000 | |成片/计划时长 - 目标| / 目标（0 最好） |

## 1. 总览

| 项 | 值 |
|---|---:|
| L_VXO（含护栏，越低越好） | **0.0782** |
| L_raw（未加护栏） | 0.0782 |
| Gate | PASS |
| Grade | healthy — 健康 / 可做增量优化 |
| Coverage / Confidence | 0.9955 / high |
| Evidence grade / feature coverage | E1-measured / 1.0 |
| λ (top-down 权重) / β (tech 权重) | 0.5 / 0.15 |
| L_top（自上而下） | 0.054 (cov 1.0) |
| L_bottom（自下而上） | 0.1024 (scene 0.1204, tech 0.0, cov 0.991) |
| Guardrail penalty | 0.0 |

## 2. 自上而下（Top-down）：电影/故事整体

| 维度 | 得分 | Loss | 归一权重 | 加权贡献 | 证据/问题 |
|---|---:|---:|---:|---:|---|
| idea_strength | 0.768 | 0.232 | 0.119 | 0.028 | topic inferred from derived:title; confirm with user or add main_blueprint.topic; idea inferred from derived:video:s01a.script.vo; confirm with user |
| promise_clarity | 0.955 | 0.045 | 0.123 | 0.005 | — |
| hook_strength | 0.981 | 0.019 | 0.187 | 0.004 | — |
| story_arc | 1.000 | 0.000 | 0.132 | 0.000 | — |
| pacing_retention | 0.958 | 0.042 | 0.123 | 0.005 | — |
| proof_truth | 0.990 | 0.010 | 0.135 | 0.001 | — |
| cta_end | 0.858 | 0.142 | 0.069 | 0.010 | ending beat is 5.4s; trim to 2-3s |
| platform_fit | 1.000 | 0.000 | 0.075 | 0.000 | — |
| audio_design | 0.977 | 0.023 | 0.038 | 0.001 | — |

## 3. 自下而上（Bottom-up）：逐场景 + 技术交付

| Scene | Role | 时间 | 权重占比 | Loss | Coverage | 最差分项 |
|---|---|---|---:|---:|---:|---|
| s01a | hook | 0.00–2.80s | 0.02 | 0.054 | 1.000 | appeal 0.18 |
| s01b | context | 2.80–6.00s | 0.02 | 0.070 | 1.000 | appeal 0.22 |
| s02a | context | 6.00–10.40s | 0.03 | 0.111 | 1.000 | script_visual_alignment 0.33 |
| s02b | proof | 10.40–18.00s | 0.05 | 0.103 | 1.000 | appeal 0.30 |
| s03a | proof | 18.00–25.00s | 0.04 | 0.144 | 1.000 | script_visual_alignment 0.36 |
| s03b | proof | 25.00–28.40s | 0.02 | 0.157 | 1.000 | appeal 0.33 |
| s03c | proof | 28.40–33.00s | 0.03 | 0.169 | 1.000 | script_visual_alignment 0.31 |
| s04a | proof | 33.00–37.10s | 0.03 | 0.108 | 1.000 | script_visual_alignment 0.29 |
| s04b | proof | 37.10–41.90s | 0.03 | 0.129 | 1.000 | appeal 0.35 |
| s04c | proof | 41.90–46.00s | 0.03 | 0.123 | 1.000 | appeal 0.31 |
| s05a | proof | 46.00–49.10s | 0.02 | 0.148 | 1.000 | script_visual_alignment 0.60 |
| s05b | proof | 49.10–54.70s | 0.03 | 0.130 | 1.000 | script_visual_alignment 0.48 |
| s05c | proof | 54.70–61.00s | 0.03 | 0.112 | 1.000 | appeal 0.25 |
| s05d | proof | 61.00–68.40s | 0.04 | 0.123 | 1.000 | script_visual_alignment 0.25 |
| s06a | proof | 68.40–75.70s | 0.04 | 0.093 | 1.000 | appeal 0.25 |
| s06b | proof | 75.70–83.40s | 0.05 | 0.133 | 1.000 | script_visual_alignment 0.46 |
| s07a | proof | 83.40–91.40s | 0.04 | 0.123 | 1.000 | script_visual_alignment 0.41 |
| s07b | complication | 91.40–99.40s | 0.04 | 0.144 | 1.000 | resource_fit 0.30 |
| s07c | payoff | 99.40–107.40s | 0.04 | 0.146 | 1.000 | resource_fit 0.30 |
| s08a | proof | 107.40–112.60s | 0.03 | 0.129 | 1.000 | appeal 0.30 |
| s08b | proof | 112.60–119.90s | 0.04 | 0.112 | 1.000 | appeal 0.30 |
| s08c | proof | 119.90–123.40s | 0.02 | 0.129 | 1.000 | script_visual_alignment 0.44 |
| s09a | proof | 123.40–130.10s | 0.04 | 0.090 | 1.000 | appeal 0.27 |
| s09b | proof | 130.10–132.60s | 0.01 | 0.137 | 1.000 | script_visual_alignment 0.40 |
| s09c | proof | 132.60–137.10s | 0.02 | 0.097 | 1.000 | appeal 0.31 |
| s09d | proof | 137.10–140.90s | 0.02 | 0.100 | 1.000 | appeal 0.31 |
| s10a | payoff | 140.90–148.40s | 0.05 | 0.132 | 1.000 | script_visual_alignment 0.49 |
| s10b | payoff | 148.40–152.90s | 0.03 | 0.088 | 1.000 | appeal 0.30 |
| s11a | proof | 152.90–159.80s | 0.04 | 0.170 | 1.000 | script_visual_alignment 0.47 |
| s11b | proof | 159.80–166.90s | 0.04 | 0.130 | 1.000 | appeal 0.35 |
| s12a | payoff | 166.90–170.50s | 0.02 | 0.088 | 1.000 | appeal 0.19 |
| s12b | cta | 170.50–175.90s | 0.03 | 0.080 | 1.000 | appeal 0.21 |

**场景分项聚合**

| 分项 | Loss | 归一权重 | 贡献 |
|---|---:|---:|---:|
| clarity | 0.009 | 0.164 | 0.001 |
| appeal | 0.037 | 0.142 | 0.005 |
| resource_fit | 0.012 | 0.164 | 0.002 |
| audio_sync | 0.004 | 0.125 | 0.001 |
| continuity | 0.002 | 0.089 | 0.000 |
| retention_risk | 0.029 | 0.125 | 0.004 |
| credibility | 0.006 | 0.102 | 0.001 |
| script_visual_alignment | 0.021 | 0.089 | 0.002 |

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
| P2 | top_down | — | idea_strength | idea_strength loss 0.23 (weighted contribution 0.028) | 先定 Topic（主题/对象）与唯一 Idea（核心想法/角度），再写脚本；补显式 main_blueprint（topic / idea / one_line_promise / audience / must_include / proof_points），一个视频只讲一个想法。 | idea_strength loss 降到 ≤0.20 或写清不适用原因 |

## 5. 下一步（优化闭环）

1. 先修 P0 与 P1 中加权贡献最大的 1–3 项；不要同时改所有维度。
2. 用 `vxo_optimize.py` 生成重排 timeline / storyboard，按 `storyboard.md` 重剪或重拍缺口镜头。
3. 重渲染后重新跑 `vxo_ingest.py`（补齐真实 ffprobe/loudness/黑帧/静音/字幕测量）→ `vxo_loss.py`，确认 L_VXO 下降且 gate 通过。
4. 发布后接入真实留存数据（3s / 25% / 50% / 完播 / 互动），回填 `evaluation.predicted_retention` 或真实 curve 校准权重与门限。

---
*VXO-Loss 是决策辅助与版式/故事验收工具，不预测精确播放量或转化率。没有真实留存/行为数据时，retention 分数只是证据代理。*
