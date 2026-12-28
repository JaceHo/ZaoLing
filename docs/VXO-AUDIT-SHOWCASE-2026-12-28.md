# VXO 审计 — 灶灵 ZaoLing 160.5s 竞赛投稿展示视频（2026-12-28）

> 范围：对竞赛投稿成片 `video/zaoling_showcase_hybrid_draft_20261228.mp4` 跑完 VXO 9 步流程（init → classify → ingest → blueprint → loss → optimize → 手动微切重渲 → re-ingest/loss 复测 → export）。
> **状态：已完成重剪/重渲染并做实际成片复测。After 的 `L_VXO=0.0586` 是实测值（不是 plan-only 预测）；基线 12 场为 `L_VXO=0.1254`。自动 optimizer 的 67s 方案已拒绝。**

## 1. 类型判定与口径

| 字段 | 值 |
|---|---|
| video_category | `product_demo`（产品演示） |
| content_format | `mixed`（混合形式：实拍 + live 屏幕演示 + 示意补位） |
| duration_band | `60-300`（1–5 分钟） |
| platform / ratio | `competition` / `16:9` |
| truth_policy | `real_demo_only` |
| objective | 建立信任 |
| one_line_promise | 灶灵用一个 Agent、3 个技能帮你打理厨房，真实 live 页面与证据链可复核 |
| ai_disclosed | true |

口径已由用户确认：`product_demo + mixed` 符合本片“真实 live 页面 + 真板/真实食材 + 局部 MOTION MIMIC 示意补位”的实际形态。

## 2. Ingest 技术实测（最终成片）

| 项 | 实测值 |
|---|---|
| 时长 / 分辨率 / 帧率 | 160.5s / 3852 帧 / 1920×1080 / 24fps |
| 编码 | h264 + aac |
| 文件大小 / SHA-256 | 32,727,684 bytes / `39519bf85feb4597fd48c7ec57236ec24d150052a3a96a338bb911eaa5125ca1` |
| Loudness / True Peak | -14.86 LUFS / -1.48 dBTP |
| black_frame_ratio / silence_ratio | 0.0 / 0.012 |
| 字幕 | 外挂 SRT 30 条；`captions_burned=false`；`caption_safe_zone=true` |
| av_offset_ms | 未提供（未知） |
| 场景检测 | 自动场景检测仍仅识别 2 大段；按 `data/showcase_film_20261228.json` 重建 30 拍 manifest，并抽取 30 张 beat 中点帧人工评审（`.vxo/ingest/beat_frames/`） |

30 拍由 12 场原始边界微切而来：s01 2.9+3.1、s02 4.4+7.6、s03 7.0+3.4+4.6、s04 4.1+4.8+4.1、s05 3.1+5.6+6.3、s06 7.3+7.7、s07 8.0+8.0、s08 5.2+7.3+3.5、s09 6.7+2.5+4.5+3.8、s10 7.5+4.5、s11 6.9+7.1、s12 3.6+5.4，合计 160.5s。MOTION MIMIC 8 条：s05a/b/c、s07b、s09a/b/c/d；s07a 使用真实板端完成态 clip `CLIPS/d7_board_done_20261227.mp4`。

## 3. 优化前蓝图审计（Baseline 12 场）

| 蓝图模块 | 状态 | 现状证据 | 问题 / 缺口 |
|---|---|---|---|
| 视频类型 | ready | product_demo / mixed / 1–5 分钟 | 类型已分类并确认 |
| Timeline | ready | 12 scenes · 160.50s · 1920x1080@24fps | 平均 13.38s/场；11/12 场 >8s；首场 6s >3s |
| Audio | ready | voice+music，BGM ducking 12/12，-14.86 LUFS，-1.48 dBTP | 技术合规 |
| Scripts | 12/12 | VO 12 条、屏幕字 12 条、字幕 12 条 | s08 屏幕字 31 units、s11 30 units 过长 |
| Scenes 文本 + Prompt | 12/12 | 场景描述与画面 prompt 完整 | 长场景视觉动作偏少，3–5s 无变化 |
| Storyboard 分镜 | 12 镜 | 12 场完整对应镜头 | 需拆 30 拍重排，不改总时长 |
| Showcase 关键点 | 8 个 explicit | 一个 Agent 3 技能 / 3 技能总览+4 个 live 入口 / 自动巡检 / 手机补拍 / 食材池 / 语音 / 证据链 / CTA | 关键点覆盖完整 |

### 优化前 VXO-Loss（baseline）

- `L_VXO=0.1254`，`grade=healthy`，`gate=PASS`，`coverage=0.9955`，`evidence_grade=E1-measured`；`L_top=0.1062`，`L_bottom=0.1447`。
- 最大问题：`pacing_retention` loss 0.396、`hook_strength` loss 0.141、`cta_end` loss 0.142；屏幕字超长；s08/s11 retention_risk 高。

## 4. 自动 optimize 方案（已拒绝）

`vxo optimize` 自动产出 12 场 / 67.0s / `L_VXO=0.1399` 的方案，比基线更差。原因：optimizer 压短场景但**没有拆分 VO 文本**，导致旁白截断、VO/场景时长不匹配。该方案保留为反例（`.vxo/optimize/*.auto_rejected.*`），不采用。

## 5. 手动微切重渲结果（已落盘实测）

保持 160.5s 与 12 场原始边界不变，按 VO 子句拆成 **30 个 micro-beats**，每个 ≤8.0s；全部屏幕主字 ≤20 units；逐拍设计视觉高亮/切换；使用既有真实素材，不新造 UI/食材/证据。

