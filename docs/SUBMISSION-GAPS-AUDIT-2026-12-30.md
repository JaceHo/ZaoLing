# 灶灵 ZaoLing · 投稿缺口/复审总表（2026-12-30 创建 · 2027-01-01 历史快照）

> **HISTORICAL SNAPSHOT**：当前唯一状态真源是 [`SUBMISSION-READINESS-2027-01-01.md`](SUBMISSION-READINESS-2027-01-01.md)，当前提交入口是 [`SUBMISSION.md`](SUBMISSION.md)。本文件仅保留 2026-12-30→2027-01-01 的审计轨迹，后续不再作为“最新缺口”的入口。

> **2027-01-01 audio privacy fix v7（历史基线 audio v7，已被 v9 取代；优先于以下更早历史正文）**：按用户 00:50 截图定位，真正混入的其他家人聊天声在 s05a 口播源 `10_danger_voice.m4a` 约 2.10–2.72s（raw 222659 约 4.95–5.52s，约 260–294Hz 高基频声，位于「离开厨房模式」与「灶台还热的话」之间）；v7 在 s05a 把 2.10–2.72s 替换为 `05_danger_ack.mp4` 5.20–5.82s 干净环境底噪（0.62s），保留 0–2.10s 与 2.72–3.10s 用户讲解（匿名化 ~1.21×），s05b 不变。v6 误判的 s03a 环境底保持干净底噪 12.0–14.3s（不回滚），s05c「确认在场」两次用户语音仍全部移除（仅保留 danger 红屏→绿框画面 + 干净环境声 5.2–6.7s + 7.0–11.8s）。v7 终稿 14 拍真实交互人声（s05a 已去家人声）+ 1 拍真板画面/环境声（s05c）+ 17 拍 Edge-TTS，仅用户语音匿名化 ~1.21×、小灵/板端原声 1.0×，最终混音无家人聊天声、无重复确认人声；记录 `data/audio_privacy_fix_v7_20270101.json`。**CTA v5 品牌片尾重设计**：s12a/s12b 改为 `brand_outro` 居中品牌片尾（居中 App 动态图标 960,290 + 唯一 CTA 卡与 URL；s12b 6.0s，口播“开源仓库在 GitHub：JaceHo 斜杠 ZaoLing，搜灶灵也能找到。”，不再说“或看屏幕上的网址”）。终稿 `video/zaoling_showcase_20261230_final.mp4`（178.403s / 32 拍 / 1920×1080 / 24fps / 37,641,666B / SHA-256 `8dc3cd6ffdb4c154d7939e9bd7c7991308675d46a3d93606afa588da93af221c`；-14.6 LUFS / -2.0 dBTP）。14 拍真实交互人声（s03a/s04a/s04b/s05a/s05b/s05d/s06b/s07a/s07b/s07c/s09a/s09b/s09c/s10a）+ 1 拍真板画面/环境声（s05c）+ 17 拍 Edge-TTS `zf_xiaoxiao` 旁白；所有真声拍零 TTS 桥接、无叠音；仅用户语音匿名化 ~1.21×，小灵/板端回答保留原声 1.0×。**0 拍 MOTION MIMIC**：原 s09a–d 4 拍 17.5s 示意已全部替换为真实原始素材——s09a 7.5s 饮食记忆问答（raw d7cb 原声 + 同源 61.0–68.5s 真板屏 B-roll 显示「饭团刚做好…趁热吃」）、s09b 3.65s 巡检模式切换（raw 223344）、s09c 5.7s 连续换菜+开始教学（raw 234535）、s09d 3.8s 真实板端语音界面截图 + 近端输入路径支持随时打断说明卡。VXO 对 v7 终稿重测 `L_VXO=0.0862` / `gate=PASS` / `coverage=0.9955`。记录 `data/audio_real_voice_replacement_s09_v4_20270101.json`；旧 v3 174.703s / 16dc9620… 为历史基线。审计包 `final/` 与 `attic/` 仅本地保留、gitignore；W6 v2 24h soak 运行中（非 PASS）。

## 2027-01-01 08:10 复审（历史，保留轨迹）

> 复核命令（当前 audio v2.1 重跑）：`review_packet.py --strict` → **PASS · tests=2312 · pending=0 · fail=0**；`claims_lint.py` → **PASS（19 files / 0 violations）**；`pytest tests -q` → **2241 passed / 71 skipped / 0 failed**；`submission_link_check.py --online` → **PASS（0 broken）**。
> 终稿：`video/zaoling_showcase_20261230_final.mp4`（32 拍 / **175.875s** / 1920×1080 / 24fps / 35,375,007B / SHA-256 `419dd2710d8a6781825b5df4ee5947abde4e52c037a45a9fd6cfdefc7b2325b1`；32 条 SRT；s05a-c 真 danger 红屏 → 真飞书推送 → 语音确认链；2027-01-01 audio v2.1 已恢复 s03a/s05c/s05d/s07b/s07c 真实交互原声（s03a：用户「自动巡检」→ 小灵「好，马上开始巡检」；仅用户语音匿名化 ~1.21×；小灵/板端回答保留原声 1.0×；29 条 Edge-TTS `zf_xiaoxiao` 旁白/桥接）；-14.4 LUFS / -1.3 dBTP；s09a-d 4 拍 MOTION MIMIC 共 17.5s）。
> 一句话：**成片已完成 audio v2 重渲并可交；剩下不是“再剪片”，而是材料同步完成后的 git push、投稿动作和 1 天后的 soak 终态。**

