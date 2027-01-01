# VXO 审计 — 灶灵 ZaoLing 竞赛投稿展示视频（2026-12-28 初版；2027-01-01 v16 终稿复测）

> **2027-01-01 v22 s09d 演示清理 + v21 开头两拍重设计（当前最新）**：用 VXO 审计整支蓝图并重设计前两拍：s01a 5.76s 真实厨房全幅海报钩子（右侧去手机支架实拍 + 左侧超大「多功能厨房 / Agent」+「巡检 · 烹饪 · 语音，三技能助理」+「真实厨房实拍」「电磁炉也能用」），口播「多功能厨房 Agent，巡检、烹饪、语音。三技能助理。」（5.64s）；s01b 5.9s「三样本事，各管一件事」+ 三张真板证据卡（巡检安全屏 / 琥珀核桃仁 / 语音记忆界面；看安全 / 管一餐 / 随时问；卡片细目与口播去重），口播「巡检看安全，烹饪管一餐；语音随时问，问完就回原模式。」（5.69s）；片尾 s12a/s12b 不变，其余 29 拍时间相对 v21c 后移 1.18s（相对 v21d 后移 0.78s）；成片 31 拍 / 179.163s / 4299 帧 / 1080p / 39,717,814B / SHA-256 `9db0d106…` / -14.6 LUFS / -1.9 dBTP；VXO 显式主蓝图 `L_VXO=0.0899`（L_top 0.0653 / L_bottom 0.1138；v20=0.1006）/ healthy / gate PASS / coverage 0.9955。
>
> **2027-01-01 v20 口号刷新（历史基线 v20，已被 v21 取代）**：片头 s01a 4.6s，左标题「多功能厨房 Agent / 巡检 · 烹饪 · 语音助理」+ 副句「安全巡检 · 烹饪教学 · 语音问答」，口播「多功能厨房 Agent，巡检、烹饪、语音助理。」（4.39s，收尾约 0.6s）；片尾 s12a 3.2s，品牌名 +「您的家庭厨房智能助理」，口播「灶灵，您的家庭厨房智能助理。」（3.00s），小字「一块松果 CAM · 电磁炉也能用 · 语音问完自动回原模式」；s01b 4.8s、s12b 4.5s CTA 不变；全片 31 拍 / 176.903s / 4245 帧 / 1920×1080 / 38,307,423B / SHA-256 `1442f0a5edf8feb3209dde61a5fbdf5c1f74621dfbf841fa160a393a25c55a24` / VXO `L_VXO=0.1006`（L_top 0.0868 / L_bottom 0.1145）/ gate PASS / healthy / coverage 0.9955；TTS run `zaoling-microbeats-edge-zf-xiaoxiao-slogan-v20`。
>
> **2027-01-01 audio privacy fix v7（历史基线 audio v7，已被 v9 取代；优先于以下更早历史正文）**：按用户 00:50 截图定位，真正混入的其他家人聊天声在 s05a 口播源 `10_danger_voice.m4a` 约 2.10–2.72s（raw 222659 约 4.95–5.52s，约 260–294Hz 高基频声，位于「离开厨房模式」与「灶台还热的话」之间）；v7 在 s05a 把 2.10–2.72s 替换为 `05_danger_ack.mp4` 5.20–5.82s 干净环境底噪（0.62s），保留 0–2.10s 与 2.72–3.10s 用户讲解（匿名化 ~1.21×），s05b 不变。v6 误判的 s03a 环境底保持干净底噪 12.0–14.3s（不回滚），s05c「确认在场」两次用户语音仍全部移除（仅保留 danger 红屏→绿框画面 + 干净环境声 5.2–6.7s + 7.0–11.8s）。v7 终稿 14 拍真实交互人声（s05a 已去家人声）+ 1 拍真板画面/环境声（s05c）+ 17 拍 Edge-TTS，仅用户语音匿名化 ~1.21×、小灵/板端原声 1.0×，最终混音无家人聊天声、无重复确认人声；记录 `data/audio_privacy_fix_v7_20270101.json`。**CTA v5 品牌片尾重设计**：s12a/s12b 改为 `brand_outro` 居中品牌片尾（居中 App 动态图标 960,290 + 唯一 CTA 卡与 URL；s12b 6.0s，口播“开源仓库在 GitHub：JaceHo 斜杠 ZaoLing，搜灶灵也能找到。”，不再说“或看屏幕上的网址”）。终稿 `video/zaoling_showcase_20261230_final.mp4`（178.403s / 32 拍 / 1920×1080 / 24fps / 37,641,666B / SHA-256 `8dc3cd6ffdb4c154d7939e9bd7c7991308675d46a3d93606afa588da93af221c`；-14.6 LUFS / -2.0 dBTP）。14 拍真实交互人声（s03a/s04a/s04b/s05a/s05b/s05d/s06b/s07a/s07b/s07c/s09a/s09b/s09c/s10a）+ 1 拍真板画面/环境声（s05c）+ 17 拍 Edge-TTS `zf_xiaoxiao` 旁白；所有真声拍零 TTS 桥接、无叠音；仅用户语音匿名化 ~1.21×，小灵/板端回答保留原声 1.0×。**0 拍 MOTION MIMIC**：原 s09a–d 4 拍 17.5s 示意已全部替换为真实原始素材——s09a 7.5s 饮食记忆问答（raw d7cb 原声 + 同源 61.0–68.5s 真板屏 B-roll 显示「饭团刚做好…趁热吃」）、s09b 3.65s 巡检模式切换（raw 223344）、s09c 5.7s 连续换菜+开始教学（raw 234535）、s09d 3.8s 真实板端语音界面截图 + 近端输入路径支持随时打断说明卡。VXO 对 v7 终稿重测 `L_VXO=0.0862` / `gate=PASS` / `coverage=0.9955`。记录 `data/audio_real_voice_replacement_s09_v4_20270101.json`；旧 v3 174.703s / 16dc9620… 为历史基线。审计包 `final/` 与 `attic/` 仅本地保留、gitignore；W6 v2 24h soak 运行中（非 PASS）。

