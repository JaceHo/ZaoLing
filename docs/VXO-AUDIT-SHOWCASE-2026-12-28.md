# VXO 审计 — 灶灵 ZaoLing 竞赛投稿展示视频（2026-12-28 初版；2026-12-29 32 拍更新）

> **2026-12-29 更新**：主成片已更新为 32 拍 / 175.9s（s03 真板巡检 `02.mp4`；s05a–c 真板告警/推送/确认 `04a_alert_board / 04b_phone_push / 05`；s05d 小灵唤醒/记忆汇报 `03.mp4`；s07b/s07c 真板任务挂起/恢复 `07c_suspend_resume.mp4`），新主成片 SHA-256 `07cb3b40…`（37,126,975B）。本文 `L_VXO=0.0757` 等 VXO 读数仍是 2026-12-28 旧 hash `e27204ab…` 的审计结果，**新片待重跑 VXO 后更新**。

> 范围：对竞赛投稿成片 `video/zaoling_showcase_hybrid_draft_20261228.mp4` 跑完 VXO 9 步流程（init → classify → ingest → blueprint → loss → optimize → 手动微切重渲 → re-ingest/loss 复测 → export）。
> **状态：已完成重剪/重渲染，并在 2026-12-28 完成音频修复轮（Edge-TTS 神经旁白 + 原创分层 BGM + ducking + 响度校准）后重新 ingest/loss 复测。当前 VXO 引擎为 `vxo-loss/1.1`（新增 `idea_strength` 维度），实测 `L_VXO=0.0757`、`grade=healthy`、`gate=PASS`、`coverage=0.9955`、`E1-measured`；旧引擎 1.0 的 30 拍读数 `0.0586` 与当前口径不同，不可直接相减。自动 optimizer 的 67s 方案已拒绝。**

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
| 时长 / 分辨率 / 帧率 | 160.5s / 3851 帧 / 1920×1080 / 24fps |
| 编码 | h264 + aac |
| 文件大小 / SHA-256 | 32,789,441 bytes / `e27204ab8d37de5b7671d1a6df72ef9827939410d942d402a6d0a88686a46643` |
| Loudness / True Peak | -14.12 LUFS / -1.27 dBTP |
| black_frame_ratio / silence_ratio | 0.0 / 0.0042 |
| 字幕 | 外挂 SRT 30 条；`captions_burned=false`；`caption_safe_zone=true` |
| av_offset_ms | 未提供（未知） |
| 场景检测 | 自动场景检测仍仅识别 2 大段；按 `data/showcase_film_20261228.json` 重建 30 拍 manifest，并抽取 30 张 beat 中点帧人工评审（`.vxo/ingest/beat_frames/`） |

30 拍由 12 场原始边界微切而来：s01 2.8+3.2、s02 4.4+7.6、s03 7.0+3.4+4.6、s04 4.1+4.8+4.1、s05 3.1+5.6+6.3、s06 7.3+7.7、s07 8.0+8.0、s08 5.2+7.3+3.5、s09 6.7+2.5+4.5+3.8、s10 7.5+4.5、s11 6.9+7.1、s12 3.6+5.4，合计 160.5s。MOTION MIMIC 5 条：s07b、s09a/b/c/d（s05a/b/c 已换真板/真机实拍）；s07a 使用真实板端完成态 clip `CLIPS/d7_board_done_20261227.mp4`。

## 3. 优化前蓝图审计（Baseline 12 场）

| 蓝图模块 | 状态 | 现状证据 | 问题 / 缺口 |
|---|---|---|---|
| 视频类型 | ready | product_demo / mixed / 1–5 分钟 | 类型已分类并确认 |
| Timeline | ready | 12 scenes · 160.50s · 1920x1080@24fps | 平均 13.38s/场；11/12 场 >8s；首场 6s >3s |
| Audio | ready | 旧版 voice+music，BGM ducking 12/12，-14.86 LUFS，-1.48 dBTP | 旧版响度技术合规，但旁白为 macOS `say -v Tingting`、BGM 为约 -30dBFS 极弱 pad，存在机械音/听不到 BGM 问题（本轮修复） |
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
| Timeline | 12 scenes · 160.50s | 30 scenes · 160.50s / 3851 帧 | scenes 12→30（+18）· 时长不变 |
| Audio | voice+music · ducking 12/12 · -14.9 LUFS | edge-tts-local `zf_xiaoxiao` 30/30（overflow=0）+ 原创分层 BGM ducking 30/30 · -14.12 LUFS · TP -1.27 dBTP | 旁白换神经 TTS；BGM 从极弱 pad 换可闻的分层配乐并 sidechain ducking；消除 robotic_tts_provider |
| Scripts | VO 12 / 屏幕字 12 / 字幕 12 | VO 30 / 屏幕字 30 / 字幕 30 | 全部按 micro-beat 重排 |
| Scenes text+prompt | 12/12 | 30/30 | 每拍一条视觉改写 prompt |
| Storyboard | 12 镜 | 30 镜 | 保留原 12 场边界，场内微切 |
| Showcase 关键点 | 8 个 explicit | 8 个 explicit | 覆盖不变 |