| 方面 | Why | Current | Need what |
|---|---|---|---|
| **终稿视频（audio v2.1）** | 必交演示视频（≤3min，真实闭环 + 真实交互原声） | ✅ 已重渲封版：175.875s / 1080p / 32 拍 / 35,375,007B / SHA `419dd271…`；`review_packet.py --strict` PASS（tests=2312 / pending=0 / fail=0）；s03a/s05c/s05d/s07b/s07c 接入真实原声（s03a：用户「自动巡检」→ 小灵「好，马上开始巡检」，用户语音匿名化、小灵原声 1.0×、用户笑声省略；仅用户语音匿名化 ~1.21×；小灵/板端回答保留原声 1.0×；s05c 剪 1.8s 无声等待、s05d 7.4s 为小灵原声回答+用户致谢、s07b/s07c 真人口令+小灵原声应答+短 TTS 桥接）；其余 29 拍 Edge-TTS `zf_xiaoxiao` 旁白 + BGM；s05a-c 真 danger 链；s09a-d 4 拍 MOTION MIMIC（17.5s / 9.9%） | 无需重剪/重拍；公开边界：s05d 窗口不含更早唤醒/提问、s05a 手机录像未拾取喊话；若想彻底去掉示意，补 P1 `06_usb_barge.mp4` 后重渲（非阻塞） |
| **VXO 评审包 / 一致性** | 投稿包内不能混入旧片 | ✅ 已对当前终稿 `419dd271…` 重跑 `vxo ingest + loss + export`：L_VXO=0.0862 / L_top=0.0554 / L_bottom=0.1171 / gate=PASS / coverage=0.9955 / E1-measured；`final/zaoling-showcase-vxo-audit-20261228/final.mp4` 与 `provenance.json` 已同步终稿 SHA；`storyboard.md`/`blueprint.md` 仍含 12-30 旧 warn 文本，文档已标注只作技术/结构留档 | 无需再动；**提交主材料是终稿视频 + strict 报告**，不要拿 VXO 当正式评审结论 |
| **音频匿名化记录** | 恢复真实原声同时必须保留隐私处理证据 | ✅ `data/audio_anonymization_audiov2_20270101.json` 已升级 v2.1：逐拍源文件 SHA/窗口/剪辑披露/speaker-aware 分段（仅用户语音 ~1.21×，小灵/板端回答 1.0×）/ASR 与音高核验；新增 `data/audio_speaker_split_revision_20270101.json`；`data/privacy_anonymization_20261230.json` 终稿与 03/07c/05_danger_ack 条目已同步；metadata `voice/real_audio` 已同步 | 无需再动；公开口径不得写成“原始未处理原声” |
| **GitHub 公开仓库** | 必交“提示词+Skill+配置+日志样本”，评委点链接看最新 | ✅ audio v2 + 2027-01-01 CTA/动态图标修订（脚本/终稿/metadata/SRT/接触表/VXO 包/文档）已随本提交 push 到 `github/main`；未提交 `data/golden_path.dev.jsonl` 与 `.wrangler/` | 公开 README 已显示 `419dd271…` 与 175.875s；提交前可用公开链接再确认一次 |
| **旧说明文档** | 评委/自己按旧稿会拿错 hash 或旧口径 | ⏳ 本轮正在同步 README / SUBMISSION / CHEATSHEET / SHOTLIST / SHOWCASE / VXO / FORM ANSWERS / DEMO-SCRIPT / CRO / shots README 顶部与关键表；旧正文保留为历史 | 以本表与各文档顶部 2027-01-01 横幅为准；`ecaf20c8…` / 35,253,994B / 175.875s / 32/32 TTS 均为旧口径 |
| **投稿问卷 / 回执** | 没提交就没有成绩 | 🟡 逐项答案已备好：`docs/SUBMISSION-FORM-ANSWERS-20261231.md`（已更新 audio v2 终稿 SHA/时长/原声说明）；仍未提交，无回执截图；截止 2027-01-15，目标 2027-01-10 | 你填【姓名/联系方式/授权与传播选项】→ 按答案表提交 → 回执截图存 `~/cowork/scratch/pinecam-spark/` → 看板 `t_bc46ac5e` 标 submitted |
| **P1 · `06_usb_barge.mp4`** | s09a-d 仍是 MOTION MIMIC；多轮/USB 近端打断只有示意 | ❌ 真板素材仍缺；内置麦声学打断 2026-12-27 未通过；只能走 QA USB 近端 | 非阻塞；不补就保留 s09 的示意标注 |
| **P1 · 手动巡检多图合并** | s04b 仍是流程示意 + live 截图 | 🟡 干净候选已有 `video/shots/09_manual_patrol_merge.mp4`（8.7s / 1080×1920 / 手机飞书消息全屏，裁掉手和头像），未接入终稿 | 非阻塞；决定接入 s04b 重渲或作为补充材料，不冒充已在主片里 |
| **P1 · `08_a.mp4` 证据链动态** | s10a 仍是管理台静态截图 + 流程卡 | 🟡 素材已处理未接入：`08_a.mp4`（9.93s / 1080p / 静音无真人），s10a 尚未替换 | 非阻塞；不接入不影响 strict |
| **W2 真实厨房 6 场景** | 终评“真机评测”加分项 | 🟡 72 帧严格采集 READY + 真板 qa 预测：`risk_accuracy=0.7083`、`unknown_rate=0`；空灶/沸腾/人进出/弱光/水槽各 12/12 safe，明火离人只剩 3 danger + 2 warn + 7 safe 漏报；限制：板端沸腾无白汽、人进出 07/10 头部马赛克、弱光噪点 | 按“带限制的严格 W2 证据”如实披露，不能写成已通过 |
| **W6 24h soak** | 成熟度硬证 | 🟡 **2027-01-01 07:40:36 已重起 v2 24h（RUNNING，不是 PASS）**：`zaoling-soak24h-20270101-v2.service`，预计 2027-01-02 07:40:36 结束；`data/board_soak_24h_20270101_v2_start.json`，板端 `board_soak_24h_20270101_v2.json/.jsonl/.log`。启动验证：4 样本、app PID 3428 稳定、0 restarts、mem avail 127–141MB、AX_POOL 17/64、board_state age 1.7s、stale=0。旧 12-31 轮 WARN→后台 9h FAIL 已作废 | 24h 窗口内不部署/不拍摄/不重启 launcher；到 2027-01-02 07:40:36 后拉终态 JSON 验 `verdict=PASS`、duration≥86400、restarts=0、console fail=0、stale=0、trace_stale=0；未出终态前不写 PASS |
| **省电 / 瓦数** | 省电证据不能只写 10.91s | 🟡 默认 30/90 复测 212.87s 已有；v2 24h soak 同步采电池容量/电压作放电代理（启动 100% / 4.18V / Discharging）；板子无 current/power 传感器 | 终态报“24h 电池掉电百分比（非瓦数）”；若必须写瓦数，只能外接 USB 功率计 |

