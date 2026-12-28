# 灶灵 ZaoLing 160.5s 竞赛投稿展示视频 — VXO 优化故事板（手动微切计划）

> 状态：**After 是计划蓝图，不是已渲染成片**。当前成片仍是 `video/zaoling_showcase_hybrid_draft_20261228.mp4`；30 个 micro-beat 的 features 是计划预测值，需重剪/重渲后重新 `vxo ingest + loss` 实测复核。

## 0.1 策略一句话

保持 160.5s 与 12 场原始边界不变，把每场按旁白子句微切成 30 个 ≤8s 的 micro-beat；首 3.4s 先给「一个 Agent，帮你打理厨房」身份钩子；屏幕字全部压到 ≤20 units；每个 micro-beat 设计一个明确的视觉高亮/放大/切换，避免长镜头视觉停滞；保留巡检→烹饪→语音→证据→架构主线，以及 05/07/09 的 MOTION MIMIC 标注与全部诚实边界。

## 0.2 蓝图前后对照表


| 蓝图模块 | 优化前（现状） | 优化后（计划） | 变化 / 待对齐 |
|---|---|---|---|
| 视频类型（先判定） | 产品演示 / 教程 / 混合形式 / 1–5 分钟：教程 / 测评 / 深度口播（status=classified） | 产品演示 / 教程 / 混合形式 / 1–5 分钟：教程 / 测评 / 深度口播（status=classified） | 类型保持一致；套用同类型模板 |
| Timeline 时间线 | 12 scenes · 160.50s · 1920x1080@24fps · hook → context → proof → proof → proof → proof → proof → proof → proof → p… | 30 scenes · 160.50s · 1920x1080@24fps · hook → context → context → proof → proof → proof → proof → proof → proof →… | scenes 12→30（+18）· 时长 160.50→160.50s（+0.00s） |
| Audio 声音 | modes=voice+music · BGM=yes · ducking 12/12 · -14.9 LUFS | modes=voice+music · BGM=yes · ducking 30/30 · -14.9 LUFS | modes voice+music→voice+music · ducking 12→30 · BGM yes→yes |
| Scripts 脚本 | VO 12/12 · 屏幕文字 12/12 · 字幕 12/12 | VO 30/30 · 屏幕文字 30/30 · 字幕 30/30 | VO 12→30/30 · 屏幕文字 12→30/30 · 字幕 12→30/30 |
| Scenes 文本 + Prompt | text 12/12 · prompt 12/12 | text 30/30 · prompt 30/30 | text 12→30/30 · prompt 12→30/30 |
| Storyboard 分镜 | 12 镜 · s01_hook:closeup → s02_overview:screen → s03_patrol_auto:screen → s04_patrol_manual:screen → s05_patrol_loo… | 30 镜 · s01a:closeup → s01b:closeup → s02a:screen → s02b:screen → s03a:screen → s03b:screen → s03c:screen → s04a:sc… | 分镜 12→30 · 镜头/转场/资源按 timeline 重排 |
| Showcase 关键点 | 8 个（explicit） · s01_hook@0s 一个 Agent，3 个技能，帮你打理厨房；s02_overview@6s 3 技能总览 + 管理台 / 手机 capture / control / 真实食材 4 个 l… | 8 个（explicit） · s01_hook@0s 一个 Agent，3 个技能，帮你打理厨房；s02_overview@6s 3 技能总览 + 管理台 / 手机 capture / control / 真实食材 4 个 l… | 8→8 个 · source explicit→explicit |

## 优化后蓝图审计（缺口）