> **历史正文说明**：以下 §2–§5 及逐维度 loss 为 2026-12-30 对 175.9s 片段的审计文本；当前 v21 终稿读数以顶部横幅为准（显式主蓝图 `L_VXO=0.0899 / L_top=0.0653 / L_bottom=0.1138 / gate=PASS / healthy / coverage=0.9955`）。

> 历史说明（2026-12-30/31，仅存档）：2026-12-31 22:45 复审的 `ecaf20c8…`（175.875s / 35,253,994B）已被 2027-01-01 audio v2 终稿覆盖；更早的 2026-12-30 复测对应 32 拍 hybrid 候选 `07cb3b40…`（37,126,975B / 175.875s），旧 30 拍读数 0.0757 对应 `e27204ab…` / `vxo-loss/1.1`。这些只作历史，不与当前终稿读数混用。

> 当前投稿状态与缺口以 [`SUBMISSION-READINESS-2027-01-01.md`](SUBMISSION-READINESS-2027-01-01.md) 为准。

> 范围：对竞赛投稿成片跑完 VXO 9 步流程（init → classify → ingest → blueprint → loss → optimize → 手动微切重渲 → re-ingest/loss 复测 → export）。
> **状态：已完成 12 场基线 → 30 拍（12-28）→ 32 拍（12-29 重渲）→ 终稿 danger 链（12-30）→ audio v2 → audio v3 真实原声扩展 → audio v4 s09 真实原声替换（2027-01-01，0 拍 MOTION MIMIC）→ v16 口号统一（2027-01-01）的迭代与本轮 `vxo-loss/1.2` 实测复测。** 自动 optimizer 的 67s 方案仍拒绝。