### 历史 2026-12-31 22:40 复审（保留作对照）

> 复核命令与旧终稿（`ecaf20c8…` / 175.875s / 35,253,994B / 32/32 TTS）口径如下；最新状态见上表。

| 方面 | Why | Current | Need what |
|---|---|---|---|
| **终稿视频** | 必交演示视频（≤3min，真实闭环） | ✅ 已封版：175.875s / 1080p / 32 拍 / SHA `ecaf20c8…`；`review_packet.py --strict` PASS（tests=2312 / pending=0 / fail=0）；s05a-c 真 danger 链已接入；4 拍 s09a-d 为带内部标注的 MOTION MIMIC（17.5s / 9.9%） | 无需重剪/重拍；若想彻底去掉示意，补 P1 `06_usb_barge.mp4` 后重渲（非阻塞） |
| **VXO 评审包 / 一致性** | 投稿包内不能混入旧片 | ✅ 已对当前终稿 `ecaf20c8…` 重跑 `vxo ingest + loss`：L_VXO=0.0862 / gate=PASS / coverage=0.9955；`final/zaoling-showcase-vxo-audit-20261228/final.mp4` 与 `provenance.json` 已同步为终稿 SHA；两个旧 30 拍 web 预览已移入 `attic/`；VXO 文档已标注“s05 文本沿用旧 manifest，只作技术/结构复测留档，不作为投稿主材料” | 无需再动；**提交主材料是终稿视频 + strict 报告**，不要拿 VXO 当正式评审结论 |

| **GitHub 公开仓库** | 必交“提示词+Skill+配置+日志样本”，评委点链接看最新 | ✅ 已 push：`github/main` 已同步到 2026-12-31 收口 HEAD（含终稿 danger 链、W2、soak 修复、VXO 同步、问卷答案）；已复核 README / REVIEW-PACKET / 终稿视频 / 问卷答案 raw URL 全 200 | 提交前用公开链接确认 README 已显示 `ecaf20c8…`；以后改动记得再 push |
| **旧说明文档** | 评委/自己按旧稿会拿错 hash 或旧口径 | ✅ 已给 `docs/SUBMISSION.md`、`docs/SUBMISSION-CHEATSHEET.md`、`video/SHOTLIST.md`、`docs/VXO-AUDIT-SHOWCASE-2026-12-28.md` 顶部加 12-31 复审横幅（旧正文保留为历史）；`review_packet.py` 的 W3 硬编码 PENDING 已改为真实状态（现显示“视频已就位 / PASS”） | 无需重写全文；对外引用以本表与顶部横幅为准。`data/showcase_film_20261228.json` limitations 仍是旧描述，仅内部元数据，不影响闸门 |
| **投稿问卷 / 回执** | 没提交就没有成绩 | 🟡 逐项答案已备好：`docs/SUBMISSION-FORM-ANSWERS-20261231.md`（按当前问卷字段逐项写好，含限制口径）；仍未提交，无回执截图；截止 2027-01-15 | 你填【姓名/联系方式/授权与传播选项】→ 按答案表提交 → 回执截图存 `~/cowork/scratch/pinecam-spark/` → 看板 `t_bc46ac5e` 标 submitted |

