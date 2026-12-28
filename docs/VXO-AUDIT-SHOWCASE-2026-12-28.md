# VXO 审计 — 灶灵 ZaoLing 160.5s 竞赛投稿展示视频（2026-12-28）

> 范围：对当前竞赛投稿成片 `video/zaoling_showcase_hybrid_draft_20261228.mp4` 跑完 VXO 9 步流程（init → classify → ingest → blueprint → loss → optimize → manual redesign → blueprint after → before/after loss）。
> **状态说明：本报告是审计 + 优化计划，不是重渲成片。After 的 `L_VXO=0.0757` 是 plan-only 预测分；当前成片仍是 baseline `L_VXO=0.1254`。自动 optimizer 的 67s 方案已拒绝。**

## 1. 类型判定与口径

| 字段 | 值 |
|---|---|
| video_category | `product_demo`（产品演示） |
| content_format | `mixed`（混合形式：真人/实拍 + live 屏幕演示 + 示意动画） |
| duration_band | `60-300`（1–5 分钟） |
| platform / ratio | `competition` / `16:9` |
| truth_policy | `real_demo_only` |
| objective | 建立信任 |
| one_line_promise | 灶灵用一个 Agent、3 个技能帮你打理厨房，真实 live 页面与证据链可复核 |
| ai_disclosed | true |

需要确认的口径：`product_demo + mixed` 不是该 skill 最常见的组合，但符合本片“真实 live 页面 + 真板/真实食材 + 3 段 MOTION MIMIC 示意补位”的实际形态；若你希望归为纯 `product_demo`，需把 3 段示意补位替换成真板动态实拍后再重跑 classify。

## 2. Ingest 技术实测（baseline）

| 项 | 实测值 |
|---|---|
| 时长 / 分辨率 / 帧率 | 160.5s / 1920×1080 / 24fps |
| 编码 | h264 + aac |
| 文件大小 / SHA-256 | 55,741,741 bytes / `155ae6cccc65d0f80ac58f387759bae7403071a18815da2fa01cdef542d09d99` |
| Loudness / True Peak | -14.86 LUFS / -1.48 dBTP |
| black_frame_ratio / silence_ratio | 0 / 0.012 |
| 字幕 | 外挂 SRT 12 条；`captions_burned=false`；`caption_safe_zone=true` |
| av_offset_ms | 未提供（未知） |
| 场景检测 | 自动检测仅 2 个大段；按 `data/showcase_film_20261228.json` 重建 **12 场** manifest |
| 画面评审 | 12 个场景各抽 1 张中点帧打分（`.vxo/ingest/scene_frames/`） |

12 场基线：hook 0–6s → overview 6–18s → patrol_auto 18–33s → patrol_manual 33–46s → patrol_loop 46–61s → cook_pool 61–76s → cook_teach 76–92s → cook_home 92–108s → voice 108–125.5s → evidence 125.5–137.5s → arch 137.5–151.5s → outro 151.5–160.5s。05/07/09 为显式 `MOTION MIMIC` 示意段。

## 3. 优化前蓝图审计（Baseline Blueprint）

| 蓝图模块 | 状态 | 现状证据 | 问题 / 缺口 |
|---|---|---|---|
| 视频类型 | ready | product_demo / mixed / 1–5 分钟 | 类型已分类；mixed 组合需确认 |
| Timeline | ready | 12 scenes · 160.50s · 1920x1080@24fps · hook→overview→8×proof→payoff→proof→cta | 平均 13.38s/场；11/12 场 >8s；首场 6s >3s |
| Audio | ready | voice+music，BGM ducking 12/12，-14.86 LUFS，-1.48 dBTP | 技术合规；需按 30 拍重做 ducking |
| Scripts | 12/12 | VO 12 条、屏幕字 12 条、字幕 12 条 | s08 屏幕字 31 units、s11 30 units 过长 |
| Scenes 文本 + Prompt | 12/12 | 场景描述与画面 prompt 完整 | 长场景视觉动作偏少，3–5s 无变化 |
| Storyboard 分镜 | 12 镜 | 12 场完整对应镜头 | 需拆 30 拍重排，不改总时长 |
| Showcase 关键点 | 8 个 explicit | 一个 Agent 3 技能 / 3 技能总览+4 个 live 入口 / 自动巡检 / 手机补拍 / 食材池 / 语音 / 证据链 / CTA | 关键点覆盖完整 |

### 优化前 VXO-Loss（baseline 实测/评审）