| 蓝图模块 | 审计状态 | 现状证据 | 缺口 / 待对齐 |
|---|---|---|---|
| 视频类型（先判定） | ✅ ready | 产品演示 / 教程 / 混合形式 / 1–5 分钟：教程 / 测评 / 深度口播 | — |
| Timeline 时间线 | ✅ ready | 30 scenes · 160.50s · hook → context → context → proof → proof → proof → proof → proof → proof → proof → proo… | — |
| Audio 声音 | ✅ ready | modes=voice+music · BGM · ducking 30/30 · -14.9 LUFS · TP -1.5 dBTP | — |
| Scripts 脚本 | ✅ ready | VO 30/30 · 屏幕文字 30/30 · 字幕 30/30 | — |
| Scenes 文本 + Prompt | ✅ ready | text 30/30 · prompt 30/30 | — |
| Storyboard 分镜 | ✅ ready | 镜头 30/30 · 转场 30/30 · s01a:closeup → s01b:closeup → s02a:screen → s02b:screen → s03a:screen → s03b:screen → s… | — |
| Showcase 关键点 | ✅ ready | 8 个（显式）· s01_hook @0s 一个 Agent，3 个技能，帮你打理厨房；s02_overview @6s 3 技能总览 + 管理台 / 手机 capture / control / 真实食材 4 个 l… | — |

## 待用户判断 / 对齐

- [ ] 时间线已重排：scenes 12→30，时长 160.5→160.5s；请确认叙事顺序与镜头增减是否接受。

## Showcase 关键点（After 计划）

- **s01_hook @ 0s** · 一个 Agent，3 个技能，帮你打理厨房（explicit）
- **s02_overview @ 6s** · 3 技能总览 + 管理台 / 手机 capture / control / 真实食材 4 个 live 缩略图（explicit）
- **s03_patrol_auto @ 18s** · live 管理台远程控制 Tab + 同帧三目标卡（explicit）
- **s04_patrol_manual @ 33s** · 手机 /capture 多图补拍 + 巡检补拍/补充食材隔离 + 真实食材缩略图 + /control（explicit）
- **s06_cook_pool @ 61s** · 食材池 + 2×2 真实冰箱/冻柜照片 + 163 道菜谱推荐（explicit）
- **s09_voice @ 108s** · 带上下文自由问答 + 边界说明（explicit）
- **s10_evidence @ 125.5s** · live 管理台记录与报告 + SHA-256 链 + 5 条不一致复核（explicit）
- **s12_outro @ 151.5s** · 唯一 CTA：开源仓库 github.com/JaceHo/ZaoLing（explicit）


## 0.3 VXO-Loss 前后对照（After 为 plan-only 预测）

| 指标 | Before（现成片实测/评审） | After（手动计划预测） | 变化 |
|---|---:|---:|---:|
| L_VXO | 0.1254 | 0.0757 | -0.0497 |
| L_top | 0.1062 | 0.0529 | -0.0533 |
| L_bottom | 0.1447 | 0.0984 | -0.0463 |
| gate | PASS | PASS | — |
| coverage / 证据等级 | 0.9955 / E1-measured | 0.9955 / E1-measured | 未变（计划项沿用既有证据与 feature 预测） |

| 维度 loss | Before | After（计划） | 变化 |
|---|---:|---:|---:|
| Promise 清晰度 | 0.045 | 0.045 | +0.000 |
| Hook 强度 | 0.141 | 0.076 | -0.065 |
| 故事结构 | 0.000 | 0.000 | +0.000 |
| 节奏/留存 | 0.396 | 0.119 | -0.277 |
| 证明/真实性 | 0.015 | 0.011 | -0.004 |
| CTA 收尾 | 0.142 | 0.142 | +0.000 |
| 平台适配 | 0.000 | 0.000 | +0.000 |

> 自动 `vxo optimize` 产出的 67s/12 场方案已拒绝：未拆 VO 导致旁白截断，L_VXO 从 0.1254 恶化到 0.1399；保留在 `.vxo/optimize/optimized_manifest.auto_rejected.json` 仅作反例。

## 1. 优化后时间线（30 micro-beats，总长 160.5s）