> **2026-12-30 复测更新**：已对 32 拍 / 175.875s 新主成片（`video/zaoling_showcase_hybrid_draft_20261228.mp4`，4221 帧 / 37,126,975B / SHA-256 `07cb3b40f6fa8a979acbbc48b8e0425b969f007e61cc818c385e0da5dc07b910`）重新 `ingest → blueprint → loss → export`，当前引擎 `vxo-loss/1.2`，实测 **`L_VXO=0.0862`、`L_top=0.0554`、`L_bottom=0.1171`、`grade=healthy`、`gate=PASS`、`coverage=0.9955`、`E1-measured`**；评审包 `final/zaoling-showcase-vxo-audit-20261228/final.mp4` 已覆盖为同一新主成片。旧 30 拍 / 160.5s 读数 `0.0757` 对应旧 hash `e27204ab…`（`vxo-loss/1.1`），仅作历史，不与新片读数混用。

> 范围：对竞赛投稿成片 `video/zaoling_showcase_hybrid_draft_20261228.mp4` 跑完 VXO 9 步流程（init → classify → ingest → blueprint → loss → optimize → 手动微切重渲 → re-ingest/loss 复测 → export）。
> **状态：已完成 12 场基线 → 30 拍（12-28）→ 32 拍（12-29 重渲，2026-12-30 复测）的迭代与本轮 `vxo-loss/1.2` 实测复测。** 自动 optimizer 的 67s 方案仍拒绝。

## 1. 类型判定与口径

| 字段 | 值 |
|---|---|
| video_category | `product_demo`（产品演示） |
| content_format | `mixed`（混合形式：实拍 + live 屏幕演示 + 真实板端语音界面说明卡；0 拍 MIMIC） |
| duration_band | `60-300`（1–5 分钟） |
| platform / ratio | `competition` / `16:9` |
| truth_policy | `real_demo_only` |
| objective | 建立信任 |
| one_line_promise | 多功能厨房 Agent，巡检、烹饪、语音助理。安全巡检，烹饪教学，语音问答。灶灵，您的家庭厨房智能助理。语音问答后自动回到进入前模式，电磁炉也能用；真实板端闭环与证据链可复核 |
| ai_disclosed | true |

口径已由用户确认：`product_demo + mixed` 符合本片“真实 live 页面 + 真板/真实食材 + 真实板端语音界面/说明卡”的实际形态；当前 v16 终稿 0 拍 MOTION MIMIC。

## 2. Ingest 技术实测（最终 31 拍 v21 成片，2027-01-01 复测）

| 项 | 实测值 |
|---|---|
| 时长 / 分辨率 / 帧率 | 179.163s / 4299 帧 / 1920×1080 / 24fps |
| 编码 | h264 + aac 48k stereo |
| 文件大小 / SHA-256 | 39,717,814 bytes / `9db0d10640a9841a78b716d74569fff5e0ea5ad7e691470a709c2941a8d553bd` |
| Loudness / True Peak / LRA | VXO ingest 实测 -14.6 LUFS / -1.9 dBTP；metadata 混音 -14.6 LUFS / -1.9 dBTP，master `loudnorm=I=-14.1:TP=-2.2:LRA=9` |
| 字幕 | 外挂 SRT 31 条；`captions_burned=false`；`caption_safe_zone=true` |
| 音频轨 | 16 条 Edge-TTS `zf_xiaoxiao` 旁白（v21 开头重设计，run `zaoling-microbeats-edge-zf-xiaoxiao-redesign-v21f`，speed 1.10）+ 14 拍真实交互人声（s03a/s04a/s04b/s05a/s05b/s05d/s06b/s07a/s07b/s07c/s09a/s09b/s09c/s10a）+ 1 拍真板画面/环境声（s05c），所有真声拍零 TTS 桥接、无叠音；仅用户语音匿名化 ~1.21×；小灵/板端回答保留原声 1.0× + 原创 BGM/ducking；详见 `data/audio_real_voice_replacement_s09_v4_20270101.json`（v3 为历史基线） |
| av_offset_ms | 未提供（未知） |
| 场景检测 | 自动场景检测仍仅识别 2 大段；按 `data/showcase_film_20261228.json` 重建 31 拍 manifest（`.vxo/ingest/base_manifest_v21.json`，显式主蓝图）并 re-ingest |