- `L_VXO=0.1254`，`grade=healthy`，`gate=PASS`，`coverage=0.9955`，`evidence_grade=E1-measured`
- `L_top=0.1062`，`L_bottom=0.1447`
- 最大问题：`pacing_retention` loss 0.396（11 个场景 >8s、节奏 0.225）；`hook_strength` loss 0.141（首场 6s）；`cta_end` loss 0.142（结尾 9s，偏长）；屏幕字超长（s08 31 units / s11 30 units）；s08/s11 retention_risk 高（0.58/0.60）。
- 修正记录：首次 manifest 的 `objective` 写了两个目标（建立信任 / 说明产品（竞赛评审）），触发 multiple objectives，已改为单一 `objective=建立信任`。

## 4. 自动 optimize 方案（已拒绝）

`vxo optimize` 自动产出 12 场 / 67.0s / `L_VXO=0.1399` 的方案，比基线更差。原因：optimizer 把普通场景压到 ≤6s、hook 3s、CTA 4s，但**没有拆分 VO 文本**，导致旁白与场景时长严重不匹配、旁白被截断。该方案保留为反例（`.vxo/optimize/*.auto_rejected.*`），不采用。

## 5. 手动微切优化方案（plan-only）

保持 160.5s 与 12 场原始边界不变，按 VO 子句拆成 **30 个 micro-beats**，每个 ≤8.0s；重写全部屏幕字到 ≤20 units；逐拍给出视觉高亮/放大/卡片切换 prompt；资源使用既有 22 个真实素材的变体（不新造假 UI/假食材/假证据）。

### 5.1 蓝图 Before/After 对照

| 蓝图模块 | 优化前 | 优化后（计划） | 变化 / 待对齐 |
|---|---|---|---|
| 视频类型 | product_demo / mixed / 1–5 分钟 | 同左 | 类型保持一致 |
| Timeline | 12 scenes · 160.50s | 30 scenes · 160.50s | scenes 12→30（+18）· 时长不变 |
| Audio | voice+music · ducking 12/12 · -14.9 LUFS | voice+music · ducking 30/30 · -14.9 LUFS | 按 30 拍重切 ducking |
| Scripts | VO 12 / 屏幕字 12 / 字幕 12 | VO 30 / 屏幕字 30 / 字幕 30 | 全部按 micro-beat 重排 |
| Scenes text+prompt | 12/12 | 30/30 | 每拍一条视觉改写 prompt |
| Storyboard | 12 镜 | 30 镜 | 保留原 12 场边界，场内微切 |
| Showcase 关键点 | 8 个 explicit | 8 个 explicit | 覆盖不变 |

### 5.2 30 拍拆分（总长 160.5s）

| 原场景 | 时长 | 拆成 micro-beats |
|---|---|---|
| 01 hook | 6.0s | s01a 3.4s（身份钩子）+ s01b 2.6s（3 技能） |
| 02 overview | 12.0s | s02a 4.4s + s02b 7.6s |
| 03 patrol_auto | 15.0s | s03a 6.3s + s03b 3.1s + s03c 5.6s |
| 04 patrol_manual | 13.0s | s04a 4.1s + s04b 4.8s + s04c 4.1s |
| 05 patrol_loop（MOTION MIMIC） | 15.0s | s05a 3.1s + s05b 5.6s + s05c 6.3s |
| 06 cook_pool | 15.0s | s06a 7.3s + s06b 7.7s |
| 07 cook_teach（MOTION MIMIC） | 16.0s | s07a 8.0s + s07b 8.0s |
| 08 cook_home | 16.0s | s08a 5.2s + s08b 7.3s + s08c 3.5s |
| 09 voice（MOTION MIMIC） | 17.5s | s09a 6.7s + s09b 2.5s + s09c 4.5s + s09d 3.8s |
| 10 evidence | 12.0s | s10a 7.5s + s10b 4.5s |
| 11 arch | 14.0s | s11a 6.9s + s11b 7.1s |
| 12 outro | 9.0s | s12a 3.6s（品牌记忆）+ s12b 5.4s（唯一 CTA） |

### 5.3 VXO-Loss Before / After（After 为 plan-only 预测）

| 指标 | Before（实测/评审） | After（计划预测） | 变化 |
|---|---:|---:|---:|
| L_VXO | 0.1254 | 0.0757 | -0.0497 |
| L_top | 0.1062 | 0.0529 | -0.0533 |
| L_bottom | 0.1447 | 0.0984 | -0.0463 |
| gate / grade | PASS / healthy | PASS / healthy | — |
| coverage / evidence | 0.9955 / E1-measured | 0.9955 / E1-measured | 计划项沿用既有证据与预测 features |

| 维度 loss | Before | After（计划） | 变化 |
|---|---:|---:|---:|
| Promise 清晰度 | 0.045 | 0.045 | 0 |
| Hook 强度 | 0.141 | 0.076 | -0.065 |
| 故事结构 | 0.000 | 0.000 | 0 |
| 节奏/留存 | 0.396 | 0.119 | -0.277 |
| 证明/真实性 | 0.015 | 0.011 | -0.004 |
| CTA 收尾 | 0.142 | 0.142 | 0（s12b 仍 5.4s；若后续重录 3–4s 口播可再压到 4s 内） |
| 平台适配 | 0.000 | 0.000 | 0 |