| # | Beat | 时间 | 时长 | Role | 原场 | 旁白 VO | 屏幕字 | 镜头 · 资源 | 画面/改写 prompt |
|---:|---|---|---:|---|---|---|---|---|---|
| 1 | s01a | 0.0–3.4 | 3.4s | hook | s01_hook | 灶灵：一个帮你打理厨房的 Agent。 | 一个 Agent，帮你打理厨房 | closeup · r_kitchen | 真实厨房静帧右栏、左栏大标题「一个 Agent，帮你打理厨房」；首帧直接给身份，不做 logo 开场。 |
| 2 | s01b | 3.4–6.0 | 2.6s | context | s01_hook | 巡检、烹饪、语音，3 个技能。 | 3 个技能：巡检 · 烹饪 · 语音 | closeup · r_kitchen_skills | 3 个技能徽章在 0.5s 内依次弹出（巡检/烹饪/语音），保持真实厨房背景。 |
| 3 | s02a | 6.0–10.4 | 4.4s | context | s02_overview | 巡检看安全，烹饪管一餐，语音随时问； | 3 个技能，共用一块板 | screen · r_kitchen_overview | 左栏真实厨房/真板画面；右栏 3 技能卡逐项高亮，只强调「共用一块板」。 |
| 4 | s02b | 10.4–18.0 | 7.6s | proof | s02_overview | 管理台、远程控制、手机补图和真实食材照片，都串在同一条链路上。 | 管理台 / capture / control / 真实食材 | screen · r_admin_home_thumb,r_capture_wide,r_control_wide_ctx,r_food_mosaic | 4 个 live 缩略图从底部依次放大（管理台、/capture、/control、真实食材），虚线链路连起来；均为真实 live 截图/照片。 |
| 5 | s03a | 18.0–24.3 | 6.3s | proof | s03_patrol_auto | 自动巡检只看当前视野：同一帧看灶台、水槽、人在不在。 | 自动巡检：只看当前视野 | screen · r_admin_remote | 左侧 live 管理台远程控制 Tab 放大到板端画面；右侧同帧三目标卡（灶台/水槽/人在）依次点亮。 |
| 6 | s03b | 24.3–27.4 | 3.1s | proof | s03_patrol_auto | 模型给判断，状态机做决定； | 模型判断 → 状态机决策 | screen · r_admin_remote_targets | 镜头推到右侧流程条：MiniCPM 结构化判断 → 确定性状态机；不换假界面。 |
| 7 | s03c | 27.4–33.0 | 5.6s | proof | s03_patrol_auto | 看不清就报 unknown，不假报 safe。 | 看不清 → unknown，不假报 safe | screen · r_admin_remote_unknown | 底部弹出 unknown 边界提示 + 低光休眠说明；保持 live 截图，不伪造结果。 |
| 8 | s04a | 33.0–37.1 | 4.1s | proof | s04_patrol_manual | 看不到或想补多个位置，就点手动巡检： | 手机多图补拍：一次传多张 | screen · r_capture_mobile | 左侧 live 手机 /capture 放大到「＋ 一次选多张」；右侧标题给关键词。 |
| 9 | s04b | 37.1–41.9 | 4.8s | proof | s04_patrol_manual | 手机一次传多张灶台、水槽，合并成一份报告； | 逐张分析 → 合并 1 份报告 | screen · r_capture_mobile_multi,r_capture_list | 动画：灶台 A → 灶台 B → 水槽三张缩略图飞入 → 合并成 1 份报告；底部保留 live 已收记录真实食材缩略图。 |
| 10 | s04c | 41.9–46.0 | 4.1s | proof | s04_patrol_manual | 补图页把巡检补拍和补充食材严格分开。 | 巡检补拍 / 补充食材：场景隔离 | screen · r_capture_list,r_control_wide | 右侧两行并列「巡检补拍→巡检报告」「补充食材→食材本」；右下 live /control 小窗显示远程查看/控制。 |
| 11 | s05a | 46.0–49.1 | 3.1s | proof | s05_patrol_loop | 离开厨房、灶有余温且无人， | away + 灶热 + 无人 | closeup · r_board_screen | 左侧 live 板端 640×480 屏幕；右侧三条件逐个亮起。 |
| 12 | s05b | 49.1–54.7 | 5.6s | proof | s05_patrol_loop | 十五秒后升级 danger：红条、喊话、推送； | 15s → danger：红条/喊话/推送 | closeup · r_board_screen_alert | 倒计时 15s → 屏幕红条、语音喊话、手机推送三端依次点亮；保留 live 板端告警屏，标注示意补位。 |
| 13 | s05c | 54.7–61.0 | 6.3s | proof | s05_patrol_loop | 误报在设备旁说「我在这里」降级，手机远程确认未上线。 | 设备旁确认；手机远程确认未上线 | closeup · r_board_screen_confirm | 镜头推到板端确认按钮「我在这里」；底部明确标注 MOTION MIMIC 与手机远程确认未上线。 |
| 14 | s06a | 61.0–68.3 | 7.3s | proof | s06_cook_pool | 烹饪不是甩菜谱：拍台面、手机补图、随口说，三源汇成一个食材池； | 三源汇池：台面 / 补图 / 随口说 | screen · r_console_pool | 左侧 live 管理台食材池核对页；三源标签（拍台面/手机补图/随口说）逐个飞入同一个池子。 |
| 15 | s06b | 68.3–76.0 | 7.7s | proof | s06_cook_pool | 先核对家里有什么，再从 163 道本地真实菜谱里推荐，缺什么明说。 | 先核对 → 163 道本地菜谱推荐 | screen · r_console_recommend,r_food_cabbage,r_food_eggs,r_food_meat,r_food_freezer | 左侧 live 推荐截图；右下 2×2 真实食材照片依次高亮，出现「16 样现有食材 → 推荐 3/4 玉米炒虾仁，缺 1 样虾仁明说」。 |
| 16 | s07a | 76.0–84.0 | 8.0s | proof | s07_cook_teach | 选好菜就开火：每一步有语音、屏幕步骤卡和计时提醒；看不清就报 unknown。 | 分步教学 + 提醒；看不清报 unknown | closeup · r_board_done_step | 左侧真板完成态实拍；右侧教学步骤卡与计时提醒卡逐个出现。 |
| 17 | s07b | 84.0–92.0 | 8.0s | complication | s07_cook_teach | 做到一半被叫走，说先等等，任务挂起；回来说回来继续，接着原步骤和计时走。 | 先等等 → 挂起；回来继续 → 接着走 | closeup · r_board_done_stack | 任务栈示意卡切换：说「先等等」→ 保存步骤/计时/上下文；说「回来继续」→ 恢复原步骤；明确标注 MOTION MIMIC。 |
| 18 | s08a | 92.0–97.2 | 5.2s | proof | s08_cook_home | 它还会记住你家：家庭档案、忌口和份量； | 家庭档案 / 忌口 / 份量 | screen · r_board_nutrition_family | 左侧真板营养条渲染（标注示例数据）；右侧家庭档案/忌口/份量卡突出，说明可多人叠加参考。 |
| 19 | s08b | 97.2–104.5 | 7.3s | proof | s08_cook_home | 确认吃掉哪一顿，才记一顿，粗估营养并推荐下一顿缺什么； | 只记确认餐次；营养粗估 ±30% | screen · r_board_nutrition_estimate | 左侧营养条与「只记确认餐次」提示；右侧显示粗估 ±30%、非医疗、下一顿缺什么。 |
| 20 | s08c | 104.5–108.0 | 3.5s | proof | s08_cook_home | 说错了能改、能删，不编造。 | 说错能改、能删，不编造 | screen · r_board_nutrition_edit | 卡片切换为「可改份数 / 删上一顿 / 清空记录」；标注本地存储、不含照片与音频。 |
| 21 | s09a | 108.0–114.7 | 6.7s | proof | s09_voice | 语音不只是问菜谱：鸡蛋煎多久、今天吃了什么、刚才巡检怎么样， | 带上下文：烹饪 / 饮食记忆 / 巡检 | closeup · r_board_hardware_qa | 左侧真板硬件实拍；右侧三条问答卡（鸡蛋煎多久/今天吃了什么/刚才巡检怎么样）逐条弹出。 |
| 22 | s09b | 114.7–117.2 | 2.5s | proof | s09_voice | 都能顺着当前上下文答。 | 自动带入当前厨房状态 | closeup · r_board_hardware_ctx | 三个上下文 chip 高亮：当前菜/步骤、食材池、计时、巡检状态、饮食记忆。 |
| 23 | s09c | 117.2–121.7 | 4.5s | proof | s09_voice | 顺序多轮和 USB 近端随时打断已验证； | 顺序多轮 + USB 近端打断已验证 | closeup · r_board_hardware_multi | 底部边界框高亮「顺序多轮 + QA USB 近端打断已验证」。 |
| 24 | s09d | 121.7–125.5 | 3.8s | proof | s09_voice | 内置麦声学打断还没通过，如实说明。 | 内置麦声学打断未通过，如实说明 | closeup · r_board_hardware_boundary | 边界框用红色标注「内置麦声学打断 2026-12-27 复测未通过 — 不宣称随时打断」。 |
| 25 | s10a | 125.5–133.0 | 7.5s | payoff | s10_evidence | 每一步动作都有验证和带图事件，写进 SHA-256 哈希链，可回看、可复核、可导出； | 动作 → 验证 → 带图事件 → SHA-256 | screen · r_admin_records_hash | 左侧 live 管理台记录与报告放大到顶部审计统计与哈希链状态；右侧四步流程。 |
| 26 | s10b | 133.0–137.5 | 4.5s | payoff | s10_evidence | 低光看不清就报 unknown，夜间自动休眠省电。 | 可回看/复核/导出；低光 unknown + 省电 | screen · r_admin_records_lowlight | 镜头下移：5 条照片不一致人工复核、导出按钮；底部叠「低光 unknown + 夜间自动休眠省电」。 |
| 27 | s11a | 137.5–144.4 | 6.9s | proof | s11_arch | 不是 API 套壳：板端听和看，MiniCPM 做判定和问答； | 不是 API 套壳：板端听看 + MiniCPM | closeup · r_architecture | 架构一页图先高亮板端边缘层与本地/云端 MiniCPM 路由，保持docs-derived架构图原样。 |
| 28 | s11b | 144.4–151.5 | 7.1s | proof | s11_arch | 菜谱、计时、任务栈和失败兜底交给确定性工程，3 技能才稳定闭环。 | 确定性闭环：菜谱 / 计时 / 任务栈 / 兜底 | closeup · r_architecture_loop | 镜头推到下方确定性闭环：结构化判定 → 状态机 → 风险分级 → 分级动作 → 哈希链；底部菜谱 163 道。 |
| 29 | s12a | 151.5–155.1 | 3.6s | payoff | s12_outro | 灶灵，一个帮你打理厨房的三技能 Agent； | 一个 Agent，3 个技能，帮你打理厨房 | closeup · r_outro | Logo + 「一个 Agent，3 个技能，帮你打理厨房」+ 巡检/烹饪/语音三标签；背景真实厨房静帧虚化。 |
| 30 | s12b | 155.1–160.5 | 5.4s | cta | s12_outro | 开源仓库 GitHub 搜索 JaceHo 斜杠 ZaoLing。 | 开源仓库 github.com/JaceHo/ZaoLing | closeup · r_outro_repo | 画面中心唯一 CTA 条「开源仓库 github.com/JaceHo/ZaoLing」+ MIT 许可/可复跑测试/证据链；不叠第二个 CTA。 |