| **P1 · `06_usb_barge.mp4`** | s09a-d 仍是 MOTION MIMIC；多轮/USB 近端打断只有示意 | ❌ 真板素材仍缺；内置麦声学打断 2026-12-27 未通过；只能走 QA USB 近端 | 非阻塞。要补：接 QA USB 麦拍 ≥15s 连续 2–3 轮并中途打断，标注“QA USB 近端，不是内置麦”；不补就保留 s09 的示意标注 |
| **P1 · 手动巡检多图合并** | s04b 仍是流程示意 + live 截图 | 🟡 干净候选已有：`video/shots/09_manual_patrol_merge.mp4`（8.7s / 1080×1920 / 手机飞书消息全屏，裁掉手和头像，无水印/token），**未接入终稿** | 非阻塞。决定接入 s04b 重渲，或作为单独补充材料交付；不要冒充已在主片里 |
| **P1 · `08_a.mp4` 证据链动态** | s10a 仍是管理台静态截图 + 流程卡 | 🟡 素材已处理未接入：`08_a.mp4`（9.93s / 1080p / 静音无真人），s10a 尚未替换 | 非阻塞。接入 s10a 重渲或留作补充；不接入不影响 strict |
| **W2 真实厨房 6 场景** | 终评“真机评测”加分项 | 🟡 72 帧严格采集 READY + 真板 qa 预测：`risk_accuracy=0.7083`、`unknown_rate=0`；空灶/沸腾/人进出/弱光/水槽各 12/12 safe，**明火离人只剩 3 danger + 2 warn + 7 safe 漏报**；限制：板端沸腾无白汽、人进出 07/10 头部马赛克、弱光噪点 | 需要你定最终口径：作为“带限制的严格 W2 证据”如实披露，还是只作补充证据；**不能写成已通过**。除非要提高分数，暂不必重拍 |
| **W6 24h soak** | 成熟度硬证 | 🟡 **2027-01-01 07:40:36 已重起 v2 24h（RUNNING，不是 PASS）**：`zaoling-soak24h-20270101-v2.service`，预计 2027-01-02 07:40:36 结束；`data/board_soak_24h_20270101_v2_start.json`，板端 `board_soak_24h_20270101_v2.json/.jsonl/.log`。启动验证：4 样本、app PID 3428 稳定、0 restarts、mem avail 127–141MB、AX_POOL 17/64、board_state age 1.7s、stale=0。旧 12-31 轮 WARN→后台 9h FAIL 已作废（`data/board_soak_24h_20261231_incident_2254.json`） | 24h 窗口内不部署/不拍摄/不重启 launcher；到 2027-01-02 07:40:36 后拉终态 JSON 验 `verdict=PASS`、duration≥86400、restarts=0、console fail=0、stale=0、trace_stale=0；未出终态前不写 PASS |

| **省电 / 瓦数** | 省电证据不能只写 10.91s | 🟡 默认 30/90 复测 212.87s 已有；v2 24h soak（2027-01-01 07:40:36 起 RUNNING，预计 2027-01-02 07:40:36 结束）同步采电池容量/电压作放电代理（启动 100% / 4.18V / Discharging）；板子无 current/power 传感器 | 终态报“24h 电池掉电百分比（非瓦数）”；若必须写瓦数，只能外接 USB 功率计，软件测不出 |
| **隐私 / 口径** | 不得出现真人可识别图像/声音 | ✅ `claims_lint` 0 违规；03/04a/04b/05/07c/danger 链人声已变调；04b 手机屏裁切无手/头像/token；W2 07/10 已马赛克 | 无需新做；唯一已知限制：04a 真板喊话未被手机麦克风拾取（板端日志 + 用户现场确认 + 侧卡注），除非终评要求录像音轨可听，才补近距离版 |

## 2026-12-30 23:26 历史结论（以下保留作存档）

> 对象：`/Users/jace/code/zaoling` 当前工作树。
> 结论：**P0 F5 已闭环，`review_packet.py --strict` PASS（pending=0 / fail=0 / tests=2308）**。
> 终稿：`video/zaoling_showcase_20261230_final.mp4`（32 拍 / 175.875s / 1920×1080 / SHA `ecaf20c8…`）；s05a=`04a_danger_board.mp4`、s05b=`04b_danger_push.mp4`、s05c=`05_danger_ack.mp4`。

## 剩余素材/验证 Re-audit 表（方面 | Why | Current | Need what）

