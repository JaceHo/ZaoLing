# VXO Blueprint 优化前后对照 — 灶灵 ZaoLing 160.5s 竞赛投稿展示视频（3 技能厨房 Agent 版）

> 用途：优化后先给用户看这张表做**判断/对齐**；确认后再重剪、补拍或重渲染。After 列已按 30 拍实际重渲染成片 + 实测 VXO-Loss 复核；After L_VXO=0.0757（vxo-loss/1.1，新增 idea_strength；healthy / gate PASS / E1-measured；旧 v1.0 读数 0.0586 不可直接比大小）。

| 蓝图模块 | 优化前（现状） | 优化后（计划） | 变化 / 待对齐 |
|---|---|---|---|
| 视频类型（先判定） | 产品演示 / 教程 / 混合形式 / 1–5 分钟：教程 / 测评 / 深度口播（status=classified） | 产品演示 / 教程 / 混合形式 / 1–5 分钟：教程 / 测评 / 深度口播（status=classified） | 类型保持一致；套用同类型模板 |
| Timeline 时间线 | 12 scenes · 160.50s · 1920x1080@24fps · hook → context → proof → proof → proof → proof → proof → proof → proof → p… | 30 scenes · 160.50s · 1920x1080@24fps · hook → context → context → proof → proof → proof → proof → proof → proof →… | scenes 12→30（+18）· 时长 160.50→160.50s（+0.00s） |
| Audio 声音 | modes=voice+music · BGM=yes · ducking 12/12 · -14.9 LUFS | modes=voice+music · BGM=yes · ducking 30/30 · edge-tts zf_xiaoxiao 30/30 · -14.12 LUFS · TP -1.27 dBTP | modes voice+music→voice+music · ducking 12→30 · BGM yes→yes |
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

## 交付状态（用户已确认并已渲染）

- [x] 用户已确认 `product_demo + mixed` 口径与 12 场→30 拍手动微切方案；已完成渲染、VXO ingest/loss 复测与评审包导出。

## Showcase 关键点（After 实测成片）

- **s01_hook @ 0s** · 一个 Agent，3 个技能，帮你打理厨房（explicit）
- **s02_overview @ 6s** · 3 技能总览 + 管理台 / 手机 capture / control / 真实食材 4 个 live 缩略图（explicit）
- **s03_patrol_auto @ 18s** · live 管理台远程控制 Tab + 同帧三目标卡（explicit）
- **s04_patrol_manual @ 33s** · 手机 /capture 多图补拍 + 巡检补拍/补充食材隔离 + 真实食材缩略图 + /control（explicit）
- **s06_cook_pool @ 61s** · 食材池 + 2×2 真实冰箱/冻柜照片 + 163 道菜谱推荐（explicit）
- **s09_voice @ 108s** · 带上下文自由问答 + 边界说明（explicit）
- **s10_evidence @ 125.5s** · live 管理台记录与报告 + SHA-256 链 + 5 条不一致复核（explicit）
- **s12_outro @ 151.5s** · 唯一 CTA：开源仓库 github.com/JaceHo/ZaoLing（explicit）