## 2. 逐场重剪 / 补拍顺序

### P1 必改（直接拉低 L_VXO）

1. **s01 hook 0–6.0s → s01a/s01b**：0–3.4s 第一帧就给身份与大标题「一个 Agent，帮你打理厨房」；3.4–6.0s 切 3 技能图标与真实厨房全景。目的：把 `hook_too_long`（首场 6s > 3s）消掉。

2. **所有 12 场按 VO 子句拆成 30 个 micro-beat**：每个 ≤8s；同一素材不空停超过 3s，每拍必须有一个视觉动作（高亮框、局部放大、卡片切换、镜头推近）。目的：消掉 `11 scene(s) exceed 8s` 与 `rhythm_score 0.225`。

3. **屏幕字全部 ≤20 units**：原 s08 31 units、s11 30 units 改为多条短句逐拍出现，保留旁白完整信息在字幕/口播，不把长句堆上屏。

4. **s12 outro 151.5–160.5s → s12a/s12b**：3.6s 品牌记忆 + 5.4s 唯一 CTA「开源仓库 github.com/JaceHo/ZaoLing」；计划仍提示结尾偏长，若后续允许重录 3–4s 口播可再压到 4s 内。


### P2 画面与证据包装

- 03 自动巡检：live 管理台远程控制 Tab + 同帧三目标卡；强调只处理当前视野，不冒充多机位。
- 04 手动巡检：live 手机 `/capture` 多图上传 +「巡检补拍 / 补充食材」状态隔离 + `/control` 只做查看/控制；截图里的「补充食材·已并入」不冒充巡检补拍。
- 06 食材池：live 管理台 163 道菜谱推荐 + 4 张真实冰箱/冻柜食材照片 2×2（真实照片，不使用生成食材图）。
- 10 证据链：live 管理台记录与报告 + SHA-256 链；5 条照片不一致标红必须留在画面里，不剪切隐藏。
- 05/07/09 的 `MOTION MIMIC` 标注继续保留在画面角标与文档中；不得把示意补位当成真板实拍。