| 方面 | Why | Current | Need what |
|---|---|---|---|
| **P0 · `04a_danger_board.mp4`** | F5 硬闸：true danger 红屏 + 喊话；缺它 strict 不过 | ✅ **已接入终稿**：`04a_danger_board.mp4` 16.0s / 1080p，源 214730 的 67–83s；安全→danger 红屏；板端 `events.jsonl` 21:42:05 `actions=[screen_alert,voice_callout,push]`、`audit.jsonl` 21:42:21 `feedback.cue=danger` / `voice=巡检发现 1 处需要留意：灶台锅具干烧风险`，21:42:47 语音确认；**用户现场确认听到喊话并已确认**。限制：手机录像 70–76s 只有约 -44dB 底噪，喊话未被手机麦克风拾取；成片侧卡注“板端 voice_callout 记录”，不冒充录像可听 | **不用补拍**（按用户确认 + 板端日志口径）；除非终评强制要求录像音轨可听喊话，才补一条近距离响度版 |
| **P0 · `04b_phone_push.mp4`（danger 版）** | F5：真实手机单向收到 danger 推送 | ✅ **已补齐并接入 s05b**：`04b_danger_push.mp4` 8.0s / 1080×1544 / 30fps，源 leftover `222659_518` 40.0–43.85s 慢放 2.078×；可读“灶灵·巡检告警 / 位置：厨房 / 隐患：风险danger：离开厨房期间无人看管，灶台仍热（视觉判断，非实测温度）/ 置信度：高 / 请及时查看。+ 现场图 / 10:19 PM”；手机屏裁切无手、无个人头像、无手机号/token；原解说丢弃为静音轨；只拍单向通知 | **不用补拍** |
| **P0 · `05.mp4`（danger 版）** | F5：true danger 下设备旁语音/触屏确认 → 降级 | ✅ **已接入终稿 s05c**：`05_danger_ack.mp4` 22.0s / 1080p，源 214730 的 88–110s；danger 红屏 → 屏框变绿“已确认在场（90s 内有效）”；板端 audit 21:42:47 `feedback.source=voice`（before alert=true → after alert=false）；人声已变调 1.12×；s05c 取 4.5s 起展示红屏→语音确认→绿框 | **不用补拍** |
| **P0 · `02.mp4`** | 巡检全 [OK] 真板动态 + 语音交互 | ✅ 已完成并匿名化：15.5s / 1080p / SHA `dc5b62e0…`（以 `data/shot_02_processing_20261229.json` 为准）；源 204856；已接 s03a–c；2027-01-01 音轨重建为 speaker-aware：用户「自动巡检」与笑声 1.12×，小灵「好，马上开始巡检」保留原声；成片 s03a 接入真实交互（用户语音累计 ~1.21×、小灵原声 1.0×、用户笑声省略） | **不需要重拍** |
| **P1 · `03.mp4`（小灵唤醒+记忆）** | 终评加分：唤醒 + 有记忆汇报 | ✅ 已完成并匿名化：24.0s / 1080p / SHA `d90b9d43…`；源 213245；小灵唤醒→问「今天厨房怎么样」→回答 +「最近话题 食材 16 样」；仅用户语音变调 1.12×，小灵回答保留原声 1.0×；已接 s05d | **不需要重拍**；“设备主动播报「今天厨房一切正常」”仍是可选加分，未拍 |
| **P1 · `06_usb_barge.mp4`** | 语音多轮 / USB 近端打断证据；s09a–d 仍 4 拍 MOTION MIMIC 17.5s | ❌ 仍缺；内置麦打断 12-27 未通过，只能走 QA USB 近端；本轮 4 个 leftover 均不含 USB 近端打断 | ≥15s 真板实拍：接 QA USB 麦，连续 2–3 轮问答并中途 USB 打断，屏幕出现「你问 / 灶灵回答」；标注“QA USB 近端，不是内置麦” |
| **P1 · `08_a.mp4`** | 证据链动态展示；s10a 仍静态管理台+流程卡 | ✅ 素材已处理未接入：`08_a.mp4` 9.93s / 1080p / SHA `ceb6701e…`；手机翻拍管理台，裁切/稳像/降噪，静音无真人；s10a 尚未换 | 可选接入 s10a（需改 layout/时长，不阻塞 strict） |
| **P1 · 手动巡检多图合并** | 可选加分：真板手动补拍/多图合并 | ✅ **已重裁干净候选**：`09_manual_patrol_merge.mp4` 8.7s / 1080×1920 / 30fps，源 `223344_636` 220.0–228.7s 手机飞书消息全屏近景（已避开 100–175s 手机操作/私人聊天）：手动巡检补拍提示 +「灶灵·巡检告警」位置厨房 / 隐患：电源插座及插排靠近水槽，存在进水漏电风险 / 置信度中 / 画面中未见人 / 建议插排移离水槽或加防水盒 / 请及时查看 + 水槽现场图；crop=350:640:25:170（避开顶部头像和右侧手）+ 去抖/降噪/锐化；无手、无个人头像、无手机号/token；人声变调 1.12×；源屏有反光 | **可选**：可直接作单独材料或按需接入新 beat；主成片 175.9s 已封版且 strict PASS，不塞新拍；若要电影级正对全屏可再补拍手机/板端结果 ≥8–10s |
| **终评 W2 · 真实厨房 6 场景** | 终评最高性价比；严格协议需固定机位 | ✅ **2026-12-31 固定机位已采满 6×12=72 帧，结构校验 READY，已跑真板 qa 视觉预测**：`data/w2_kitchen_strict_20261231/manifest.csv`、`capture_meta.json`、`data/board_dynamic_eval_real_kitchen_strict_20261231.json`、`data/w2_predictions_20261231.jsonl`；全部 640×480 JPEG、同场景连续 3s（gap 2–3s）、固定机位；`w2_kitchen_eval.py` → status=READY、errors=[]、warnings=[]、matched=72、`risk_accuracy=0.7083`、`unknown_rate=0`。限制（已如实写进 manifest note/capture_meta）：`沸腾蒸汽` 板端俯拍 640×480 **看不到明显白色蒸汽云**（手机侧拍佐证水剧烈翻滚，用户确认妥协采用，预测 12/12 safe）；`人进出` 第 07/10 帧含侧脸，按用户要求头部马赛克（原图仅本地私存）；`弱光逆光` 低光照噪点明显；真板 qa 预测：空灶 12/12 safe、沸腾 12/12 safe、明火离人 safe 7/warn 2/danger 3、人进出 12/12 safe、弱光 12/12 safe、水槽 12/12 safe（漏报集中在明火离人 7 帧） | W2 采集与预测已闭环、无需再拍；投稿表述必须带上述 3 条限制，不得写成“蒸汽明显/原图未修改”；是否把该 72 帧作为严格 W2 标签集由投稿人最终决定（当前只能称“固定机位 72 帧 + 已知限制”） |
| **终评 W6 · 24h soak** | 成熟度硬证；旧结果 FAIL 作废 | 🟡 **2027-01-01 07:40:36 已重起 v2 24h（RUNNING，不是 PASS）**：sampler `c99127e`（`board_state.json` 心跳豁免 audit 静默）+ watchdog `ee748fa`（开机 grace 45s + dead-threshold 2，修掉开机抢跑重启 launcher 导致 `VO init failed`/AX_POOL 泄漏卡死）；输出 `board_soak_24h_20270101_v2.*`，启动记录 `data/board_soak_24h_20270101_v2_start.json`；旧 12-31 轮已标 INVALIDATED，作废证据保留 | 24h 窗口内不部署、不拍摄、不重启 launcher；到 2027-01-02 07:40:36 后回拉终态 JSON 并验 PASS 条件；当前不得写通过 |
| **终评 · 新省电复测** | 省电不能只写 10.91s 短测 | 🟡 **默认 30/90 参数 212.87s 长测保留；24h 连续采样已并入当前 soak（RUNNING）**：`data/board_power_retest_default30_90_20261230.json`（2 轮、`timed_out=false`、触摸/语音均唤醒；预览 3.75→1.93→0.27fps、CPU 34.83→27.45→17.58%、首帧唤醒 563/621ms）；v2 24h soak 同步采 battery capacity/voltage（启动 100% / 4.18V / Discharging）+ CPU/RSS/console | 无硬件功率计：系统只有 `cw2015-battery` 的 capacity/voltage（无 current/power 节点），**不能写瓦数**；24h 终态用电池掉电百分比作放电代理，并如实标注“非瓦数”。24h soak 期间不得并行跑 power bench；若要瓦数需外接 USB 功率计 |