### 5.2 VXO-Loss 实测（vxo-loss/1.1 口径，2026-12-28 音频修复轮）

| 指标 | Before（12 场基线，v1.0） | After（30 拍，v1.1 复测） | 说明 |
|---|---:|---:|---|
| L_VXO | 0.1254 | 0.0757 | 引擎 v1.0→v1.1 新增 `idea_strength`，不与旧读数直接相减 |
| L_top | 0.1062 | 0.0545 | 同上，口径已升级 |
| L_bottom | 0.1447 | 0.0968 | 同上，口径已升级 |
| gate / grade | PASS / healthy | PASS / healthy | 未降 |
| coverage / evidence | 0.9955 / E1-measured | 0.9955 / E1-measured | 未降 |

| 维度 loss | Before（v1.0） | After（v1.1） | 说明 |
|---|---:|---:|---|
| idea_strength | — | 0.2324 | v1.1 新增；主蓝图为 derived，是当前 L_VXO 最大项；非音频回归 |
| promise_clarity | 0.0450 | 0.0450 | 持平 |
| hook_strength | 0.1409 | 0.0191 | 保持低损失 |
| story_arc | 0.0000 | 0.0000 | 持平 |
| pacing_retention | 0.3964 | 0.0445 | 保持低损失 |
| proof_truth | 0.0150 | 0.0109 | 持平 |
| cta_end | 0.1425 | 0.1425 | 结尾 5.4s，info，不影响 gate |
| platform_fit | 0.0000 | 0.0000 | 持平 |
| audio_design | 0.0210 | 0.0275 | 口径升级后仍仅占 0.0010 加权贡献；TTS provider 检查通过，无 `robotic_tts_provider` |

- 技术项：resolution / fps / codecs / duration / loudness / true_peak / black_frames / silence / captions 全部 1.000，tech loss 0.0。
- 唯一残余 info：`cta_end`「ending beat is 5.4s; trim to 2-3s」；保留是为完整展示开源仓库 URL，不影响 gate。
- 最高场景 loss 来自 appeal/retention_risk 评分，不是 gate 问题。

### 5.3 音频修复轮（2026-12-28，本轮）

**问题根因**：旧构建 `make_tts_micro()` 调 macOS `say -v Tingting`（系统 TTS，机械感/语境不合）且 `base.make_music_bed()` 只有峰值约 -30dBFS 的 ambient pad，`volume=1.0` 混合后几乎听不到 BGM。

**修复内容**：
1. **神经旁白**：全部 30 句改用本机 `edge-tts-local`（`http://127.0.0.1:8882`）音色 `zf_xiaoxiao`（`zh-CN-XiaoxiaoNeural`, speed 1.10），经 `vxo_tts.py --strict-fit` 逐句合成，`tts_manifest.json` 记录 `provider=edge-tts-local`、30 句、`overflow_count=0`；VO 起始 `+0.06s`、句尾余量 `0.03s`。不再调用、也不回退到系统 TTS。
2. **口语文案压短（6 句）**：s01a「一个 Agent，帮你打理厨房。」2.62s；s01b「巡检、烹饪、语音，都会。」3.07s；s04c「补图页把巡检补拍和补充食材分开。」3.60s；s09b「顺着当前上下文答。」2.23s；s10a「每个动作都有验证和带图事件，写进 SHA-256 哈希链，能回看、复核、导出。」7.20s；s12a「灶灵，三技能厨房 Agent。」2.86s。s01 时长由 2.9+3.1 调为 2.8+3.2（总长仍 160.5s，hook 仍 ≤3s）。
3. **原创分层 BGM**：新增 `scripts/showcase_music.py` 确定性生成 160.5s、96 BPM、D 大调 8 小节循环配乐（warm pad + felt keys + 八分 arp pluck + round bass + soft kick + shaker + 轻 rim + bell + reverb/delay），开头 6s 轻入、结尾 9s 淡出；试听 bed 实测 -16.9 LUFS / -4.0 dBFS。
4. **混音**：VO 拉到 -16 LUFS（+3.7dB）、BGM 预混 -20.5 LUFS（-3.6dB），`sidechaincompress`（threshold=0.022, ratio=4, attack=18ms, release=420ms）在旁白下压低 BGM，再静态校准并 limiter（`level=false`）到目标 -14 LUFS / ≤-1 dBTP。成片实测 **-14.12 LUFS / -1.27 dBTP**；旁白间隙实测 BGM 约 -19.2 dB mean volume（可闻但不抢话）。
5. **VXO 复测**：重新 `ingest → loss`（vxo-loss/1.1），`L_VXO=0.0757`、`grade=healthy`、`gate=PASS`、`coverage=0.9955`、`E1-measured`；`audio_design` 无 `robotic_tts_provider` / `voice_scene_mismatch` 告警，`technical` 全 1.0。