### P3 缺口与补拍清单（不阻塞本审计，重渲后需复核）

- [ ] 真板动态镜头仍缺：`review_packet.py` 的 F5 仍 pending；05/07/09 真板动作实拍补齐后可替换 MOTION MIMIC。
- [ ] 内置麦声学打断：2026-12-27 复测未通过，仅顺序多轮 + QA USB 近端打断已验证；旁白/字幕不得宣称「随时打断」。
- [ ] 手机远程确认未上线：`/control` 仅查看/控制，不写远程确认已上线。
- [ ] 营养示例数据 ±30% 非医疗建议，只记确认餐次；旁白保持现有边界句。
- [ ] 重剪后重新跑 `vxo ingest` 抽 30 拍中点帧、重评 features，再跑 `vxo loss`；当前 0.0757 仅为 plan-only 预测，不能写进成片实测成绩。


## 3. 包装与交付清单

- 字幕：当前 SRT 为外挂字幕，成片 `captions_burned=false`；重剪后按 30 拍更新 SRT 时间码，并确认无 `HOOK`/`PROOF` 等内部标签上屏。
- 音频：旁白不变词，仅按子句重新切分与对齐；保持 loudness 约 -14.9 LUFS、TP -1.5 dBTP；BGM ducking 覆盖 30/30 拍。
- 资源：全部沿用 `.vxo/manifest.json` 的 22 个真实资源（live 管理台/手机/板端、真实食材照片、架构图等）；不使用生成式假 UI 或假数据。
- 重渲验收：30 拍每拍中点抽帧审阅 → 更新 technical/features → `vxo loss` 目标不高于 0.0757（计划预测），且不得引入新的 P0/P1 gate fail。