| **隐私匿名化（全材料）** | 所有投稿材料不得出现真人可识别图像/声音 | ✅ 已处理：`03`、`07c`、`05_danger_ack` 仅用户语音 pitch 1.12×（小灵/板端回答保留原声 1.0×）；`04a_alert_board`、`04b_phone_push`、`05`、`04a_danger_board` 人声旁白 1.12×；`04b_danger_push` 屏裁无手无头像/静音；`09_manual_patrol_merge` 屏裁+变调；旧草稿与旧 `final/` 快照音轨已变调；终稿已重渲 | 无需提供；后续补拍带真人声按同流程（变调/静音/裁切/遮手） |
| **终稿收口** | 去 `hybrid_draft` 名字并过 strict | ✅ `video/zaoling_showcase_20261230_final.mp4`：32 拍 / 175.875s / 1920×1080 / SHA `ecaf20c8dec11da28dfb8b4f13f8d3fda50f31b1da3e07b620cd8b9a5484e042`；`review_packet.py --strict` → **PASS · tests=2308 · pending=0 · fail=0**；旧 `hybrid_draft` 仅留历史快照 | 无需新素材；可选补 06、手动巡检、W2/W6/省电 |

## 本轮 leftover 处置记录（2026-12-30 22:50）

- `Weixin Videos2026-12-30_222659_518.mp4`（43.9s / 720×1280）→ **04b_danger_push.mp4**：40.0–43.85s 近景手机 danger 飞书消息，crop=720:1030:0:200 + 去抖/降噪/锐化 + 慢放 2.078× 到 8.0s；静音轨；无手、无个人头像、无手机号/token。
- `Weixin Videos2026-12-30_223344_636.mp4`（228.7s / 544×960）→ **09_manual_patrol_merge.mp4**（P1 候选，未接入主成片）：220.0–228.7s 手机飞书消息全屏近景（避开前段手机操作/私人信息），crop=350:640:25:170 避开顶部头像+右侧手，去抖/降噪/锐化，人声变调 1.12×；输出 8.7s / 1080×1920；内容为手动巡检补拍提示 + 巡检告警全文 + 水槽现场图。
- `316a90cb560730fce2225cfe5d185f91.mp4`：手机显示的是 **warn 水渍**，不是 danger 推送；与已有 04a_alert_board/04b_phone_push 重复，未用于 F5。
- `Weixin Videos2026-12-30_222647_692.mp4`：手机 danger 推送只在 0–2s 可读，随后切到板端且入镜手；时长不足，未用。
- 更早前 `Weixin Videos2026-12-30_214730_293.mp4` → **04a_danger_board.mp4 / 05_danger_ack.mp4**（已接 s05a/s05c）；板端日志证明 21:42:05 `voice_callout` + 21:42:47 语音确认，手机录像未拾取喊话电平。

## W2 续审结论（不变）

- 板端 `audit.jsonl` 1312 行，最新 2026-12-30 20:20:07；本地只读快照 1388 行 / 873 张照片；已扫 327 张 round 照片。
- 71 帧（空灶 12、沸腾 12、明火离人 12、人进出 12、弱光 12、水槽 11）结构校验 READY，但间隔/机位/蒸汽不满足严格采集；`predictions.status=NOT_RUN`。
- 严格 W2 只能固定松果 CAM 原机位重采 6×12=72 帧（连续 2–5s、640×480 JPEG 原图、manifest.csv）并跑预测；当前 71 帧可 wire 为候选池/真实厨房补证，不能 wire 成严格标签集。


## 23:00 再搜结论（Desktop / Downloads / 板端 / 运行资源）