**音频产物**：
- 构建脚本：`scripts/build_showcase_film_microbeats.py`（Edge-TTS 客户端调用 + TTS manifest 校验/复用 + `mix_audio_master()`）
- BGM 生成器：`scripts/showcase_music.py`
- 正式 TTS run：`.vxo/tools/tts/zaoling-microbeats-edge-zf-xiaoxiao/`（30 个 wav + `tts_manifest.json`），输入 `.vxo/tools/tts/lines_microbeats_zaoling.json`
- 字幕：`video/zaoling_showcase_20261228.zh.srt`（按新 VO 时长与 +0.06s 起点重写）
- 接触表：`video/storyboard_showcase_contact_sheet_20261228.png`（重渲后重新生成）

## 6. 诚实边界与缺口（不得越界宣称）

- 真板动态镜头 F5 仍缺（`review_packet.py` pending）；05/07b/09 保留 MOTION MIMIC 标注；s07a 为真实板端完成态 clip。
- 内置麦声学打断 2026-12-27 复测未通过；仅顺序多轮 + QA USB 近端打断已验证；旁白/字幕不得宣称「随时打断」。
- 手机远程确认未上线：`/control` 仅查看/控制。
- 营养示例数据 ±30% 非医疗建议，只记确认餐次；旁白保留边界句。
- live 管理台 1558 条审计记录与 5 条照片不一致标红必须保留在画面，不剪切隐藏。

## 7. 产物位置

- 成片：`video/zaoling_showcase_hybrid_draft_20261228.mp4`（160.5s / 3851 帧 / 32,789,441 bytes / SHA-256 `e27204ab8d37de5b7671d1a6df72ef9827939410d942d402a6d0a88686a46643`）
- 字幕：`video/zaoling_showcase_20261228.zh.srt`（30 条）
- 接触表：`video/storyboard_showcase_contact_sheet_20261228.png`（5×6 / 30 拍）
- Metadata：`data/showcase_film_20261228.json`
- 构建脚本：`scripts/build_showcase_film_microbeats.py` + `scripts/build_showcase_film.py` + `scripts/showcase_music.py`
- 过程区（gitignored）：`.vxo/`
  - 基线 manifest：`.vxo/manifest.json`
  - 实测证据：`ingest/evidence.json`、`ingest/inventory.json`、`ingest/manifest.with-evidence.json`、`ingest/beat_frames/`
  - 分类与蓝图：`blueprint/classification.*`、`blueprint/audit.md`、`blueprint/comparison.md`
  - 基线 loss：`loss/before_report.md`、`loss/before_loss.json`
  - 实际 After loss：`loss/report.md`、`loss/loss.json`、`optimize/after_report.md`、`optimize/after_loss.json`（vxo-loss/1.1）
  - 音频 TTS 产物：`tools/tts/zaoling-microbeats-edge-zf-xiaoxiao/`、`tools/tts/lines_microbeats_zaoling.json`
  - 优化 manifest / 故事板 / 蓝图 / 改动：`optimize/optimized_manifest.json`、`optimize/storyboard.md`、`optimize/blueprint.md`、`optimize/changes.json`
  - 自动方案反例：`optimize/*.auto_rejected.*`
  - 基线备份：`.vxo/baseline/`（重渲前的 12 场成片/SRT/meta/接触表）
- 评审包：`final/zaoling-showcase-vxo-audit-20261228/`（含成片、storyboard、blueprint、report、manifest、changes、provenance、README）
- 本审计文档：`docs/VXO-AUDIT-SHOWCASE-2026-12-28.md`