残余最高场景 loss（计划预测）：s11a/s11b 0.147、s08c 0.145、s08a/b 0.138、s04c 0.127、s07b 0.125；主要来自 appeal / retention_risk 预测值，不是技术 gate 问题。重渲后需重新抽 30 拍中点帧实测 features，不能把 0.0757 当作成片成绩。

## 6. 修复优先级与重剪验收清单

### P1（直接改善 loss）

1. **Hook**：0–3.4s 第一帧给身份「一个 Agent，帮你打理厨房」+ 真实厨房；3.4–6.0s 切 3 技能；消除 `hook_too_long`。
2. **Pacing**：30 拍全部 ≤8s；每拍至少一个视觉动作（高亮框/局部放大/卡片切换/推近）；同一素材不空停 >3s。
3. **屏幕字**：全部 ≤20 units；s08 原 31 units 拆到 s08a/b/c，s11 原 30 units 拆到 s11a/b；完整信息留在 VO/字幕。
4. **CTA**：151.5–160.5s 拆 3.6s 品牌记忆 + 5.4s 唯一 CTA（`github.com/JaceHo/ZaoLing`）；当前计划 cta loss 未降，后续可 trim。

### P2（画面包装，不新造事实）

- 03 自动巡检：live 管理台远程控制 Tab + 同帧三目标卡；强调只处理当前视野，不冒充多机位。
- 04 手动巡检：live 手机 `/capture` 多图上传 +「巡检补拍 / 补充食材」场景隔离 + `/control` 只做查看/控制；截图里的「补充食材·已并入」不冒充巡检补拍。
- 06 食材池：live 管理台 163 道菜谱推荐 + 2×2 真实冰箱/冻柜食材照片。
- 10 证据链：live 管理台记录与报告 + SHA-256 链；**5 条照片不一致标红必须留在画面里**，不剪切隐藏。
- 05/07/09 的 `MOTION MIMIC` 标注继续保留在画面角标与文档中；不得把示意补位当真板实拍。

### P3（缺口 / 补拍清单）

- [ ] 真板动态镜头仍缺：`review_packet.py` 的 F5 仍 pending；05/07/09 实拍补齐后可替换 `MOTION MIMIC`。
- [ ] 内置麦声学打断：2026-12-27 复测未通过，仅顺序多轮 + QA USB 近端打断已验证；旁白/字幕不得宣称「随时打断」。
- [ ] 手机远程确认未上线：`/control` 仅查看/控制。
- [ ] 营养示例数据 ±30% 非医疗建议，只记确认餐次；旁白保留边界句。
- [ ] 重剪后重新 `vxo ingest`（30 拍抽帧）→ 更新 technical/features → `vxo loss` 复测；目标不高于 0.0757（计划预测），且不得出现 P0/P1 gate fail。

### 包装交付

- 字幕：当前 SRT 外挂、未烧录；重剪后按 30 拍更新 SRT 时间码；不把 `HOOK`/`PROOF` 等内部标签打上屏。
- 音频：旁白不变词，按子句重新切分；保持 -14.9 LUFS 左右、TP -1.5 dBTP；ducking 覆盖 30/30 拍。
- 资源：仅用 `.vxo/manifest.json` 中 22 个真实资源（live 管理台/手机/板端、真实食材照片、架构图等）。

## 7. 产物位置

- 过程区（gitignored）：`/Users/jace/code/zaoling/.vxo/`
  - 基线 manifest：`manifest.json`
  - 实测证据：`ingest/evidence.json`、`ingest/inventory.json`、`ingest/scene_frames/`
  - 分类与蓝图：`blueprint/classification.*`、`blueprint/audit.md`、`blueprint/comparison.md`
  - 基线 loss：`loss/before_report.md`、`loss/before_loss.json`
  - 手动计划 manifest：`optimize/optimized_manifest.json`
  - 手动故事板：`optimize/storyboard.md`
  - 手动蓝图：`optimize/blueprint.md`
  - 手动 After loss（预测）：`optimize/after_report.md`、`optimize/after_loss.json`
  - 自动方案反例：`optimize/*.auto_rejected.*`
- 评审包：`/Users/jace/code/zaoling/final/zaoling-showcase-vxo-audit-20261228/`（README、storyboard、blueprint、report、manifest、changes、provenance；尚未包含重渲成片）
- 本审计文档：`docs/VXO-AUDIT-SHOWCASE-2026-12-28.md`