- **W2 不能 wire 成严格标签集**：桌面与 Downloads 全部 leftover 仍是手机/真板/管理台录屏；唯一新看视频 `Downloads/Weixin Videos2026-12-30_210726_734.mp4`（63.0s / 720×1280）与桌面 `210844_319`、`212822_699` 同为 20,048,418B（管理台拍屏重复副本），不是 640×480 原图。板端 20:20 后新增 27 张 audit 照片中 26 张为 640×480、1 张手动巡检上传图 600×800（摘要写水槽风险，实际图为锅具近景）；内容仍是干烧近景/2 张广角厨房，无空灶/沸腾连续 2–5s 序列。裁剪/转码不能补成原图协议。
- **W6 可 wire 成“有效运行中”，不能 wire 成 PASS**：已把本地修复版 `board_soak.py` 部署到板端（旧脚本备份 `data/board_soak.py.bak-20261230`）并启动 24h；首个样本因启动时 audit 还是 22:25 的旧记录会记 stale，已清掉并等 23:06:40 新巡检写入后于 23:07:00 重新起跑，首样本 audit age=26.9s。运行期间禁止部署/重启 App、切 launcher 或跑 power bench；12-31 23:07 后拉最终 JSON。
- **省电可 wire 成“默认参数 3.5 分钟长测”，不能 wire 成 24h/瓦数**：`scripts/board_power_bench.py` 增加 `--timeout-sec`（默认 25s，旧短测不变；本次传 360），真板默认 `idle_dim_sec=30 / idle_sleep_sec=90` 跑完 2 轮（212.87s），触摸/语音均唤醒；不涉及功率计，仍不写瓦数。
- **未接入主成片**：以上均不影响已封版 175.875s 终稿与 strict PASS；W2/W6/省电仍按“真实缺口/运行中”披露，不冒充已通过。


## 23:26 新增：W2 严格采集工具已就绪

- 板端 `scripts/board_w2_capture.py`：固定机位、640×480 原图 JPEG（quality 90）、同场景连续 3s ×12 帧，含 6 场景标签/目标映射。
- Mac 端 `scripts/w2_capture_session.py`：停 launcher → 拍构图预览并用 `open` 给用户确认（必须同时看到灶台+水槽）→ 逐场景提示 → 自动拉回 `video/w2_frames/strict_YYYYMMDD/` → 生成 `manifest.csv` 并校验 640×480 → finally 恢复 launcher。
- 23:24 实测 1 帧预览：脚本输出 640×480 JPEG 正常，但当前预览满屏绿噪点、看不出灶台/水槽（需开厨房主灯并调整机位）；launcher 已恢复。`--dry-run` 通过。
- 夜间拍摄：5 个场景开厨房主灯；弱光逆光最后拍（关灯/背光）；沸腾/明火必须成人站在画面外一步内看守，拍完立刻关火；人进出避免正脸。

## 2026-12-31 21:16–21:55 · W2 固定机位 72 帧实采完成（已跑预测）

- 采集路径：板端 `/maixapp/zaoling/data/w2_capture_20261231/` → 本地 `video/w2_frames/strict_20261231/`（72 张入选；被否的 4 批沸腾尝试移入 `video/w2_frames/strict_20261231_rejected/`，未删）。`manifest.csv` 两份：`data/w2_kitchen_strict_20261231/manifest.csv`（入库）与本地图片目录；`capture_meta.json` 记录每场景首末时间/间隔/尺寸/压缩说明/隐私处理/文件 SHA256。
- 入选批次（全部 12 帧、640×480、连续 3s、同固定机位）：空灶 21:16:55–21:17:28；水槽线缆干扰 21:19:48–21:20:20；人进出 21:23:05–21:23:37；沸腾蒸汽 `feiteng_d` 21:47:36–21:48:08；明火离人 `minghuo` 21:50:17–21:50:49；弱光逆光 `ruoguang` 21:55:04–21:55:36。间隔实测 min 2s / median 3s / max 3s。
- 限制 1（沸腾蒸汽）：板端俯拍 640×480 看不到明显白色蒸汽云（4 次尝试：`feiteng` / `feiteng_b` / `feiteng_c` 作废，`feiteng_d` 按用户要求妥协采用；用户手机侧拍见水剧烈翻滚+细白汽）。看板预测 12/12 safe；manifest note 与 capture_meta 明确写“板端未见明显白色蒸汽”。
- 限制 2（人进出隐私）：第 07、10 帧原图露出侧脸；按用户要求对头部区域做像素化马赛克（640×480、无裁切/无缩放），原图仅存本地 `video/w2_frames/strict_20261231_raw_private/`，不进入 manifest/不提交；manifest note 标明 2 帧马赛克。
- 限制 3（弱光逆光）：关主灯+侧后小光源，画面噪点明显；灶台/水槽可辨、无人。另外空灶照片水槽内有带木柄锅具，灶台双炉头无锅无火（标签为灶台，不受影响）。
- 入口校验：`python3 scripts/w2_kitchen_eval.py --manifest data/w2_kitchen_strict_20261231/manifest.csv --photos-dir video/w2_frames/strict_20261231 --predictions data/w2_predictions_20261231.jsonl --out data/board_dynamic_eval_real_kitchen_strict_20261231.json` → `status=READY`（errors=[] warnings=[]，72/72，per_scene 全 12）。
- 预测：`scripts/w2_predictions.py` 在板端以 qa VLM 逐张跑（`KITCHEN_ENV=qa`；首次 72 帧遇 429，`--resume --delay 3.0` 续跑完成）；`risk_accuracy=0.7083`、`unknown_rate=0.0`；混淆矩阵（expected→predicted）：空灶 safe×12；沸腾蒸汽 safe×12；明火离人 safe×7 / warn×2 / danger×3；人进出 safe×12；弱光逆光 safe×12；水槽线缆干扰 safe×12。结论：预测只对 5/12 明火离人检出非 safe（danger 3 + warn 2），其余 7 safe 漏报，**不粉饰**；沸腾因板端无蒸汽而全 safe 与限制 1 一致。
- 产物：`data/w2_predictions_20261231.jsonl`、`data/w2_predictions_20261231.log`、`data/w2_predictions_20261231_resume.log`、`assets/demo/w2_strict_20261231_sheet.jpg`。W2 结构/预测已闭环；W6 24h soak 已修复并重起（见下节），不写 PASS。

