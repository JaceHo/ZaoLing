# VXO Blueprint 优化前后对照 — 灶灵 ZaoLing 160.5s 竞赛投稿展示视频（3 技能厨房 Agent 版）

> 用途：优化后先给用户看这张表做**判断/对齐**；确认后再重剪、补拍或重渲染。After 列为 32 拍已渲染实测（175.875s / 37,126,975B / SHA 07cb3b40…；L_VXO=0.0782，vxo-loss/1.2，healthy/PASS；旧 30 拍 0.0757 对应旧 hash e27204ab… 不作当前读数）。

| 蓝图模块 | 优化前（现状） | 优化后（计划） | 变化 / 待对齐 |
|---|---|---|---|
| 视频类型（先判定） | 产品演示 / 教程 / 混合形式 / 1–5 分钟：教程 / 测评 / 深度口播（status=classified） | 产品演示 / 教程 / 混合形式 / 1–5 分钟：教程 / 测评 / 深度口播（status=classified） | 类型保持一致；套用同类型模板 |
| Main Blueprint（主蓝图：Topic + Idea） | status=derived · certainty=medium · topic=灶灵 ZaoLing 160.5s 竞赛投稿展示视频（3 技能厨房 Agent 版） · idea=灶灵，一个帮你打理厨房的 Agent：巡检、… | status=derived · certainty=medium · topic=灶灵 ZaoLing 175.9s 竞赛投稿展示视频（32 拍微切版） · idea=一个 Agent，帮你打理厨房。 · must_inclu… | topic 已更新；idea 已更新 |
| Timeline 时间线 | 12 scenes · 160.50s · 1920x1080@24fps · hook → context → proof → proof → proof → proof → proof → proof → proof → p… | 32 scenes · 175.90s · 1920x1080@24fps · hook → context → context → proof → proof → proof → proof → proof → proof →… | scenes 12→32（+20）· 时长 160.50→175.90s（+15.40s） |
| Audio 声音 | modes=voice+music · BGM=yes · ducking 12/12 · -14.9 LUFS | modes=voice+music · BGM=yes · ducking 32/32 · -14.1 LUFS | modes voice+music→voice+music · ducking 12→32 · BGM yes→yes |
| Scripts 脚本 | VO 12/12 · 屏幕文字 12/12 · 字幕 12/12 | VO 32/32 · 屏幕文字 32/32 · 字幕 32/32 | VO 12→32/32 · 屏幕文字 12→32/32 · 字幕 12→32/32 |
| Scenes 文本 + Prompt | text 12/12 · prompt 12/12 | text 32/32 · prompt 32/32 | text 12→32/32 · prompt 12→32/32 |
| Storyboard 分镜 | 12 镜 · s01_hook:closeup → s02_overview:screen → s03_patrol_auto:screen → s04_patrol_manual:screen → s05_patrol_loo… | 32 镜 · s01a:closeup → s01b:closeup → s02a:screen → s02b:screen → s03a:screen → s03b:screen → s03c:screen → s04a:sc… | 分镜 12→32 · 镜头/转场/资源按 timeline 重排 |
| Showcase 关键点 | 8 个（explicit） · s01_hook@0s 一个 Agent，3 个技能，帮你打理厨房；s02_overview@6s 3 技能总览 + 管理台 / 手机 capture / control / 真实食材 4 个 l… | 8 个（explicit） · s01_hook@0s 一个 Agent，3 个技能，帮你打理厨房；s02_overview@6s 3 技能总览 + 管理台 / 手机 capture / control / 真实食材；s03_p… | 8→8 个 · source explicit→explicit |

## 优化后蓝图审计（缺口）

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

## Main Blueprint 重设计（Topic / Idea 对齐）— 灶灵 ZaoLing 175.9s 竞赛投稿展示视频（32 拍微切版）