### 5.1 蓝图 Before/After 对照（实际）

| 蓝图模块 | 优化前（12 场） | 优化后（30 拍成片） | 变化 / 状态 |
|---|---|---|---|
| 视频类型 | product_demo / mixed / 1–5 分钟 | 同左 | 保持一致 |
| Timeline | 12 scenes · 160.50s | 30 scenes · 160.50s / 3852 帧 | scenes 12→30（+18）· 时长不变 |
| Audio | voice+music · ducking 12/12 · -14.9 LUFS | voice+music · ducking 30/30 · -14.86 LUFS · TP -1.48 dBTP | 30 拍 VO 实测不截断；s03c 警告已消除 |
| Scripts | VO 12 / 屏幕字 12 / 字幕 12 | VO 30 / 屏幕字 30 / 字幕 30 | 全部按 micro-beat 重排 |
| Scenes text+prompt | 12/12 | 30/30 | 每拍一条视觉改写 prompt |
| Storyboard | 12 镜 | 30 镜 | 保留原 12 场边界，场内微切 |
| Showcase 关键点 | 8 个 explicit | 8 个 explicit | 覆盖不变 |

### 5.2 VXO-Loss Before / After（实际重渲染实测）

| 指标 | Before（12 场基线） | After（30 拍实测） | 变化 |
|---|---:|---:|---:|
| L_VXO | 0.1254 | 0.0586 | -0.0668 |
| L_top | 0.1062 | 0.0312 | -0.0750 |
| L_bottom | 0.1447 | 0.0859 | -0.0588 |
| gate / grade | PASS / healthy | PASS / healthy | — |
| coverage / evidence | 0.9955 / E1-measured | 0.9955 / E1-measured | 未降 |

| 维度 loss | Before | After（实测） | 变化 |
|---|---:|---:|---:|
| Promise 清晰度 | 0.0450 | 0.0450 | +0.0000 |
| Hook 强度 | 0.1409 | 0.0191 | -0.1218 |
| 故事结构 | 0.0000 | 0.0000 | 0 |
| 节奏/留存 | 0.3964 | 0.0513 | -0.3451 |
| 证明/真实性 | 0.0150 | 0.0109 | -0.0041 |
| CTA 收尾 | 0.1425 | 0.1425 | 0（结尾 5.4s，info） |
| 平台适配 | 0.0000 | 0.0000 | 0 |
| 声音设计 | 0.0210 | 0.0140 | -0.0070 |

- 技术项：resolution / fps / codecs / duration / loudness / true_peak / black_frames / silence / captions 全部 1.000，tech loss 0.0。
- 唯一残余提示：`cta_end` info「ending beat is 5.4s; trim to 2-3s」；保留是为完整展示开源仓库 URL，不影响 gate。
- 最高场景 loss：s11b 0.134, s11a 0.127, s04c 0.123, s03b 0.121, s08b 0.119, s04b 0.118；来自 appeal/retention_risk 评分，不是 gate 问题。

## 6. 诚实边界与缺口（不得越界宣称）

- 真板动态镜头 F5 仍缺（`review_packet.py` pending）；05/07b/09 保留 MOTION MIMIC 标注；s07a 为真实板端完成态 clip。
- 内置麦声学打断 2026-12-27 复测未通过；仅顺序多轮 + QA USB 近端打断已验证；旁白/字幕不得宣称「随时打断」。
- 手机远程确认未上线：`/control` 仅查看/控制。
- 营养示例数据 ±30% 非医疗建议，只记确认餐次；旁白保留边界句。
- live 管理台 1558 条审计记录与 5 条照片不一致标红必须保留在画面，不剪切隐藏。

## 7. 产物位置

- 成片：`video/zaoling_showcase_hybrid_draft_20261228.mp4`（160.5s / 3852 帧 / 32,727,684 bytes）
- 字幕：`video/zaoling_showcase_20261228.zh.srt`（30 条）
- 接触表：`video/storyboard_showcase_contact_sheet_20261228.png`（5×6 / 30 拍）
- Metadata：`data/showcase_film_20261228.json`
- 构建脚本：`scripts/build_showcase_film_microbeats.py` + `scripts/build_showcase_film.py`
- 过程区（gitignored）：`.vxo/`
  - 基线 manifest：`.vxo/manifest.json`
  - 实测证据：`ingest/evidence.json`、`ingest/inventory.json`、`ingest/manifest.with-evidence.json`、`ingest/beat_frames/`
  - 分类与蓝图：`blueprint/classification.*`、`blueprint/audit.md`、`blueprint/comparison.md`
  - 基线 loss：`loss/before_report.md`、`loss/before_loss.json`
  - 实际 After loss：`loss/report.md`、`loss/loss.json`、`optimize/after_report.md`、`optimize/after_loss.json`
  - 优化 manifest / 故事板 / 蓝图 / 改动：`optimize/optimized_manifest.json`、`optimize/storyboard.md`、`optimize/blueprint.md`、`optimize/changes.json`
  - 自动方案反例：`optimize/*.auto_rejected.*`
  - 基线备份：`.vxo/baseline/`（重渲前的 12 场成片/SRT/meta/接触表）
- 评审包：`final/zaoling-showcase-vxo-audit-20261228/`（含成片、storyboard、blueprint、report、manifest、changes、provenance、README）
- 本审计文档：`docs/VXO-AUDIT-SHOWCASE-2026-12-28.md`