31 拍总长 179.163s（原 32 拍中的 s02a 已并入 s01b）；**MOTION MIMIC 0 条**（原 s09a–d 17.5s 已换为 s09a 饮食记忆问答 raw d7cb + 同源板屏 B-roll、s09b 巡检模式 raw 223344、s09c 连续换菜/开始教学 raw 234535、s09d 真实板端语音界面截图 + 自动返回原模式说明）。15 拍真实原声：s03a–c 真板巡检 `02.mp4`；s04a 手动巡检语音+手机补拍 `10_manual_patrol_voice.mp4`；s04b 真手机飞书巡检告警 `09_manual_patrol_merge.mp4`；s05a–c 真板 danger 红屏 → 真飞书推送 → 设备旁语音确认 `04a_danger_board / 04b_danger_push / 05_danger_ack`（s05a/b 叠真实用户 15 秒升级讲解 `10_danger_voice.m4a`）；s05d 真板语音模式 `03.mp4`；s06b 推荐菜 `10_cook_recommend.mp4`；s07a 分步教学+暂停计时 `10_cook_timer_voice.mp4`；s07b/s07c 真板任务挂起/恢复 `07c_suspend_resume.mp4`；s10a 管理台恢复/哈希校验 `08_a.mp4` + `10_admin_voice.m4a`（同源手机录像，非同帧同步）。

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

### 5.1 30 拍轮蓝图 Before/After 对照（2026-12-28，历史）

| 蓝图模块 | 优化前（12 场） | 优化后（30 拍成片） | 变化 / 状态 |
|---|---|---|---|
| 视频类型 | product_demo / mixed / 1–5 分钟 | 同左 | 保持一致 |
| Timeline | 12 scenes · 160.50s | 30 scenes · 160.50s / 3851 帧 | scenes 12→30（+18）· 时长不变 |
| Audio | voice+music · ducking 12/12 · -14.9 LUFS | edge-tts-local `zf_xiaoxiao` 30/30（overflow=0）+ 原创分层 BGM ducking 30/30 · -14.12 LUFS · TP -1.27 dBTP | 旁白换神经 TTS；BGM 从极弱 pad 换可闻的分层配乐并 sidechain ducking；消除 robotic_tts_provider |
| Scripts | VO 12 / 屏幕字 12 / 字幕 12 | VO 30 / 屏幕字 30 / 字幕 30 | 全部按 micro-beat 重排 |
| Scenes text+prompt | 12/12 | 30/30 | 每拍一条视觉改写 prompt |
| Storyboard | 12 镜 | 30 镜 | 保留原 12 场边界，场内微切 |
| Showcase 关键点 | 8 个 explicit | 8 个 explicit | 覆盖不变 |

### 5.2 30 拍轮 VXO-Loss 实测（vxo-loss/1.1 口径，2026-12-28 音频修复轮，历史）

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

### 5.3 音频修复轮（2026-12-28，30 拍轮；32 拍沿用同 TTS/BGM 链并重混）

**问题根因**：旧构建 `make_tts_micro()` 调 macOS `say -v Tingting`（系统 TTS，机械感/语境不合）且 `base.make_music_bed()` 只有峰值约 -30dBFS 的 ambient pad，`volume=1.0` 混合后几乎听不到 BGM。