- **状态**：`partial` · main_blueprint=`derived` · certainty=`medium`
- **Topic（主题/对象）**：灶灵 ZaoLing 175.9s 竞赛投稿展示视频（32 拍微切版） `derived:title`
- **Idea（核心想法/角度）**：一个 Agent，帮你打理厨房。 `derived:video:s01a.script.vo`
- **Promise（一句话卖点）**：灶灵用一个 Agent、3 个技能帮你打理厨房，真实 live 页面与证据链可复核
- **已生成草案**：`main_blueprint_proposal.json`（自动审计项目上下文/最佳匹配；需用户确认；写回显式 main_blueprint 后流程更确定）
- **Audience**：AI/硬件/产品竞赛评审 — pain: 多数厨房 AI 项目只有概念或单一演示，缺少真实闭环、边界与可复核证据；outcome: 在 175.9 秒内看清一个 Agent 的 3 技能闭环、真实运行证据与可复跑开源实现，愿意认可并复跑
- **Objective（只干一件事）**：建立信任
- **Key message**：一个 Agent，帮你打理厨房。
- **Must include / 关键点**：
  - [ ] 一个 Agent，3 个技能，帮你打理厨房
  - [ ] 3 技能总览 + 管理台 / 手机 capture / control / 真实食材
  - [ ] 真板巡检屏实拍：同帧三目标全部 [OK]
  - [ ] 真板警告（中）水渍 → 真飞书推送 → 板端确认在场 90s
  - [ ] 食材池 + 真实冰箱/冻柜照片 + 163 道菜谱推荐 + 真板挂起/恢复
  - [ ] 真板实拍先停一下挂起 / 回来继续恢复，计时 10:00→9:41
  - [ ] 语音模式真板记忆汇报 + 带上下文问答 + 边界说明
  - [ ] 唯一 CTA：开源仓库 github.com/JaceHo/ZaoLing
- **Proof plan（证据 -> API/素材）**：
  - [ ] 管理台远程控制 Tab 可看板端实时画面、告警与自动/手动巡检入口 ← live 管理台截图 2026-12-28
  - [ ] 手机 /capture 支持一次选多张，巡检补拍/补充食材场景隔离 ← live 手机 /capture 与已收记录截图 2026-12-28
  - [ ] 自动巡检真板三项 [OK]（灶台/水槽/人在场） ← 真板巡检屏实拍 2026-12-29 15.5s
  - [ ] 警告（中）水渍 → 真飞书推送 → 板端确认在场 90s 内有效 ← 真板/手机实拍 2026-12-29
  - [ ] 真板语音模式小灵唤醒 + 厨房状态记忆汇报 + 最近话题 食材 16 样 ← 真板语音屏实拍 2026-12-29 24s
  - [ ] 真板任务挂起/恢复：先停一下保留第 1/5 步，回来继续恢复并重计 10 分钟 ← 真板实拍 16s（4 段 jump-cut）
- **当前角色序列**：`hook → context → context → proof → proof → proof → proof → proof → proof → proof → proof → proof → proof → proof → proof → proof → proof → complication → payoff → proof → proof → proof → proof → proof → proof → proof → payoff → payoff → proof → proof → payoff → cta`
- **模板建议序列**：`hook → context → proof → proof → complication → payoff → cta`

### 蓝图缺口
- Main Blueprint 为项目上下文推导（未显式提供，main_blueprint 非 explicit）

### 重设计动作（按优先级）
- [ ] P1：已基于项目上下文审计生成 main_blueprint 草案（来源：derived:title / derived:video:s01a.script.vo；见 main_blueprint_proposal.json：topic / idea / one_line_promise / audience / must_include / proof_points / success_criteria）；请确认并写回显式 main_blueprint —— 显式主蓝图是最佳/更确定的输入

## 待用户判断 / 对齐

- [ ] 主蓝图尚非显式（best）：VXO 已生成 main_blueprint_proposal 草案；请确认/补齐 topic、idea、one_line_promise、audience、must_include、proof_points、success_criteria 并写回 main_blueprint（显式=更确定流程）。
- [ ] 时间线已重排：scenes 12→32，时长 160.5→175.9s；请确认叙事顺序与镜头增减是否接受。
- [ ] Topic/Idea 在优化前后发生变化，请确认以哪个为最终主蓝图。

## Showcase 关键点（After 计划）

- **s01_hook @ 0s** · 一个 Agent，3 个技能，帮你打理厨房（explicit）
- **s02_overview @ 6s** · 3 技能总览 + 管理台 / 手机 capture / control / 真实食材（explicit）
- **s03_patrol_auto @ 18s** · 真板巡检屏实拍：同帧三目标全部 [OK]（explicit）
- **s05_patrol_loop @ 46s** · 真板警告（中）水渍 → 真飞书推送 → 板端确认在场 90s（explicit）
- **s06_cook_pool @ 68.4s** · 食材池 + 真实冰箱/冻柜照片 + 163 道菜谱推荐 + 真板挂起/恢复（explicit）
- **s07_cook_teach @ 91.4s** · 真板实拍先停一下挂起 / 回来继续恢复，计时 10:00→9:41（explicit）
- **s09_voice @ 123.4s** · 语音模式真板记忆汇报 + 带上下文问答 + 边界说明（explicit）
- **s12_outro @ 170.5s** · 唯一 CTA：开源仓库 github.com/JaceHo/ZaoLing（explicit）