## 2026-12-31 22:18 · board_soak.py 修复并重起 24h（RUNNING）

- 修复（本地+板端 `scripts/board_soak.py`，SHA256 `b46f292f…`）：
  - 低光/夜间信号改读 `data/ui_events.jsonl` 的 `patrol_low_light_enter` / `patrol_low_light_wake` 与 `patrol_cadence`（`tier`/`interval`/`low_light`），不再误读 `events.jsonl`；新增 `UiEventTracker` 增量读文件，避免 24h 反复扫大文件。
  - `stale_sec` 默认 420→600（300s 静态 cadence + 180s VLM 窗口 + 120s 余量）；`sleep_static`/`night_static`/`night`/`sleep` 等 backoff cadence 下 audit 因“同帧无新事件”不写时不误判 stale（记 `stale_ignored_cadence`）。
  - 新增 `qa_trace.jsonl` 最后一条 `ts/seq` 作为巡检主循环存活信号；backoff 期间 `qa_trace` 也超时仍记 `trace_stale_samples` 并 WARN，避免“UI 真死但 cadence 旧档位糊弄过去”。
  - 新增 `cw2015-battery` capacity/voltage 采样，24h 终态可报电池掉电百分比（无电流/功率节点，**不是瓦数**）。
  - 回归：`tests/test_board_soak_watchdog_dynamic.py` + `test_night_low_light_sleep.py` + `test_patrol_cadence.py` → **31 passed**；真板 1 样本 smoke → `SMOKE/ok=true`、`stale_samples=0`、`trace_stale_samples=0`、console ok、app RSS ~85MB。
- 新 24h 轮：`zaoling-soak24h-20261231.service` 于 **2026-12-31 22:18:02 CST** 启动（`--duration 86400 --interval 10 --stale-sec 600`），预计 **2027-01-01 22:18:02 CST** 结束；主 PID 247331，App PID 241048；输出板端 `data/board_soak_24h_20261231.json/.jsonl/.log`，启动记录 `data/board_soak_24h_20261231_start.json`。启动时电量 98% / Discharging / 4.193V；前两个样本 `verdict=SMOKE`、`stale_ignored_cadence=2`、`trace_stale_samples=0`、console 0 失败、app 1 个 PID、RSS 84–87.4MB。**当前状态 RUNNING，不是 PASS。**
- 约束：24h 窗口内不部署、不拍摄、不重启 launcher、不并跑 power bench；到期后拉回终态 JSON 并核 PASS 条件。

## 2027-01-01 W6 事故与 v2 重起（board 卡死根因 + 修复）

- 2026-12-31 22:54 旧轮先报 WARN（`stale_audit_samples=6`，audit 无新事件静默被误判）；旧进程后台续跑到 2027-01-01 07:21 终盘 FAIL：samples=3121 / duration=32585.84s（9h03m）/ reasons=`stale_audit_samples=10`、`console_failures=1`、`mem_avail_min_mb=6.8<50.0`；全程同 App PID 241048、0 restarts；<24h 且不通过，已作废（`data/board_soak_24h_20261231_final_fail_partial.json`、`data/board_soak_24h_20261231_incident_2254.json`）。
- 随后多次重启后板端 2–3 分钟即 SSH/HTTP 卡死（ping 通），用一键诊断脚本（停 watchdog → 前台跑 App）抓到真实崩溃栈：`RuntimeError: Unknown error: VO init failed` / `SAMPLE_COMM_VO_StartDev failed 0x80038a80`，且 watchdog 记录 1 次 `run_app_restart_launcher_fallback`。根因：开机时 `zaoling-watchdog` 先于 launcher 就绪，首次检查看 App 不存在就立即 restart（dead-threshold=1），fallback 重启 launcher 泄漏 VO/AX_POOL，导致 App 后续 render 一直 VO init failed；watchdog 再拉起，循环泄漏直至 64 PoolId 耗尽板子卡死。
- 修复：`scripts/board_watchdog.py` 增加开机 45s grace（`observe_boot_grace`，只补 `run_app.txt`，不从 launcher fallback 抢跑）；service/deploy 参数改 `--dead-threshold 2 --boot-grace-sec 45`；新增回归 `test_watchdog_boot_grace_avoids_launcher_restart_leak`，相关 23 passed；提交 `ee748fa` 已 push。注意板端首次 scp 后立刻断电导致脚本出现 NUL 字节（`SyntaxError: source code cannot contain null bytes`），已重新 scp + sync + SHA256 校验（`a951805a…`）与 `py_compile` 通过。
- v2 24h：**2027-01-01 07:40:36 CST 启动**，`zaoling-soak24h-20270101-v2.service`（主 PID 3788，App PID 3428，`--duration 86400 --interval 10 --stale-sec 600`），预计 **2027-01-02 07:40:36 CST** 结束；输出 `data/board_soak_24h_20270101_v2.json/.jsonl/.log`，启动记录 `data/board_soak_24h_20270101_v2_start.json`；启动时电量 100% / Discharging / 4.18V；启动采样 4 个样本 31.47s：app 0 restarts、mem avail ≥127.5MB、stale_samples=0、last_state_age=1.7s。**当前 RUNNING，不是 PASS。**
- 约束：v2 24h 窗口内不部署、不拍摄、不重启 launcher；到期后 `scripts/pull_soak_20261231.sh`（默认拉 `board_soak_24h_20270101_v2`）拉回终态 JSON，验 `verdict=PASS`、≥24h、restarts=0、console fail=0、stale=0、trace_stale=0。