**修复内容**：
1. **神经旁白**：全部 29 句改用本机 `edge-tts-local`（`http://127.0.0.1:8882`）音色 `zf_xiaoxiao`（`zh-CN-XiaoxiaoNeural`, speed 1.10），经 `vxo_tts.py --strict-fit` 逐句合成，`tts_manifest.json` 记录 `provider=edge-tts-local`、29 句、`overflow_count=0`；VO 起始 `+0.06s`、句尾余量 `0.03s`。不再调用、也不回退到系统 TTS。
2. **口语文案压短（6 句）**：s01a「一个 Agent，帮你打理厨房。」2.62s；s01b「巡检、烹饪、语音，都会。」3.07s；s04c「补图页把巡检补拍和补充食材分开。」3.60s；s09b「顺着当前上下文答。」2.23s；s10a「每个动作都有验证和带图事件，写进 SHA-256 哈希链，能回看、复核、导出。」7.20s；s12a「灶灵，三技能厨房 Agent。」2.86s。s01 时长由 2.9+3.1 调为 2.8+3.2（总长仍 160.5s，hook 仍 ≤3s）。
3. **原创分层 BGM**：新增 `scripts/showcase_music.py` 确定性生成 160.5s、96 BPM、D 大调 8 小节循环配乐（warm pad + felt keys + 八分 arp pluck + round bass + soft kick + shaker + 轻 rim + bell + reverb/delay），开头 6s 轻入、结尾 9s 淡出；试听 bed 实测 -16.9 LUFS / -4.0 dBFS。
4. **混音**：VO 拉到 -16 LUFS（+3.7dB）、BGM 预混 -20.5 LUFS（-3.6dB），`sidechaincompress`（threshold=0.022, ratio=4, attack=18ms, release=420ms）在旁白下压低 BGM，再静态校准并 limiter（`level=false`）到目标 -14 LUFS / ≤-1 dBTP。成片实测 **-14.12 LUFS / -1.27 dBTP**；旁白间隙实测 BGM 约 -19.2 dB mean volume（可闻但不抢话）。
5. **VXO 复测**：重新 `ingest → loss`（vxo-loss/1.1），`L_VXO=0.0757`、`grade=healthy`、`gate=PASS`、`coverage=0.9955`、`E1-measured`；`audio_design` 无 `robotic_tts_provider` / `voice_scene_mismatch` 告警，`technical` 全 1.0。

**音频产物**：
- 构建脚本：`scripts/build_showcase_film_microbeats.py`（Edge-TTS 客户端调用 + TTS manifest 校验/复用 + `mix_audio_master()`）
- BGM 生成器：`scripts/showcase_music.py`
- 正式 TTS run：`.vxo/tools/tts/zaoling-microbeats-edge-zf-xiaoxiao/`（29 个 wav + `tts_manifest.json`），输入 `.vxo/tools/tts/lines_microbeats_zaoling.json`
- 字幕：`video/zaoling_showcase_20261228.zh.srt`（按新 VO 时长与 +0.06s 起点重写）
- 接触表：`video/storyboard_showcase_contact_sheet_20261228.png`（重渲后重新生成）

### 5.4 32 拍成片 VXO 复测（2026-12-30，当前读数）

| 指标 | 30 拍旧片（历史，vxo-loss/1.1） | 32 拍当前片（vxo-loss/1.2） | 说明 |
|---|---:|---:|---|
| 时长 / 帧数 / 大小 | 160.5s / 3851 / 32,789,441B | 175.875s / 4221 / 37,126,975B | 新增 2 拍 + 改拍；SHA `07cb3b40…` |
| L_VXO | 0.0757 | **0.0863** | v13 当前成片实测；不同引擎/时间线不直接视为回归 |
| L_top | 0.0545 | **0.0540** | 32 拍新片 |
| L_bottom | 0.0968 | **0.1024** | 32 拍新片 |
| gate / grade | PASS / healthy | **PASS / healthy** | 未降 |
| coverage / evidence | 0.9955 / E1-measured | **0.9955 / E1-measured** | 未降 |

新片 `vxo-loss/1.2` 逐维度 loss：idea_strength 0.2324、promise_clarity 0.0450、hook_strength 0.0191、story_arc 0、pacing_retention 0.0422、proof_truth 0.0104、cta_end 0.1425、platform_fit 0、audio_design 0.0234（权重后各贡献见 `.vxo/loss/loss.json`）；tech loss 0.0 / coverage 0.94，残余 info 仅结尾 5.4s；材料重复率 0.125（4 次复用、13 未用素材），无素材场景 0。32 拍全部使用真实素材/真实 live 页面/真实板端语音界面截图，MOTION MIMIC 0 拍。

产物已同步：`.vxo/ingest/manifest.with-evidence.json`（32 beats / 175.875s / 50 resources；audio v2 终稿）、`.vxo/loss/loss.json`、`.vxo/loss/report.md`、`.vxo/optimize/optimized_manifest.json`、`.vxo/optimize/after_loss.json`、`.vxo/optimize/after_report.md`、`.vxo/optimize/storyboard.md`、`.vxo/optimize/blueprint.md`、`.vxo/optimize/changes.json`；评审包已重新 export（`final.mp4` 与主成片 SHA 一致）。旧 30 拍过程与评审包备份在 `.vxo/*_30beats_20261228.*` 与 `.vxo/final_backup_30beats_20261228/`（gitignored）。

## 6. 诚实边界与缺口（不得越界宣称）

- F5 成片 `pending=0`（`review_packet.py --strict` PASS）：32 拍使用真实素材/真实 live 页面/真实板端语音界面截图，0 拍 MOTION MIMIC；真板巡检 `02.mp4`、真板 danger 链 `04a_danger_board / 04b_danger_push / 05_danger_ack`、真板语音模式 `03.mp4`、真板任务挂起/恢复 `07c_suspend_resume.mp4`、s09a–c 真实原声裁切均已接入；仍披露 s05a 手机录像未拾取板端喊话。
- 语音问答自动返回原模式；仅顺序多轮 + QA USB 近端打断已验证；旁白/字幕不得宣称「随时打断」。
- 手机远程确认未上线：`/control` 仅查看/控制。
- 营养示例数据 ±30% 非医疗建议，只记确认餐次；旁白保留边界句。
- live 管理台 1558 条审计记录与 5 条照片不一致标红保留在画面，不剪切隐藏。
- W6 24h soak 已停、未满 24h（2027-01-01 07:40:36 → 18:00:58 CST，约 10h20m / 3641 样本；0 重启 / 0 管理台失败 / 0 stale），不宣称 PASS；省电默认 30/90 参数 212.87s / 2 轮长测保留，无功率计不写瓦数。

## 7. 产物位置

- 成片：`video/zaoling_showcase_hybrid_draft_20261228.mp4`（175.875s / 4221 帧 / 37,126,975 bytes / SHA-256 `07cb3b40f6fa8a979acbbc48b8e0425b969f007e61cc818c385e0da5dc07b910`）
- 字幕：`video/zaoling_showcase_20261228.zh.srt`（32 条）
- 接触表：`video/storyboard_showcase_contact_sheet_20261228.png`（6×6 / 32 拍）
- Metadata：`data/showcase_film_20261228.json`
- 构建脚本：`scripts/build_showcase_film_microbeats.py` + `scripts/build_showcase_film.py` + `scripts/showcase_music.py`
- 过程区（gitignored）：`.vxo/`
  - 基线 manifest：`.vxo/manifest.json`
  - 实测证据：`ingest/evidence.json`、`ingest/inventory.json`、`ingest/manifest.with-evidence.json`（32 beats / 50 resources）、`ingest/beat_frames_32/`
  - 分类与蓝图：`blueprint/classification.*`、`blueprint/audit.md`、`blueprint/comparison.md`
  - 基线 loss：`loss/before_report.md`、`loss/before_loss.json`
  - 实际 After loss（当前 32 拍，`vxo-loss/1.2`）：`loss/report.md`、`loss/loss.json`、`optimize/after_report.md`、`optimize/after_loss.json`
  - 音频 TTS 产物：`tools/tts/zaoling-microbeats-edge-zf-xiaoxiao/`、`tools/tts/lines_microbeats_zaoling.json`
  - 优化 manifest / 故事板 / 蓝图 / 改动：`optimize/optimized_manifest.json`、`optimize/storyboard.md`、`optimize/blueprint.md`、`optimize/changes.json`
  - 自动方案反例：`optimize/*.auto_rejected.*`
  - 30 拍旧轮备份：`.vxo/*_30beats_20261228.*`、`.vxo/final_backup_30beats_20261228/`（gitignored）；基线备份 `.vxo/baseline/`
- 评审包：`final/zaoling-showcase-vxo-audit-20261228/`（含成片、storyboard、blueprint、report、manifest、changes、provenance、README；`final.mp4` SHA 与主成片一致）
- 本审计文档：`docs/VXO-AUDIT-SHOWCASE-2026-12-28.md`
