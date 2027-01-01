# 灶灵 ZaoLing · 2026-12-28 R3 投稿准备总表（历史快照）

> **HISTORICAL SNAPSHOT**：当前唯一状态真源是 [`SUBMISSION-READINESS-2027-01-01.md`](SUBMISSION-READINESS-2027-01-01.md)；本文件仅作审计追溯，正文中的 hybrid_draft / 旧 SHA / pending=1 均为历史。

> 生成时间：2026-12-28 12:44 CST；12:58 CST 增补「真板实测推进」一段；对象：`/Users/jace/code/zaoling` 最新工作树（HEAD 以 `git log -1` 为准）。
> 旧版：`docs/SUBMISSION-READINESS-2026-12-27-R2.md`（2026-12-27 R2，仅作历史快照；其中 main=45b004f / 2198 passed / 2269 collected / 170s 草稿 / 66s 预剪均已过期）。
> 规则不变：未做的写未做、示意的写示意、未上线的写规划中；`hybrid_draft` 与 F5 `pending=1` 不删不改名。
> **2027-01-01 audio privacy fix v7（历史基线 audio v7，已被 v9 取代；优先于以下更早历史正文）**：按用户 00:50 截图定位，真正混入的其他家人聊天声在 s05a 口播源 `10_danger_voice.m4a` 约 2.10–2.72s（raw 222659 约 4.95–5.52s，约 260–294Hz 高基频声，位于「离开厨房模式」与「灶台还热的话」之间）；v7 在 s05a 把 2.10–2.72s 替换为 `05_danger_ack.mp4` 5.20–5.82s 干净环境底噪（0.62s），保留 0–2.10s 与 2.72–3.10s 用户讲解（匿名化 ~1.21×），s05b 不变。v6 误判的 s03a 环境底保持干净底噪 12.0–14.3s（不回滚），s05c「确认在场」两次用户语音仍全部移除（仅保留 danger 红屏→绿框画面 + 干净环境声 5.2–6.7s + 7.0–11.8s）。v7 终稿 14 拍真实交互人声（s05a 已去家人声）+ 1 拍真板画面/环境声（s05c）+ 17 拍 Edge-TTS，仅用户语音匿名化 ~1.21×、小灵/板端原声 1.0×，最终混音无家人聊天声、无重复确认人声；记录 `data/audio_privacy_fix_v7_20270101.json`。**CTA v5 品牌片尾重设计**：s12a/s12b 改为 `brand_outro` 居中品牌片尾（居中 App 动态图标 960,290 + 唯一 CTA 卡与 URL；s12b 6.0s，口播“开源仓库在 GitHub：JaceHo 斜杠 ZaoLing，搜灶灵也能找到。”，不再说“或看屏幕上的网址”）。终稿 `video/zaoling_showcase_20261230_final.mp4`（178.403s / 32 拍 / 1920×1080 / 24fps / 37,641,666B / SHA-256 `8dc3cd6ffdb4c154d7939e9bd7c7991308675d46a3d93606afa588da93af221c`；-14.6 LUFS / -2.0 dBTP）。14 拍真实交互人声（s03a/s04a/s04b/s05a/s05b/s05d/s06b/s07a/s07b/s07c/s09a/s09b/s09c/s10a）+ 1 拍真板画面/环境声（s05c）+ 17 拍 Edge-TTS `zf_xiaoxiao` 旁白；所有真声拍零 TTS 桥接、无叠音；仅用户语音匿名化 ~1.21×，小灵/板端回答保留原声 1.0×。**0 拍 MOTION MIMIC**：原 s09a–d 4 拍 17.5s 示意已全部替换为真实原始素材——s09a 7.5s 饮食记忆问答（raw d7cb 原声 + 同源 61.0–68.5s 真板屏 B-roll 显示「饭团刚做好…趁热吃」）、s09b 3.65s 巡检模式切换（raw 223344）、s09c 5.7s 连续换菜+开始教学（raw 234535）、s09d 3.8s 真实板端语音界面截图 + 内置麦声学打断未通过边界卡。VXO 对 v7 终稿重测 `L_VXO=0.0862` / `gate=PASS` / `coverage=0.9955`。记录 `data/audio_real_voice_replacement_s09_v4_20270101.json`；旧 v3 174.703s / 16dc9620… 为历史基线。审计包 `final/` 与 `attic/` 仅本地保留、gitignore；W6 v2 24h soak 运行中（非 PASS）。
> 历史状态（2026-12-30 更新）：见 §0.7 —— **32 拍 / 175.9s 新主成片（SHA `07cb3b40…`）已重跑 VXO `ingest + loss`（`vxo-loss/1.2`）：`L_VXO=0.0862`、`L_top=0.0554`、`L_bottom=0.1171`、`grade=healthy`、`gate=PASS`、`coverage=0.9955`、`E1-measured`；评审包 `final/zaoling-showcase-vxo-audit-20261228/final.mp4` 已同步为新主成片；`board_soak.py` 采样器缺陷已修复（19 单测通过），真板当前网络不可达，W6 24h 仍 FAIL/作废重跑、新省电仍仅 10.91s 短测（不宣称通过）；F5 仍 `pending=1`（true danger 红屏/喊话仍缺）**。§0.6 为 12-29 23:59 快照，§0.5 为 22:00 快照，§0.4 为 21:35 快照，§0.3 为 21:05 快照，§0.2 为 12-28 23:13 快照，§0.1 为 17:45 历史快照。


## 0.7 2026-12-30 更新：32 拍新成片 VXO 复测 + 评审包同步 + soak 采样器修复

> 触发：用户指出 VXO 旧读数 `0.0757` 对应旧 hash `e27204ab…`、`final/final.mp4` 仍是 12-28 旧 30 拍快照、W6 24h 长稳仍 FAIL/作废、新省电仅 10.91s 短测。本轮完成可在本地闭环的修复与同步；真板当前网络不可达（SSH 超时、ping 100% 丢包、`en0` 无 IP），不伪造 W6/省电长测通过。

| 审计项 | 2026-12-30 实测 | 判定 |
|---|---|---|
| 新片 VXO 复测 | 对 32 拍 / 175.875s / 4221 帧 / 37,126,975B / SHA-256 `07cb3b40f6fa8a979acbbc48b8e0425b969f007e61cc818c385e0da5dc07b910` 的 `video/zaoling_showcase_hybrid_draft_20261228.mp4` 重新 `ingest → blueprint → loss`（`vxo-loss/1.2`）：`L_VXO=0.0862`、`L_top=0.0554`、`L_bottom=0.1171`、`grade=healthy`、`gate=PASS`、`coverage=0.9955`、`E1-measured`；`idea_strength=0.2324` / `audio_design=0.0234`；tech loss 0.0；32 拍中 28 拍真板/实拍、4 拍示意（s09a–d，17.5s / 9.9%）；旧 30 拍 / 160.5s `0.0757` 对应旧 hash `e27204ab…`（`vxo-loss/1.1`），仅历史 | ✅ 已复测 |
| 评审包与 `final.mp4` | `vxo export --overwrite` 重生成 `final/zaoling-showcase-vxo-audit-20261228/`；`final.mp4` 现与主成片同 SHA `07cb3b40…`；`after_loss.json`/`after_report.md`/`storyboard.md`/`blueprint.md`/`changes.json`/`README.md`/`VXO-AUDIT.md`/`manifest.json`/`provenance.json` 同步 32 拍 / `0.0862`；旧 30 拍评审包备份 `.vxo/final_backup_30beats_20261228/`；web 预览（6.75M / 3.19M）保持新片版本 | ✅ 已同步 |
| soak 采样器修复 | `scripts/board_soak.py`：`find_pids` 排除自身/父进程及包含 `board_soak.py`/`--app-pattern` 的包装命令行；新增 `latest_low_light_state()` 读取 `patrol_low_light_enter/wake`；低光休眠时 `low_light_sleep=true` 且不累计 stale（另计 `stale_ignored_low_light`）；`DEFAULT_STALE_SEC` 180→420s 覆盖 sleep 300s cadence + 抖动；`tests/test_board_soak_watchdog_dynamic.py` 新增 2 回归，19 passed | ✅ 已修+单测 |
| W6 24h 长稳 | 仍为 12-28 23:13 verdict=FAIL / 作废（`data/board_soak_24h_postfix_20261228_snapshot_2313_fail.json`：samples=3639 / 37184s / `app_restarts=1` / `stale_audit_samples=2885` / `console_failures=4` / `mem_avail_min_mb=5.1`）；真板当前网络不可达，无法无部署窗重跑 24h；不宣称通过 | ❌ 仍 FAIL（真板不可达） |
| 新省电长测 | 仍仅 10.91s 短测（`data/board_power_retest_20261228.json`：sleep 预览 0.25fps / CPU 26.78→15.41% / 唤醒首帧 552–616ms；非 24h、非默认 30/90s 参数、无瓦数）；真板不可达，未重测；不宣称长稳通过 | 🟡 短测保留 |
| 文档同步 | README / SUBMISSION / CHEATSHEET / DEMO-SCRIPT / SHOWCASE / CRO / VXO-AUDIT / JUDGE-QUICKSTART / SHOTLIST / R3 统一为 32 拍新 VXO `0.0862` + 新最终包；旧 `0.0757` 明确标为旧 hash / vxo-loss/1.1 历史；W6/省电保持诚实失败/短测口径 | ✅ |
| 本轮门禁 | 全量 `pytest -q tests`：**2233 passed / 71 skipped / 0 failed**（collected 2304，236.28s，2026-12-30）；`claims_lint.py` PASS（19 files / 0 violations）；`review_packet.py` 默认 PASS（tests=2304 / chain ok(9) / pending=1 / fail=0）；`--strict` FAIL（仅 F5 pending=1） | ✅（F5 仍是唯一硬缺口） |

### 淘汰阶段判断（2026-12-30）

- **F5 仍唯一初审硬闸**：余 s09a–d 4 拍示意（17.5s）+ true danger 红屏 `04a_danger_board.mp4` 仍缺；P1 `06_usb_barge / 08_a`、手动多图合并真拍仍缺。
- **VXO 已不是待复测项**：32 拍新片 `vxo-loss/1.2` 实测 `0.0862` PASS/healthy；旧 0.0757 只属旧 hash `e27204ab…` / 30 拍。
- **W6 / 省电长测仍非通过项**：采样器已修，待真板可达后无部署窗重跑 24h；当前证据保留 FAIL/短测诚实口径。


## 0.8 2026-12-30 W2 设备历史记录审计（可补证，但不能直接替代 W2 标签集）

> 真板本次可达（SSH 只读拉取 `audit.jsonl` + `audit_photos/` 到本地 scratch；原图不提交公开仓）。结论：**设备已有真实厨房记录能用，但只能做补证/候选帧池，不能直接当完整 W2 投稿**。

| 审计项 | 2026-12-30 实测 | 判定 |
|---|---|---|
| 板端记录快照 | 1388 条记录 / 960 条 patrol（巡检 `round` 331 轮：`safe 110 / warn 150 / unknown 41 / danger 30`）/ 553 张唯一照片（552 张有效 640×480 JPEG，1 张 0 字节损坏） | ✅ 真实厨房记录可用 |
| 真实厨房运行窗（12-26 起） | 325 轮：`safe 105 / warn 150 / unknown 40 / danger 30`；目标 unknown 10.77%（975 目标/105 unknown）；仅板端 VLM 运行统计，**非人工 6 场景标签精度** | 🟡 补证 |
| 6 场景候选帧 | 本地私有 `video/w2_frames/`（gitignore）续审后 **71 帧**：明火离人 12、人进出 12、弱光逆光 12、水槽线缆干扰 11、空灶 12、沸腾蒸汽 12（沸腾起泡候选，蒸汽较弱，1 帧有人手）；`scripts/w2_kitchen_eval.py` 结构校验 **READY**（`data/board_dynamic_eval_real_kitchen.json`），但预测 `NOT_RUN` | 🟡 结构 READY，严格口径不达标 |
| 协议合规 | 巡检 `round` 照片间隔中位数 **123.1s**（327 张中仅 1 对 ≤5s；仅风险变化时有 3–4s verify 复核帧）；机位混用近景灶台与广角厨房两套；不满足「同一原机位 + 同场景连续 2–5s」 | ❌ 严格 W2 不达标 |
| 结论 / 下一步 | 结构缺口已用设备真实帧补齐（空灶 +6、沸腾蒸汽 +12），可作候选池/真实厨房补证；`~/Desktop` 均为手机/录屏/管理台素材，不是松果 CAM 原图，裁切违规，未纳入 W2。严格投稿仍需固定机位、默认 qa、每场景 12 帧连续 2–5s（6×12=72 帧）重采并跑预测 | 🟡 严格 W2 待重采 |
| `~/Desktop` 续审 | 8 个视频 + 10 张图片均为巡检/告警/语音/挂起/管理台手机录屏或截图；未发现空灶/沸腾蒸汽的松果 CAM 640×480 原图；裁切不合规 | ❌ 不能补 W2 |

> 证据：`data/w2_device_records_audit_20261230.json`；本地候选 manifest `video/w2_frames/manifest.csv`（私有，不入公开仓）。


## 0.6 2026-12-29 23:59 更新：真板任务挂起/恢复 `07c_suspend_resume.mp4` 接入 s07b + 新增 s07c

> 触发：用户提供 `/Users/jace/Desktop/Weixin Videos2026-12-29_234535_195.mp4`（159.77s / 544×960 / 30fps / H.264+AAC mono 48k / 33,481,283B / SHA `a7d10b002892979b9e2050d349b1ca643a37a699e5def6623d5cb8660144c039`），要求做镜头去抖、视频/音频降噪并更新视频，展示真板「任务挂起 / 恢复」。逐帧与 RMS+Whisper 核验：约 68.2–69.0s 真人「先停一下」；71.2–71.8s 板端切挂起页；72.6–78.4s 板端「本步计时先暂停，还剩约 9 分 33 秒，回来说继续计时接着走」；80.5–84.1s 板端「好，先挂起玉米炒虾仁第 1/5 步」；84.4–88.4s「去做别的，回来说，回来继续」；98.1–99.2s 真人「回来继续」；101.3–101.9s 恢复步骤页；104.1–106.7s 板端「好，接着做玉米炒虾仁第 1/5 步…」；117.9–121.2s 板端「本步计时按现在重新计十分钟，到点我叫你」。恢复页计时先显示 `10:00`，约 120s 后显示 `9:41` 继续倒数，证明计时在走而非静态假画面。
> **结论：`07c_suspend_resume.mp4` 已剪 16.0s（≥10s）并接入成片——原 8.0s `s07b` MOTION MIMIC 替换为真板「挂起」，新增 `s07c` 真板「回来继续」，各 8.0s；成片 32 拍 / 175.9s / 4221 帧 / 37,126,975B / SHA `07cb3b40…`；余 4 拍 MOTION MIMIC（s09a–d，17.5s / 9.9%）。F5 仍 `pending=1`（保留 `hybrid_draft`；true danger 红屏/喊话 `04a_danger_board.mp4` 仍缺）。**

| 审计项 | 2026-12-29 23:59 实测 | 判定 |
|---|---|---|
| 源片与输出 | 源 159.766s / 544×960 / 30fps / H.264+AAC mono 48k / 33,481,283B / SHA `a7d10b002892979b9e2050d349b1ca643a37a699e5def6623d5cb8660144c039`；输出 `video/shots/07c_suspend_resume.mp4` 16.0s / 480 帧 / 1920×1080 / 30fps / H.264+AAC mono 48k / 10,622,002B / SHA `affa685c2b2744fca1b183c4eda721e12905caf80e33cda7c2a7b36d5f9c3fbf`；音频 -20.2 LUFS / -2.0 dBTP | ✅ 已入库 |
| 剪辑与处理 | 4 段句间 jump-cut：源 68.0–71.8s（3.8s，第 1/5 步 9:50 → 真人先停一下 → 切挂起页）、80.0–84.2s（4.2s，挂起页+顶部 `⏸ 挂起 1 项 · 回来继续`/青色提示条+板端挂起答复）、98.0–102.7s（4.7s，真人口令回来继续 → `已恢复挂起任务 · 玉米炒虾仁 第 1/5 步`+`计时 10:00`）、117.9–121.2s（3.3s，计时 9:41 走表+板端重计 10 分钟）；每段整帧 `deshake=rx=16:ry=16` → `crop=512:288:16:282` → `hqdn3d=1.5:1.5:3:3` → `unsharp=3:3:0.4:3:3:0.0` → `scale=1920:1080:lanczos,fps=30`；音频串联后 `highpass=f=80,afftdn=nr=18:nf=-40:tn=1,loudnorm=I=-20:TP=-2:LRA=11,aresample=48000` + 20ms/70ms 淡入淡出 | ✅ 去抖+降噪 |
| 接入成片 | `scripts/build_showcase_film_microbeats.py`：`s07b`（91.4–99.4s，8.0s，`board_video_bottom`，`video=07c_suspend_resume.mp4`，`video_start=0`，VO「做到一半说先停一下，真板立即挂起，保留玉米炒虾仁第 1/5 步。」）+ 新增 `s07c`（99.4–107.4s，8.0s，`video_start=8.0`，VO「回来说回来继续，回到玉米炒虾仁第 1/5 步；本步计时按现在重新计十分钟。」）；两者 `mimic: False`；`N_BEATS=32` / `TOTAL_S=175.9`；后段拍号整体顺延 8.0s | ✅ 已接入 |
| 成片重渲 | `video/zaoling_showcase_hybrid_draft_20261228.mp4`：175.875s / 4221 帧 / 1920×1080 / 24fps / H.264+AAC 48k stereo / **37,126,975B** / SHA-256 `07cb3b40f6fa8a979acbbc48b8e0425b969f007e61cc818c385e0da5dc07b910`；-14.1 LUFS / -1.3 dBTP；TTS 32/32 句 `zf_xiaoxiao`、overflow=0（s07b 6.10s/slot、s07c 7.37s/slot）；SRT 32 条；接触表 6×6 / 32 拍；mimic 仅 s09a–d（17.5s） | ✅ 候选已更新 |
| 证据与静帧 | `data/shot_07c_processing_20261229.json`（源/输出 SHA、4 段源时间、滤镜链、UI/语音时间轴、stills、wired_into、not_claimed）；静帧 `assets/demo/board_suspend_20261229.jpg`（07c t=5.8，挂起徽标+提示条）与 `assets/demo/board_resumed_20261229.jpg`（07c t=12.8，恢复第 1/5 步+计时 10:00）；`video/shots/README.md` 已记处理与接入口径 | ✅ |
| 预览 | `final/zaoling-showcase-vxo-audit-20261228/zaoling_showcase_30microbeats_web.mp4`（960×540，6,753,158B）与 `..._web360.mp4`（640×360，3,190,836B）已从新主成片重生成；截至 2026-12-29 23:59 时 `final.mp4` 仍为 12-28 旧 VXO 快照（2026-12-30 §0.7 已同步新片） | ℹ️ 历史快照 |
| F5 / 待补 | true danger 红屏/喊话 `04a_danger_board.mp4` 仍缺；P1 `06_usb_barge / 08_a`、手动多图合并真拍仍缺；`07c` 已从 P1 缺口移除；W2 真实厨房 6 场景标签集、W6 post-fix 24h 长稳、新省电逻辑量化复测仍未完成；新片 VXO 待复测（2026-12-30 §0.7 已复测 0.0862） | ❌ F5 pending=1；W2/W6/省电未闭环 |
| 口径 | `07c` 为 4 段句间 jump-cut 拼接，不冒充单次连续无剪辑录像；只证明真板挂起/恢复与计时续走，不证明内置麦声学打断；截图来源为真实手机拍摄裁切，不把示意当实拍；warn 不冒充 danger | ✅ 诚实口径 |

## 0.5 2026-12-29 22:00 更新：真板语音模式（小灵唤醒 + 记忆汇报）已接入 s05d

> 触发：用户提供 `/Users/jace/Desktop/Weixin Videos2026-12-29_213245_602.mp4`（24.93s / 720×1280 / 30fps），要求去抖、降噪并更新视频，展示「小灵唤醒 + 有记忆的厨房语音汇报」。逐帧核验：t≈1–6s 真板巡检安全页（20:47 刷新）；t≈8s 切语音模式「正在连接 AI，稍等几秒」；t≈15s 显示「你问：今天厨房怎么样」；t≈19.5s 起「灶灵回答：今天家里一切正常，不过灶台电线有点乱，记得收拾一下哦。」；底部「最近话题：切到烹饪 · 食材 16 样」。
> **结论：s05d 新增真板语音实拍 7.4s（非 mimic）；成片 31 拍 / 167.9s；余 5 拍 MOTION MIMIC（s07b、s09a–d，25.5s / 15.9%）。F5 仍 `pending=1`（保留 `hybrid_draft`；true danger 红屏/喊话 `04a_danger_board.mp4` 仍缺）。**

| 审计项 | 2026-12-29 22:00 实测 | 判定 |
|---|---|---|
| 源片与镜头 | 源 24.933s / 720×1280 / 30fps / HEVC+AAC / 1,812,213B / SHA `b047e5eb…`；输出 `video/shots/03.mp4` 24.0s / 1920×1080 / 30fps / H.264+AAC / 17,167,785B / SHA `04f382fe…`：`crop=720:440:0:310,deshake,hqdn3d=1.5:1.5:3:3,unsharp=3:3:0.4:3:3:0.0,scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080, fps=30`；音频 `highpass=f=80,afftdn=nr=14:nf=-40:tn=1,loudnorm=I=-20:TP=-2:LRA=11,aresample=48000` | ✅ 已入库 |
| 内容口径 | 用户先问「小灵，今天厨房怎么样」→ 设备回答「今天家里一切正常，不过灶台电线有点乱，记得收拾一下哦」；底部「最近话题：切到烹饪 · 食材 16 样」；**不是无条件主动播报**，不证明内置麦声学打断；不把答案简化成单一「一切正常」 | ✅ 诚实口径 |
| 接入成片 | `scripts/build_showcase_film_microbeats.py` 新增 s05d（61.0–68.4s，7.4s，`board_video_bottom`，`video=03.mp4`，`video_start=16.5`，VO「小灵唤醒，问今天厨房怎么样；它答：家里一切正常，灶台电线有点乱。」，sidecards：小灵唤醒 / 问厨房怎么样 / 记忆·上下文「最近话题 · 食材 16 样」）；`N_BEATS=31` / `TOTAL_S=167.9`；接触表 6×6；SRT 31 条 | ✅ 已接入 |
| 成片重渲 | `video/zaoling_showcase_hybrid_draft_20261228.mp4`：167.875s / 4029 帧 / 1920×1080 / 24fps / H.264+AAC 48k stereo / **35,951,106B** / SHA-256 `1b709007f6aecefab999f01028c403aec284480b1ed8fe70d39e977a1c6b31a9`；-14.0 LUFS / -1.3 dBTP；s05d 61.0–68.4s；mimic 仍 5 拍 25.5s | ✅ 候选已更新 |
| 证据 | `data/shot_03_processing_20261229.json`（源/输出/静帧/成片 SHA、滤镜链、观察 UI 文本、not_claimed）；静帧 `assets/demo/board_voice_memory_20261229.jpg`（03.mp4 t=21.0）；`data/showcase_film_20261228.json`、`video/zaoling_showcase_20261228.zh.srt`、`video/storyboard_showcase_contact_sheet_20261228.png` 已刷新 | ✅ |
| 预览 | `final/zaoling-showcase-vxo-audit-20261228/zaoling_showcase_30microbeats_web.mp4`（960×540，8.1M）与 `..._web360.mp4`（640×360，3.7M）已从新主成片重生成；截至 2026-12-29 23:59 时 `final.mp4` 仍为 12-28 旧 VXO 快照（2026-12-30 §0.7 已同步新片） | ℹ️ 历史快照 |
| F5 / 待补 | true danger 红屏/喊话 `04a_danger_board.mp4` 仍缺；P1 `06_usb_barge / 07c_suspend_resume / 08_a`、手动多图合并真拍仍缺；`03.mp4` 已从 P1 缺口移除；W2 真实厨房 6 场景标签集、W6 post-fix 24h 长稳、新省电逻辑真板量化复测仍未完成；新片 VXO 待复测（2026-12-30 §0.7 已复测 0.0862） | ❌ F5 pending=1；W2/W6/省电未闭环 |
| 口径 | `03.mp4` 是用户先问再回答，不是无条件主动播报；回答含「灶台电线有点乱」；「最近话题 食材 16 样」是记忆/上下文证据；内置麦声学打断仍未通过；手机远程确认规划中；warn 不冒充 danger | ✅ |

### 淘汰阶段判断（2026-12-29 22:00）

- **F5 仍唯一初审硬闸**：P0 仅剩 true danger 红屏/喊话 `04a_danger_board.mp4`（warn 级 04a_alert_board/04b_phone_push/05 已接 s05a–c，02 已接 s03a–c，03 已接 s05d）；补齐后重渲正式终稿、去掉 `hybrid_draft`、跑 `review_packet.py --strict`。
- **5 拍 MOTION MIMIC 仍在**：s07b、s09a–d（25.5s / 15.9%）；s05d 为真板实拍，不再算示意。
- **非阻断项**：W2 6 场景帧集、W6 24h 重跑、P1 06/07c/08_a、手动多图合并、新省电长测；不因它们延后 P0 终稿；`final/final.mp4` 尚未同步为新主成片快照。


## 0.4 2026-12-29 21:35 快照（已被 §0.5 覆盖）：真板警告→真飞书推送→板端确认（s05a–c）已接入

> 触发：用户提供 `/Users/jace/Desktop/Weixin Videos2026-12-29_211826_097.mp4`（54.13s / 720×1280 / 30fps），要求去抖、降噪并更新视频。逐帧核验后确认这是同一段真板「警告（中）· 灶台电源表面有水渍 · 离开厨房 / 画面无人」→ 真手机飞书告警消息 → 设备旁点「确认在场」→「已确认在场（90s 内有效）」的闭环；**不是 danger 红屏/喊话，也不是语音「我在这里」**。
> **结论：s05a–c 从 MOTION MIMIC 换为真拍；成片余 5 拍示意（s07b、s09a–d，25.5s / 15.9%）。F5 仍 `pending=1`（成片保留 `hybrid_draft`；true danger 红屏/喊话 `04a_danger_board.mp4` 仍缺）。**

| 审计项 | 2026-12-29 21:35 实测 | 判定 |
|---|---|---|
| 源片处理 | 54s 竖屏拆 3 段并裁切/去抖/视频降噪/音频降噪：`video/shots/04a_alert_board.mp4`（15.3s / 1920×1080 / SHA `ec7f5768…`）、`04b_phone_push.mp4`（8.6s / 1080×1512 / SHA `85257504…`）、`05.mp4`（16.3s / 1920×1080 / SHA `1ff211d8…`）；源 SHA `15ea91e0…` | ✅ 已入库 |
| 内容口径 | `04a_alert_board`：安全→警告（中）水渍屏；`04b_phone_push`：真 iPhone 飞书「灶灵·巡检告警」单向推送（位置/隐患/置信度/现场图，无手机号/头像/token）；`05`：真板点「确认在场」→「已确认在场（90s 内有效）· 上次巡检 21:13:15」 | ✅ 真实动态；warn 级非 danger |
| 接入成片 | `scripts/build_showcase_film_microbeats.py` 新增 `phone_video_sidecards` 布局；s05a（3.1s `04a_alert_board`）、s05b（5.6s `04b_phone_push`）、s05c（6.3s `05`）全部换真拍 + 状态/边界卡；旧 `live_board_screen_20261228.jpg` 示意画面从 s05 移除 | ✅ 已接入 |
| 成片重渲 | `video/zaoling_showcase_hybrid_draft_20261228.mp4`：160.5s / 3851 帧 / 1920×1080 / 24fps / **34,490,864B** / SHA-256 `fdc4a8e6c6346da1ec37b68ec454b14edb629f1311e3c4684733cb85ad4c6583`；-14.0 LUFS / -1.3 dBTP；接触表/SRT 已刷新 | ✅ 候选已更新 |
| 示意余量 | MOTION MIMIC 5 拍 / 25.5s / 15.9%：`s07b`（任务挂起恢复）、`s09a–d`（语音）；s03/s05 均已真拍 | ✅ 已降 |
| 预览 | `final/zaoling-showcase-vxo-audit-20261228/` 下 960×540 与 640×360 web 预览已从新片重生成（5.9MB / 3.0MB）；截至 2026-12-29 23:59 时 `final.mp4` 仍为 12-28 旧 VXO 快照（2026-12-30 §0.7 已同步新片） | ℹ️ 历史快照 |
| F5 缺口 | true danger 红屏/喊话 `04a_danger_board.mp4` 仍缺（不把 warn 级素材冒充 danger）；P1 `03 / 06_usb_barge / 07c_suspend_resume / 08_a`、手动多图合并真拍；W2 真实厨房 6 场景标签集；W6 24h soak 仍 FAIL/作废重跑；新片 VXO 待复测（2026-12-30 §0.7 已复测 0.0862） | ❌ F5 pending=1；W2/W6 未闭环 |
| 证据 | `data/shot_04_05_processing_20261229.json`（源/三段 SHA、裁剪/去抖/降噪链、观察文本、not_claimed）；静帧 `assets/demo/board_warn_water_20261229.jpg`、`phone_push_warn_20261229.jpg`、`board_confirm_20261229.jpg` | ✅ |
| 文档同步 | README / SUBMISSION / CHEATSHEET / DEMO-SCRIPT / SHOWCASE / CRO / R3 / SHOTLIST / VIDEO-SHOT-PROVIDE-AUDIT / shots README / PROJECT / PITCH / VXO-AUDIT / JUDGE-QUICKSTART 全部同步新统计与 s05 真拍；`REVIEW-PACKET.md` 重生成 | ✅ |


## 0.3 2026-12-29 21:05 快照：P0 02 已补并接入 s03a–c（已被 §0.4 覆盖）

> 触发：用户提供 2026-12-29 20:48 真板巡检屏录屏（`/Users/jace/Desktop/Weixin Videos2026-12-29_204856_630.mp4`，13.97s / 1280×720 / 30fps），要求去抖、降噪并接入视频；同时确认最新巡检结果三项均无隐患。
> **结论：P0 镜头缺口从 4 段降为 3 段（仍缺 `04a_danger_board / 04b_phone_push / 05`）；F5 仍 `pending=1`，成片仍保留 `hybrid_draft`，不冒充终稿。5 拍 MOTION MIMIC 仍为 25.5s（s03a–c 本来不是 mimic，而是流程示意，现已换为真板实拍）。**

| 审计项 | 2026-12-29 21:05 实测 | 判定 |
|---|---|---|
| 新增 P0 `02.mp4` | 已生成 `video/shots/02.mp4`：15.5s / 1920×1080 / 30fps / H.264+AAC；裁切 960×540 放大、`deshake` 去抖、`hqdn3d` 视频轻降噪、`unsharp` 轻锐化、`afftdn` 音频降噪、1.11× 轻微慢放；SHA-256 `93da6fa9…` | ✅ 已入库 |
| 视频内容 | 真板巡检屏：`安全 · 本轮无新事件`；`[OK] 灶台：未见厨房安全隐患`、`[OK] 水槽：未见厨房安全隐患`、`[OK] 人在场：未见厨房安全隐患`；20:46:18 → 自动巡检后 20:47:10 / 20:47:33 刷新仍全 [OK]；模式：在家 | ✅ 真实动态、全 [OK] |
| 处理证据 | `data/shot_02_processing_20261229.json`（源/输出 SHA-256、处理链、观察到的板端文本与时间）；真板静帧 `assets/demo/board_patrol_safe_20261229.jpg` | ✅ |
| 接入成片 | `scripts/build_showcase_film_microbeats.py` 新增 `board_video_bottom` 布局；s03a（18.0–25.0s）、s03b（25.0–28.4s）、s03c（28.4–33.0s）全部换成 `02.mp4` 连续真拍 + 底部说明卡；旧 `live_admin_remote_20261228.png` 流程卡画面已从 s03 移除 | ✅ 已接入 |
| 成片重渲 | `video/zaoling_showcase_hybrid_draft_20261228.mp4`：160.5s / 3851 帧 / 1920×1080 / 24fps / **34,490,864B** / SHA-256 `fdc4a8e6c6346da1ec37b68ec454b14edb629f1311e3c4684733cb85ad4c6583`；混音日志 -14.0 LUFS / -1.3 dBTP；接触表已刷新 | ✅ 候选已更新 |
| 预览文件 | `final/zaoling-showcase-vxo-audit-20261228/zaoling_showcase_30microbeats_web.mp4`（960×540，6.1MB）与 `..._web360.mp4`（2.7MB）已从新主成片重生成；截至该历史时点目录 `final.mp4` 仍为 12-28 VXO 审计旧快照（SHA `e27204ab…`）；2026-12-30 §0.7 已同步新主成片 | ℹ️ 历史快照 |
| F5 缺口 | P0 只剩 `04a_danger_board.mp4`（danger 红屏/喊话）、`04b_phone_push.mp4`（真实手机推送脱敏）、`05.mp4`（设备旁确认降级）；P1 仍缺 `06_usb_barge / 07c_suspend_resume / 08_a` 与手动多图合并；W2 6 场景真实帧集仍无 | ❌ F5 仍 pending=1 |
| VXO 口径 | 上一版 12-28 读数 `L_VXO=0.0757` / `gate PASS` / `coverage 0.9955` 对应旧 hash `e27204ab…`；本版换入 s03 真拍后时长/旁白/BGM 未变，但需对 `fdc4a8e6…` 重跑 VXO 后再更新读数，历史时点口径（2026-12-30 §0.7 已对新片复测 0.0862） | 🟡 历史 |
| 真板当前 | 21:00 只读查询 `http://192.168.31.186:8770/api/hw-test/state`：`online=true`、`page=patrol`、`mode=home`、`risk=safe`、`power_state=sleep`、`remote_enabled=false` | ✅ 当前无告警 |
| W6 24h soak | 仍为 23:13 FAIL/作废重跑；非用户素材，本轮未改 | ❌ 仍 FAIL |
| 全量测试 | `/opt/homebrew/opt/python@3.12/bin/python3.12 -m pytest -q tests`：**2227 passed / 71 skipped / 0 failed**（206.27s，collected 2298） | ✅ |
| 文案门禁 | `python3 scripts/claims_lint.py`：**PASS（19 files / 0 violations）** | ✅ |
| 评审包 | 默认 **PASS**（tests=2298 / chain ok(9) / pending=1 / fail=0）；`--strict` **FAIL**（fail=1，仅 F5 真板动态终稿） | ⚠️ F5 未过 |
| 公开仓库 | 本轮改动待提交/推送（脚本/文档/02 视频/新静帧/证据 JSON/接触表/候选片）；提交时只暂存本轮文件，不混入工作树中其他并发改动 | ⏳ 本轮完成后提交 |
| 文档同步 | README / SUBMISSION / CHEATSHEET / DEMO-SCRIPT / SHOWCASE / CRO / R3 / SHOTLIST / VIDEO-SHOT-PROVIDE-AUDIT / shots README / VXO-AUDIT 顶部提示全部同步 02 实拍与新 hash；`REVIEW-PACKET.md` 已重生成 | ✅ |

### 淘汰阶段判断（2026-12-29 21:05）

- **F5 仍唯一初审硬闸**：还差 P0 `04a / 04b / 05` 三段真板动态；补齐后替换剩余 5 拍 `MOTION MIMIC`、去掉 `hybrid_draft`、跑 `review_packet.py --strict`。
- **02 已闭环**：同帧三目标动态已有真板实拍，三项 [OK] 全无隐患；s03a–c 不再使用流程示意冒充真板动态。
- **非阻断项**：W2 6 场景帧集、W6 24h 重跑、P1 镜头；不因它们延后 P0 终稿。
- **口径**：s03c 的 unknown 边界仍保留（当前帧 [OK] ≠ 永远安全）；`04b` 只拍单向推送不拍手机确认；`05` 只拍设备旁确认。


## 0.1 17:45 淘汰阶段再复审快照（历史）（只读审计）

> 触发：1de9d3c 音频修复轮（Edge-TTS 神经旁白 + 原创 BGM）落地后重新复审；结论：**初审淘汰项仍只剩 F5 真拍动态终稿，其他硬闸全绿；终评 W2/W6 仍未闭环但不阻断初审。**

| 审计项 | 17:45 实测 | 判定 |
|---|---|---|
| 全量测试 | `2214 passed / 71 skipped / 0 failed`（219.05s，2285 collected） | ✅ |
| 文案/口径 | `claims_lint.py` PASS（19 files / 0 violations） | ✅ |
| 菜谱覆盖 | 163 道 / 82-82 食材 / 20-20 高频演示 / underused=0 | ✅ |
| 评审包 | 默认 PASS · pending=1 · fail=0（唯一 F5）；`--strict` FAIL(F5) | ⚠️ 唯一硬闸未过 |
| 成片（候选） | 160.5s / 30 拍 / 32,789,441B / SHA `e27204ab…`；`final.mp4` SHA 一致；VXO v1.1 `L_VXO=0.0757` PASS/healthy（coverage 0.9955）；5 拍 MOTION MIMIC 25.5s | ✅ 技术质量 / ⚠️ F5 待真拍 |
| W6 24h post-fix soak | 17:42 查询：`active`，1707 样本，12:53:44 起跑已 4h48m；App PID 13291 未重启，RSS 95.1MB，MemAvail 47.6MB，45.35°C；预计 12-29 12:53:44 结束 | 🟡 运行中，不写通过 |
| 公开 GitHub | 最新 `1de9d3c` 已推送 `github/main`；`ls-remote` HEAD 一致，GitHub 文件页 HTTP 200 | ✅ |
| F5 镜头缺口 | `02 / 04a / 04b / 05` P0 仍 MISSING；`06_usb_barge / 07c / 08_a` P1 仍缺；W2 标签数据集仍无 | ❌ F5 硬闸 / P1 非阻断 |

**淘汰阶段判断（可裁剪 vs 不可裁剪）**
- **必须保留/补齐（否则初审/形式淘汰）**：P0 `02/04a/04b/05` 真板动态真拍 → 替换 5 拍示意 → 导出正式终稿并跑 `review_packet.py --strict`；补拍前保留 `hybrid_draft` 文件名与 5 拍 `MOTION MIMIC` 标注。
- **终评加分但非初审阻断**：W2 真实厨房 6 场景×≥10 帧标签化评测（脚本 `scripts/w2_kitchen_eval.py` 已就绪，无真实照片返回 INCOMPLETE）；W6 24h soak 等待终态。
- **可裁掉/延后，不阻塞提交**：P1 镜头 `06_usb_barge/07c/08_a`、手动多图合并实拍、45–60s 故事版、5–8 人观众测试、30 分钟远程负载长稳；不要为这些延后 P0 终稿。
- **不要裁掉（合规/诚信）**：内置麦声学打断未通过口径、示意镜头标注、`review_packet` pending/FAIL 如实保留、手机远程确认标规划中、无功率计不写瓦数。

## 0.2 23:06–23:15 淘汰阶段再复审快照（历史快照，已被 §0.3 覆盖）

> 触发：`60bc789` 新感知修复（视觉证据门控热告警 + 陈旧热度 TTL）与 `bd6f0a9` UI 参考图落地后，按用户要求重新复审“可提交 vs 淘汰项”。
> **结论：形式审查与初审仍只剩 F5 真板动态实拍终稿一个硬缺口；W2 真实厨房 6 场景标签集仍缺；W6 24h soak 当前 verdict=FAIL，且本轮采样已被 22:20–22:26 部署与采样器自身缺陷破坏，不能算“运行中待通过”，更不能宣称长稳通过。**

| 审计项 | 23:06–23:15 实测 | 判定 |
|---|---|---|
| 全量测试 | `pytest -q tests`：**2225 passed / 71 skipped / 0 failed**（337.66s，collected 2296）；较 17:45 的 2214 passed 增加 11 个新感知测试 | ✅ |
| 文案/口径 | `claims_lint.py` PASS（19 files / 0 violations） | ✅ |
| 菜谱覆盖 | 163 道 / pool 82 covered 82 ratio 1.0 / underused 0 / demo 20/20 | ✅ |
| 指标真源 | `metrics_report.py` 已刷新：recipes=163 / coverage=82-82 / tests=2296；`docs/METRICS.md` 与 `data/metrics.json` 同步（旧版写 2285 已更新） | ✅ |
| 评审包 | 默认 PASS · tests=2296 · chain ok(9) · pending=1（唯一 F5）· fail=0；`--strict` 仍 **FAIL(F5)** | ⚠️ 唯一硬闸未过 |
| 成片（候选） | 仍为 `video/zaoling_showcase_hybrid_draft_20261228.mp4`：160.5s / 30 拍 / 32,789,441B / SHA `e27204ab…`；VXO v1.1 `L_VXO 0.0757` PASS/healthy；5 拍 `MOTION MIMIC` 共 25.5s；**非终稿** | ⚠️ F5 待真拍 |
| F5 镜头缺口 | P0 `02 / 04a_danger_board / 04b_phone_push / 05` 仍 MISSING；P1 `06_usb_barge / 07c_suspend_resume / 08_a` 与手动多图合并真拍仍缺 | ❌ 唯一初审硬缺口 |
| W2 真实厨房动态 | 仍无 6 场景×≥10 帧真实标签集；`scripts/w2_kitchen_eval.py` 与模板已就绪，无真实照片时返回 `INCOMPLETE`；历史审计/最近 24h 聚合不是标签集精度 | 🟡 终评未闭环 |
| **W6 24h post-fix soak** | **23:13:29 聚合 verdict=FAIL**（`data/board_soak_24h_postfix_20261228_snapshot_2313_fail.json` 已留快照）：samples=3639 / duration=37184.48s（约 10h20m）；reasons=`app_restarts=1`、`stale_audit_samples=2885`、`console_failures=4`、`mem_avail_min_mb=5.1<50.0` | ❌ **FAIL 且本轮无效，需重跑** |
| 真板新感知代码 | `60bc789` 已在 22:20–22:26 部署到 `/maixapp/zaoling`；本地/板端 `kitchen/perception.py`、`state.py`、`patrol.py` md5 一致；当前 App PID **128887**（22:26:05 启动）、console 128792（22:25:55）、watchdog 129038（22:26:15）；4 个 systemd 服务均 active | ✅ 代码已上板 |
| 公开仓库 | 审计起点本地 HEAD `bd6f0a9`（UI 参考截图/文档），`github/main` 与 `origin/main` 均停在 `60bc789`；`bd6f0a9` 未推送（本轮复审随提交同步 main） | ⚠️ 已补推 |
| 工作树杂物 | 未跟踪：`.wrangler/`、`final/.../zaoling_showcase_30microbeats_web.mp4`（5.2M）、`..._web360.mp4`（2.7M）；不是必需提交物，提交前决定保留/清理 | 低 |

### W6 24h FAIL 复核（为什么不能写成“运行中”）

1. **部署打断**：22:20–22:26 真板部署 `60bc789` 新感知代码，旧 App PID 13291 在 22:12 左右退出，22:26:05 新 App PID 128887 启动；console 在 22:10:24、22:12:34、22:16:41、22:25:54 共 4 次 `Connection refused`（与重启窗口一一对应）；`mem_avail_min_mb=5.1` 只在 22:10:24 出现一次（部署窗），随后恢复。
2. **采样器自匹配 bug**：`board_soak.py --app-pattern zaoling/main.py` 的 `find_pids()` 把 soak 自身命令行（含 `--app-pattern zaoling/main.py`）也匹配进去；从 22:12:55 起 `pid` 被记成 soak 自己 **13690**（数值上 13690 < 新 App 128887，取 first 命中的正是 soak），`distinct_pids=[13291,13690]` 既没识别新 App 128887，之后 `app.rss_mb` 实际是 soak 自身约 23MB，不是板端 App（当前 App RSS ~90MB）。
3. **stale 阈值与新省电 cadence 不匹配**：`stale_sec=180`，而 12-28 新省电逻辑在 sleep 下巡检 cadence 为 300s；12:58:39 起即累计 stale，22:28:19 板端因 `sensor_noise` 进入低光休眠后不再巡检（最后审计 22:26:34 safe），23:13 时 `last_age_sec=2814.8`；当前 2885/3639 样本 stale 是采样器口径问题，不是 App 停摆证据，但也意味着当前聚合永远无法 PASS。
4. **结论**：本轮 `board_soak_24h_postfix_20261228` 既被部署打断、又被自身 PID 匹配与 stale 口径污染，**作废重跑**；不得作为“post-fix 24h 通过”或“运行中待通过”提交。重跑前先修 `board_soak.py`（跳过自身/soak 命令行；stale 判定考虑 sleep/低光休眠与 300s cadence），选无部署窗口的 24h 并在结束时拉回 JSON 复核。W6 属终评成熟度，非初审阻断，可与 F5 补拍并行，不因它延后终稿。

### 淘汰阶段判断（23:13 版）

- **必须补齐，否则初审/形式淘汰**：唯一 F5 —— 补 P0 真板动态 `02 / 04a / 04b / 05` 真拍 → 替换 5 拍 `MOTION MIMIC` 示意 → 重渲非 draft 正式终稿 → `review_packet.py --strict` 清零；补拍前保留 `hybrid_draft` 文件名与画面内示意标注，不把草稿当终稿提交。
- **终评加分但非初审阻断**：W2 真实厨房 6 场景×≥10 帧标签化评测（4–8h，最高性价比提分项）；W6 修复采样器后重跑 24h（挂机并行，非阻断）。
- **可裁掉/延后**：P1 镜头 `06_usb_barge / 07c / 08_a`、手动多图合并实拍、45–60s 故事版、5–8 人观众测试、30 分钟远程负载长稳；不要为这些延后 P0 终稿。
- **不可裁（合规/诚信）**：内置麦声学打断未通过口径、示意镜头标注、`review_packet` pending/FAIL 如实保留、手机远程确认标规划中、无功率计不写瓦数、W6 当前 FAIL 如实记录、`UI-CAMERA-REF` 参考合成图不冒充真板新帧。

## 0. 本轮做了什么（先看这里）

1. **修复低光休眠测试回归**：`kitchen/board_ui.py` 中后台巡检遇到的暗帧不再把全局 UI 置为 `low_light_sleep`；只写 `patrol_bg_low_light_skip` 并跳过本轮巡检；低光休眠只冻结巡检页预览/实时刷新，烹饪页/语音页保留实时台面与识别。已入库测试 `tests/test_voice_stuck_restart_fix.py::test_camera_recognize_rate_limited_when_scene_keeps_changing` 恢复通过，并新增 `tests/test_night_low_light_sleep.py::test_recipe_page_dark_frame_background_skip_keeps_live_recognition`。
2. **同时修复板端重启/资源泄漏风险（真实故障链）**：`kitchen/board_ui.py` 增加 `KitchenUI.close()` 显式释放显示/触摸/画布；`scripts/board_run.py` 退出时调用；`scripts/board_watchdog.py` 优先 `switch_app('zaoling')` 拉起（不再每次重启 launcher），解析 `/proc/ax_proc/pool` 并在 AX_POOL 压力 ≥48 时停止拉起/进入冷却；`scripts/deploy_zaoling.sh` 写入 `/tmp/run_app.txt` 等 launcher_daemon 直拉新版（不调用外部 `switch_app`，仅异常兜底重启 launcher）；对应 `tests/test_board_soak_watchdog_dynamic.py` 与部署测试已同步。
3. **补齐远程控制真板证据包**：新增可复算脚本 `scripts/collect_remote_control_evidence.py`，2026-12-28 12:30 CST 真板实采成功：开启远程 → 0.90s 内 `seq 4→6` 全量状态（约 0.45s/次）→ 同模式 `mode=patrol` 控制成功 → 远程点 `ack`（确认在场）被安全边界拦截 → 手动截屏 640×480 → 关闭远程 → 连续 5.0s 心跳（`minimal=true`）。4 条审计记录含完整 SHA-256，真板画面 `assets/demo/remote_control_board_20261228.jpg`（60,701B）。详见 `docs/REMOTE-CONTROL-EVIDENCE-2026-12-28.md`。
4. **同步投稿文档到 31 拍 3 技能口径**（2026-12-29 新增 s05d 真板语音模式实拍 `03.mp4`）：重写/更新 `README.md`、`docs/SUBMISSION.md`、`docs/SUBMISSION-CHEATSHEET.md`、`docs/PROJECT.md`、`docs/DEMO-SCRIPT.md`、`docs/EVAL.md`、`docs/SHOWCASE-VIDEO-2026-12-28.md`、`docs/CRO-SHOWCASE-VIDEO-2026-12-28.md`、`video/SHOTLIST.md`；`scripts/metrics_report.py` 增加 2026-12-27 post-fix clean soak 与省电新逻辑注记。
5. **门禁与公开仓库**：本轮全量测试、`claims_lint.py`、`metrics_report.py`、`coverage_report.py`、`review_packet.py` 实跑并刷新真源；修复与材料提交推送到 `github/main`，推后匿名复核 raw/视频 200。
6. **12:52–12:58 真板实测推进（仍未完成终态，但不再只有「未做」）**：
   - **新省电逻辑真板复测**：`scripts/board_power_bench.py` 补 `--sleep-fps` 与 `sleep_preview_fn=cam.set_power_sleep`，真板停/恢复 launcher 后短测 10.91s（2 轮 dim→sleep→触摸/语音唤醒，`timed_out=false`）；预览刷新 active 3.36→dim 1.19→sleep 0.25fps，CPU busy 26.78%→15.41%，唤醒首帧 552/616ms（较 12-22 旧基线 156/267ms 慢约 0.3–0.4s）；落盘 `data/board_power_retest_20261228.json` 并回填 `docs/POWER-SLEEP.md`/`docs/EVAL.md`/`docs/METRICS.md`。
   - **W2 动态审计刷新**：板端 `board_dynamic_eval.py` 重跑并归档旧 12-23 JSON：`data/board_dynamic_eval.json` 现为 1616 记录 / 1276 轮 / 160.1h、unknown 轮次 20.38%、目标 unknown 14.14%、预筛 56 会话省 38.7%（已见 60s cap）、帧差 902 对动态 24.9%（厨房/办公桌混合）；另落盘最近 24h 真板运行窗 `data/board_dynamic_eval_recent24h_20261228.json`：233 轮 safe 105 / warn 102 / danger 1 / unknown 25（10.73%），提示词锅 104/灶 101/水槽 35；仍**不是**真实厨房 6 场景标签化评测。
   - **W6 post-fix 24h 长稳已启动**：真板 systemd 临时服务 `zaoling-soak24h-20261228.service` 于 12:53:44 启动 `board_soak.py --duration 86400 --interval 10`，输出 `/maixapp/zaoling/data/board_soak_24h_postfix_20261228.{json,jsonl,log}`，预计 2026-12-29 12:53:44 结束；首样本 12:53:55：PID 13291 / RSS 93.4MB / HWM 115.2MB / MemAvailable 68.6MB / 51.35°C。**运行中，不写成通过**。
   - **远程控制真板动态采集 setup**：新增可复用脚本 `scripts/capture_board_ui_clip.py`（默认干跑，`--apply` 才开启远程、点击并在 finally 关闭；按真实时间戳把 640×480 截屏合成 H.264），12:55 真板实采 `assets/demo/board_patrol_ui_clip_20261228.mp4`（22 帧/11.08s，巡检页真实 3 目标告警，点击自动巡检返回「画面无变化」）+ `data/board_patrol_ui_clip_20261228.json`；可作为后续 P0 真板屏幕动态的采集工具，但**不冒充** `02/04a/04b/05` 外部真拍镜头，F5 仍 pending=1。

## 表 1 · 淘汰阶段复审（形式审查 → 初审 F1–F6 → 终评 W1–W6 → 获奖/传播）

| 阶段 | 检查项 | 状态 | 最新证据 / 数字 | 淘汰风险 | 下一步 / 截止 |
|---|---|---|---|---|---|
| 形式审查 | 仓库公开、许可证 | ✅ PASS | `JaceHo/ZaoLing` public、MIT `LICENSE`；本轮修复+文档+远程证据已推 `main`；匿名 raw/视频复核 200 | 低 | 提交前再留一次匿名可访问截图 |
| 形式审查 | 视频 ≤3 分钟 | ⚠️ 格式 PASS、终稿缺 | 本地 `video/zaoling_showcase_hybrid_draft_20261228.mp4`：**175.9s / 32 拍 / 1920×1080 / 24fps / 37,126,975B / SHA `07cb3b40…`**（2026-12-29 23:59 重渲：s03a–c 真板巡检 `02.mp4`；s05a–c 真板警告/真飞书推送/板端确认 `04a_alert_board / 04b_phone_push / 05`；s05d 真板语音模式 `03.mp4`；s07b/s07c 真板任务挂起/恢复 `07c_suspend_resume.mp4`）；-14.1 LUFS / -1.3 dBTP；余 4 拍 `MOTION MIMIC`（s09a–d）17.5s（9.9%）；文件名保留 `hybrid_draft`；VXO（`vxo-loss/1.2`）新片实测 `0.0862` PASS/healthy，评审包 `final.mp4` 已同步新片 | **高：草稿误交会被杀** | 补 true danger 红屏与 P1 后重渲正式终稿；建议 2027-01-10 前提交（截止 2027-01-15） |
| 形式审查 | 敏感信息 / 口径一致 | ✅ PASS | `claims_lint.py`：PASS（19 files，0 violations）；Desktop 原片与大截图不入仓；新截屏为 640×480 板端当前页；管理台 live 页保持 1558/5 条不一致透明；本 R3/远程证据/文档同步 | 低 | 每次改文案重跑 `claims_lint.py` |
| 初审 | F1 动作←判定 | ✅ PASS | `VerifiedActionRunner` / `meta.verify` / 哈希链；黄金路径 chain ok(9)；32 拍 05/05d/07b/07c/10 展示判定→动作→验证→留痕；远程证据也有 `remote_mode`/`remote_blocked` 真实哈希条目 | 低 | 答辩保留 verify/事件行 |
| 初审 | F2 硬件真参与 | ✅ 材料 PASS；视频端改善 | 真板 640×480、管理台镜像、s03 真板巡检、s05 真板警告/真飞书推送/板端确认实拍、s05d 真板语音模式实拍、s07a 真板完成态、s07b/s07c 任务挂起/恢复实拍、live 管理台/手机/真实食材照片；远程控制单次链路实测；余 4 拍标注示意 | 低—中 | 补 s09a–d 真拍与 true danger 红屏 |
| 初审 | F3 场景具体可验证 | ✅ PASS | 一个 Agent 3 技能：自动巡检 + 手机多图补拍/场景隔离；食材池→163 道本地菜谱→分步/计时/任务栈；家庭/营养/记忆；语音上下文+边界；手册多点合并真拍仍未录 | 低—中 | 补手动巡检真板合并录屏或保留测试+live 证据 |
| 初审 | F4 过程可复现 | ✅ PASS（本轮修复后恢复） | 全量 `pytest -q tests` 见下方「本轮门禁实跑」；`claims_lint` 0 违规；`metrics_report` 163 / 82-82 / collected 见门禁；`coverage_report` ratio 1.0 / underused 0 / demo 20/20；公开仓库已推最新 | 低 | 补终稿后重跑四件套并 `--strict` |
| 初审 | F5 流程规格 / 成片 | ⚠️ **PARTIAL 唯一硬缺口** | `review_packet.py` 默认 PASS 但 `pending=1`（成片仍 `hybrid_draft`）；`--strict` 预期 FAIL；32 拍中 4 拍 `MOTION MIMIC`（s09a–d，17.5s）；s03a–c 真板实拍 `02.mp4`；s05a–c 真板/真机实拍 `04a_alert_board / 04b_phone_push / 05`（warn 级，非 danger）；s05d 真板语音模式 `03.mp4`；s07b/s07c 真板任务挂起/恢复 `07c_suspend_resume.mp4`；仍缺 true danger 红屏 `04a_danger_board` 与 P1 `06_usb_barge/08_a`、手动多图合并 | **高：一票否决项** | 补 true danger 红屏与 P1 → 替换剩余 4 拍示意 → 重渲正式终稿 → 去 `hybrid_draft` → strict PASS |
| 初审 | F6 真实性与合规 | ✅ PASS | 余 4 拍画面内标注 `MOTION MIMIC`/`示意补位`；s05 footer 明写「警告（中）· 非 danger 红屏」；s05d 写明是用户先问再回答、不是无条件主动播报；s07b/s07c 写明句间 jump-cut、非单次连续无剪辑录像；营养示例数据 ±30% 非医疗；内置麦复测未通过保留；手机远程确认规划中；远程安全边界拦截写审计；管理台 5 条照片不一致标红 | 低—中 | 终稿保留边界；答辩主动说明 s05 为 warn 级 |
| 终评 | W1 机制主张 | ✅ 强 | 3 技能共用一个 Agent / 同一相机与状态机；动作验证 + 哈希链；32 拍首屏「一个 Agent，3 个技能，帮你打理厨房」；CRO/SHOWCASE 口径统一 | 易被说成普通摄像头 | 口头强调「同一 Agent 复用 + 动作可验证闭环」 |
| 终评 | W2 数字与失败路径 | 🟡 中强（真实厨房动态缺） | 板端 MAP p50 1.29s / max 1.62s；预筛 58.3–75.0%；12-28 刷新动态审计：1276 轮/160.1h（厨房/办公混合）unknown 20.38%、目标 14.14%、预筛 38.7%（56 会话，已见 60s cap）、帧差 902 对动态 24.9%；最近 24h 真板窗 233 轮：safe 105/warn 102/danger 1/unknown 25（10.73%），提示词锅/灶/水槽；32 拍片内有 163 道、15s（演示预设；默认 30s）、unknown、±30%、1558/5 条等小数字；**真实厨房 6 场景×≥10 帧标签化评测未做** | 高：缺标签集精度 | 4–8h 标签化评测，落盘可复算 JSON + 真实 unknown 率 |
| 终评 | W3 模型相关性 | ✅ 强 | MiniCPM-V 4.7-1B + MiniCPM-o 5.5 Realtime + VoxCPM2 + SenseVoice + YOLO11 Pose；163 道本地菜谱确定性检索；架构一页图分层流程图在 32 拍 s11a/b；模型做看/听/问、确定性工程做菜谱兜底 | 菜谱检索被误读不用模型；内置麦未通过 | 视频/答辩继续说清分工与边界 |
| 终评 | W4 传播价值 | 🟡→中强 | VXO（`vxo-loss/1.2`）32 拍新片实测 `L_VXO 0.0862`（`L_top 0.0540`/`L_bottom 0.1024`，PASS/healthy，coverage 0.9955）；旧 30 拍 0.0757 为旧 hash 历史；32 拍单拍 ≤8s；live 管理台/手机/板端/食材图 + 真板动态 s03/s05/s05d/s07b/s07c；余 17.5s（9.9%）为 MOTION MIMIC；无观众 5 秒测试（E1），无 45–60s 故事版 | 中 | 剪 45–60s 故事版 + 5–8 人 6 秒测试 + 补 s09a–d 真拍 |
| 终评 | W5 文档-代码-演示一致 | ✅ 强（本轮同步后） | `claims_lint` PASS（19 files / 0 violations）；`review_packet` 默认 PASS（tests=2304 / chain ok(9) / pending=1 / fail=0），`--strict` FAIL（仅 F5）；全量 pytest 2233 passed / 71 skipped（collected 2304，2026-12-30）；R3/SHOWCASE/CRO/README/SUBMISSION/SHOTLIST/PROJECT/DEMO 更新到 32 拍/37.13MB/SHA 07cb3b40/s03 真拍 02/s05 真拍 04a_alert_board+04b_phone_push+05/s05d 真拍 03/s07b/c 真拍 07c/4 拍示意（17.5s）；VXO 32 拍新片实测 0.0862 已同步（旧 0.0757 仅历史） | 低—中 | 提交前最终门禁再跑一遍；公开 HEAD 与文档同步 |
| 终评 | W6 完整度 / 成熟度 | 🔴 24h 长稳 FAIL / 作废重跑 | 看门狗 kill -9 恢复 3.523s（旧实测）；AX_POOL 防护 + 优先 switch_app + UI close 已在真板 3 轮正常重启 + 2 轮 SIGKILL 验证（常驻池 20/64，`docs/AX_POOL-LEAK-FIX-2026-12-28.md`）；post-fix clean soak 361.95s WARN 仅 `stale_audit_samples=3`；**12-28 12:53:44 启动的 24h post-fix soak 已于 23:13 聚合 verdict=FAIL（部署打断 + 采样器自匹配 bug + stale 阈值与新省电 cadence 不匹配），整轮作废，见 §0.2 与 `data/board_soak_24h_postfix_20261228_snapshot_2313_fail.json`；采样器缺陷已修复（skip self/wrapper、stale 420s、低光休眠不计 stale，19 单测通过），真板当前不可达待重跑**；新省电逻辑仅真板短测 10.91s（sleep 预览 0.25fps/CPU 15.41%/唤醒首帧 552–616ms，`data/board_power_retest_20261228.json`），仍非长稳 | 中—高 | `board_soak.py` 已修（19 单测通过）；真板可达后无部署窗重跑 24h 并拉回 JSON；保留本次 FAIL 证据 |
| 获奖 / 传播 | 故事化叙事 | 🟡 有上升空间 | 32 拍叙事 + 真实 live 页面 + 真板动态 s03/s05/s05d/s07b/s07c + 远程证据 + 诚实边界；语音动态仍 17.5s 示意 | 中 | 补 s09a–d 真拍 + 45–60s 故事版；答辩备「OOM→修复→复测」「AEC 失败不吹」 |
| 提交 | 问卷 / 回执 | ⚠️ 未提交 | `docs/SUBMISSION.md` 入口 `https://modelbest.feishu.cn/share/base/form/shrcnmHMTNWMrPKwNVX6mgv4F2b`；截止 2027-01-15（还剩约 18 天）；无回执截图 | 截止风险 | 补完 P0 终稿 → 填问卷 → 回执存 `~/cowork/scratch/pinecam-spark/` |

### 本轮门禁实跑（以本次最终输出为准）

| 门禁 | 结果 |
|---|---|
| 全量 `pytest -q tests` | **2233 passed / 71 skipped / 0 failed**（236.28s；2026-12-30 复核，collected 2304） |
| `claims_lint.py` | PASS（19 files，0 violations，2026-12-30 复核） |
| `metrics_report.py` | recipes=163 / coverage=82-82 / tests=2296（上次刷新 12-28；本轮未重跑） |
| `coverage_report.py` | total=163 / pool=82 / covered=82 / ratio=1.0 / underused=0 / demo 20/20 |
| `review_packet.py`（默认） | PASS · tests=2304 · chain ok(9) · pending=1（唯一 F5 真板实拍成片） · fail=0（2026-12-30） |
| `review_packet.py --strict` | FAIL · fail=1（F5）· pending=1；补完真板动态终稿后必须清零（2026-12-30 实跑） |
| 远程控制真板证据 | 12:30:09 CST 单次链路：开启 73.2ms；全量状态 seq 4→6 / 0.90s；`mode patrol` 231.6ms；`tap ack` blocked=true/152.4ms；JPEG 60,701B/640×480/HTTP 200；关闭后 5.0s 心跳、minimal=true、remote_enabled=false；4 条审计记录含 SHA-256 |
| 远程控制动态采集（新增） | `capture_board_ui_clip.py --apply --tap patrol`：22 帧 / 11.08s / 640×480 / H.264 672KB；`tap patrol` 返回 ok（1061.9ms），巡检审计返回「画面无变化」；finally 远程关闭成功；已存 `assets/demo/board_patrol_ui_clip_20261228.mp4` |
| 新省电逻辑真板复测 | 10.91s / 2 轮 / `timed_out=false` / `touch_woke=true` / `voice_woke=true`；预览刷新 active 3.36→dim 1.19→sleep 0.25fps；CPU 26.78%→15.41%；唤醒首帧 552/616ms；`data/board_power_retest_20261228.json` |
| W2 动态审计刷新 | 1616 记录 / 1276 轮 / 160.1h；unknown 轮次 20.38% / 目标 14.14%；预筛 56 会话省 38.7%（cap 已见）；帧差 902 对动态 24.9%；最近 24h 真板窗 233 轮（safe 105 / warn 102 / danger 1 / unknown 25，10.73%） |
| W6 post-fix 24h soak | **23:13 聚合 verdict=FAIL，整轮作废重跑**（samples=3639 / 37184s；`app_restarts=1`、`stale_audit_samples=2885`、`console_failures=4`、`mem_avail_min_mb=5.1`）；快照 `data/board_soak_24h_postfix_20261228_snapshot_2313_fail.json` |

## 表 2 · 全量总表（aspects / status / todos / time-cost / 升级与获奖点）

| 方面 | 状态 | 待办 | 时间 / 成本 | 升级 / 获奖点 |
|---|---|---|---|---|
| 公开 GitHub 仓库 | ✅ 最新 `8f5c143` 已推 `github/main` 与 `origin/main`；`ls-remote` 两端一致（2026-12-29 22:10） | 提交前留一次可访问截图 | 已完成，0 现金 | F4 过程可复现；避免评委看到旧 159s 成片与旧 README |
| 当前 32 拍成片（本地） | ✅ 175.9s / 32 拍 / 37,126,975B / SHA `07cb3b40…`；s03 真拍 02、s05 真拍 04a_alert_board/04b_phone_push/05、s05d 真拍 03、s07b/s07c 真拍 07c；余 4 拍示意（17.5s）；SRT 32 条；接触表 6×6；`final/final.mp4` 已同步新主成片；VXO 32 拍新片复测 `0.0862` PASS/healthy | 补 true danger 红屏与 P1，替换剩余 4 拍示意，导出正式终稿 | 重渲 0.5h，0 现金 | W4/W5 成片可复算；VXO 读数已闭环 |
| 真素材 / live 素材库 | ✅ 2026-12-28 live 17 张 + 12-27 派生 14 项 + `assets/demo` 共 55 项（2026-12-29 实测，含 `02/04a/04b/05/03` 新增真拍静帧与远程控制板端截屏）；live 素材 manifest 与 `docs/LIVE-MEDIA-INGEST-2026-12-28.md` 在库 | 补真板 true danger 红屏/喊话；补 `06_usb_barge / 08_a` 与手动多图合并真拍 | 1–2h 拍摄，0 现金 | 替换示意拍；F2/F5/W4 真实感 |
| 远程控制证据 | ✅ `scripts/collect_remote_control_evidence.py` + `data/remote_control_evidence_20261228.json` + `assets/demo/remote_control_board_20261228.jpg` + `docs/REMOTE-CONTROL-EVIDENCE-2026-12-28.md`；新增 `scripts/capture_board_ui_clip.py` + `assets/demo/board_patrol_ui_clip_20261228.mp4` + `data/board_patrol_ui_clip_20261228.json`（12:55 真板巡检页 22 帧/11.08s 动态截屏轮询，finally 关闭远程） | 30 分钟负载/长稳另跑 `docs/REMOTE-LOAD-BENCH.md`；手机远程确认仍规划中；UI 片段不是外部真拍 P0 镜头 | 单次 12.3s + 11.08s 截屏片段已做；长稳另计 | 真板查看/控制/截屏/留痕证据；后续 P0 屏幕动态采集工具就绪 |
| 质量门禁 | ✅ 全量 pytest **2233 passed/71 skipped/0 failed**（236.28s，2026-12-30，collected 2304）；claims PASS 19/0；review 默认 PASS（tests=2304 / pending=1 / fail=0）；strict FAIL（仅 F5）；metrics/coverage 上次刷新为 12-28（tests=2296 / ratio 1.0 / demo 20/20） | 成片后重跑四件套并 `--strict` 清零 | 每次 4–6min，0 现金 | F4/W5 可复算；`review_packet` 只统计 collected，全量 pytest 仍须独立看红绿 |
| 低光/实时识别修复 | ✅ 后台巡检暗帧只跳过本轮，不冻结烹饪页实时台面/识别；`low_light_sleep` 仅冻结巡检页；新增回归测试通过 | 真板暗光复测（可选）：真板低光下烹饪页实时识别 | 0.5h，0 现金 | F4 质量稳定；修复此前确定性回归 |
| 板端重启 / AX_POOL 防护 | ✅ 代码+单测：`KitchenUI.close()`、`board_run` 退出释放、看门狗优先 `switch_app`、`/proc/ax_proc/pool` ≥48 停止拉起/冷却、`deploy_zaoling.sh` 写 `run_app.txt` 由 launcher_daemon 直拉（不重启 launcher；异常兜底）；部署测试同步 | 下次真板部署后跑一次 kill -9 自恢复与 8h/24h soak，刷新证据 JSON | 0.5h + soak，0 现金 | W6 长稳/成熟度；避免真板 OOM/池耗尽死机 |
| 任务挂起 / 恢复会话栈 | ✅ 内核+板端部署；`07c_suspend_resume.mp4`（16.0s）已接入 s07b/s07c 真板实拍（真人口令先停一下/回来继续 + 挂起徽标 + 第 1/5 步 + 计时 10:00→9:41；4 段句间 jump-cut） | 无（不宣称内置麦声学打断；已有 07c 证据 `data/shot_07c_processing_20261229.json`） | 已完成，0 现金 | 差异化：可中断/恢复/查询，真板实拍可验 |
| 动作验证链 | ✅ Root/verify 链+哈希；s10a 展示 | 补真拍 `08_a.mp4` 动作→验证→留痕镜头 | 0.5h 录屏，0 现金 | W1 + W5 留痕一致 |
| 内置麦声学打断 | ✅ 已知未通过：`data/board_barge_builtin_retest_2026-12-27.json` 5 组失败 JSON；口径统一「近端输入路径支持随时打断；内置麦声学打断未通过（2026-12-27 复测）」 | 不宣传内置麦可随时打断；只拍 QA USB 近端打断 | 录镜头 0.5h；DSP 1–2d 可选 | 诚实边界 = F6 加分 |
| 真板实拍成片（F5） | ⚠️ **PARTIAL 唯一硬缺口**；pending=1；**02、s05 三段、s05d 真板语音 03、s07b/s07c 任务栈 07c 已接入**；余 s09a–d 示意 + true danger 红屏缺 | 补 true danger 红屏 → 替换剩余 4 拍示意 → 重渲终稿；P1 可延后 | 拍摄 0.5–1h；重渲 0.5h，0 现金 | 唯一直接过初审的硬门 |
| 真实厨房动态评测（W2） | 🟡 仍未完成标签集：12-28 刷新历史审计 1276 轮/160.1h（厨房/办公混合）unknown 20.38%、预筛 38.7%（56 会话，已见 60s cap）、帧差 902 对动态 24.9%；最近 24h 真板窗 233 轮 unknown 10.73%（safe 105/warn 102/danger 1/unknown 25，锅/灶/水槽提示词）；**不是 6 场景标签化评测**；已备入口脚手架 `scripts/w2_kitchen_eval.py` 与 `data/w2_kitchen_manifest_template.csv` | 6 场景×≥10 帧标签化：空灶/沸腾蒸汽/明火离人/人进出/弱光逆光/水槽线缆干扰；落盘 `manifest.csv` + 可复算 JSON（脚本无真实照片时返回 INCOMPLETE） | 4–8h，0 现金 | 终评最高性价比提分项 |
| post-fix 24h 长稳（W6） | ❌ **FAIL / 作废重跑**：12-28 12:53:44 启动的 24h soak 于 23:13 聚合 verdict=FAIL（samples=3639 / duration=37184s；reasons=`app_restarts=1`、`stale_audit_samples=2885`、`console_failures=4`、`mem_avail_min_mb=5.1<50`），快照 `data/board_soak_24h_postfix_20261228_snapshot_2313_fail.json`；原因：22:20–22:26 部署打断 + `board_soak.py` 自身 PID 匹配 bug + stale 阈值 180s 与新省电 sleep cadence 300s 不匹配；**采样器已修（19 单测通过：skip self/wrapper、stale 默认 420s、低光休眠豁免），真板当前不可达** | 真板可达后选无部署窗口重跑 24h 并拉回 JSON 复核；不宣称通过 | 24h 挂机，0 现金 | 回答「会不会挂」；讲清 OOM→修复→复测；当前不宣称通过 |
| 新省电逻辑（`beebf5a`） | ✅ 已做真板短测复测：`data/board_power_retest_20261228.json`（10.91s/2 轮/`timed_out=false`/`touch_woke=true`/`voice_woke=true`）；sleep 预览刷新 0.25fps、CPU 26.78→15.41%、唤醒首帧 552/616ms（比旧 156/267ms 慢 0.3–0.4s）；`scripts/board_power_bench.py` 已加 `--sleep-fps`；旧 12-22 基准保留；真板当前不可达未重测 | 长稳/纯光照变化不误唤醒随 24h soak/单测覆盖；无功率计不写瓦数 | 短测已完成，0 现金 | 成熟度加分；诚实写出 1fps 重开唤醒变慢的代价 |
| 手机远程确认 | ⚠️ 规划中（未上线）：`/control` 仅查看/控制；远程点 `ack` 被拦截并写审计 | 保持标注「规划中」，不投入本轮 | 0 | F6 合规，不虚报 |
| 文档 / 口径同步（R3） | ✅ README / SUBMISSION / CHEATSHEET / PROJECT / DEMO / EVAL / SHOWCASE / CRO / SHOTLIST / METRICS / REVIEW-PACKET 已同步；R3 即本文件 | 终稿后更新数字与 README/视频哈希；重跑 claims_lint | 0.5h，0 现金 | W5 文档-代码-演示一致 |
| 架构一页图 / 11 场 | ✅ 分层流程图（板端边缘→模型路由→MiniCPM 节点→确定性闭环），`assets/demo/architecture_one_pager.png` + 11 场 14s | 终稿保留 | 已完成，0 现金 | W3 模型相关性可视化 |
| 获奖 / 传播故事 | 🟡 32 拍 + live 页面 + 真板动态 s03/s05/s05d/s07b/s07c + 远程证据 + 诚实边界；17.5s 示意；无 45–60s 故事版 | 补 s09 真拍 + 剪 45–60s 故事版 + 答辩页 OOM/AEC | 1–2h，0 现金 | 从「能过初审」抬到「主奖/社区传播」 |
| 提交问卷 / 回执 | ⚠️ 未提交；`docs/SUBMISSION.md` 有入口与截止 2027-01-15；距截止约 18 天 | 补完 P0 → 出终稿 → 填飞书问卷 → 回执存 `~/cowork/scratch/pinecam-spark/` | 0.5h，0 现金 | 完成正式投稿闭环 |

## 表 3 · 材料 / 脚本 / 文档 / 代码库总览

| 类别 | 关键文件 | 作用 / 状态 |
|---|---|---|
| 最新复审总表 | `docs/SUBMISSION-READINESS-2026-12-28-R3.md`（本文件）；`docs/SUBMISSION-READINESS-2026-12-27-R2.md` 历史快照 | 当前唯一最新总表；R2/R1 只作历史 |
| 提交入口与速查 | `docs/SUBMISSION.md`、`docs/SUBMISSION-CHEATSHEET.md`、`docs/PROJECT.md`、`docs/DEMO-SCRIPT.md` | 材料清单/问卷入口/初审映射/3 技能脚本/边界口径已更新 |
| 当前成片与审计 | `video/zaoling_showcase_hybrid_draft_20261228.mp4`、`video/zaoling_showcase_20261228.zh.srt`、`video/storyboard_showcase_contact_sheet_20261228.png`、`data/showcase_film_20261228.json`、`data/shot_04_05_processing_20261229.json`、`data/shot_03_processing_20261229.json`、`data/shot_07c_processing_20261229.json`、`docs/SHOWCASE-VIDEO-2026-12-28.md`、`docs/VXO-AUDIT-SHOWCASE-2026-12-28.md`、`docs/CRO-SHOWCASE-VIDEO-2026-12-28.md`、`final/zaoling-showcase-vxo-audit-20261228/` | 175.9s / 32 拍 / 37,126,975B / SHA `07cb3b40…`；s03 真拍 02、s05 真拍 04a_alert_board/04b_phone_push/05、s05d 真拍 03、s07b/s07c 真拍 07c；-14.1 LUFS / -1.3 dBTP；4 拍示意 17.5s；`final/final.mp4` 已同步新片且 VXO `vxo-loss/1.2` 实测 `0.0862` PASS/healthy；web 预览已更新（6.75M / 3.19M） |
| 远程控制证据 | `scripts/collect_remote_control_evidence.py`、`data/remote_control_evidence_20261228.json`、`assets/demo/remote_control_board_20261228.jpg`、`docs/REMOTE-CONTROL-EVIDENCE-2026-12-28.md` | 2026-12-28 12:30 真板单次链路实测：开启/全量状态/控制/安全拦截/截屏/关闭 5s 心跳；4 条审计含 SHA-256 |
| Live 素材与摄入 | `docs/LIVE-MEDIA-INGEST-2026-12-28.md`、`data/live_media_ingest_20261228.json`、`assets/demo/live_*_20261228.*`、`docs/DESKTOP-MEDIA-INGEST-2026-12-27.md` | 2026-12-28 live 17 张管理台/手机/板端/真实食材图；旧 Desktop 派生 12 项；原始 Desktop/live 原始截图不入仓 |
| 真机评测与证据 | `docs/EVAL.md`、`docs/METRICS.md`、`data/metrics.json`、`docs/POWER-SLEEP.md`、`data/board_soak_postfix_20261227.json`、`data/board_soak.json`、`data/board_soak_24h_pre_console_fix.json`、`data/board_dynamic_eval.json`、`data/board_dynamic_eval_20261223.json`、`data/board_dynamic_eval_recent24h_20261228.json`、`data/board_power_retest_20261228.json`、`data/board_power_test.json`、`data/board_barge_builtin_retest_2026-12-27.json`、`data/board_watchdog_restart_test.json`、`docs/AX_POOL-LEAK-FIX-2026-12-28.md` | 12-28 新省电短测 10.91s；动态审计刷新 1276 轮/160.1h + 最近 24h 233 轮；24h post-fix soak 板端运行中（未终态）；post-fix 362s WARN；旧 24h FAIL 保留；内置麦未通过 JSON；看门狗 3.523s 历史；AX_POOL 池耗尽根治已验证 |
| 质量门禁脚本 | `scripts/claims_lint.py`、`scripts/metrics_report.py`、`scripts/coverage_report.py`、`scripts/review_packet.py`、`scripts/golden_path_demo.py` | 本轮实跑；`metrics_report.py` 已纳入 post-fix clean soak 与省电新逻辑边界；review 默认 PASS pending=1 / strict FAIL F5 |
| 视频与素材脚本 | `scripts/build_showcase_film_microbeats.py`、`scripts/build_showcase_film.py`、`scripts/prepare_showcase_20261228.py`、`scripts/make_architecture_onepager.py`、`scripts/ingest_desktop_media.py`、`scripts/build_real_footage_preview.py` | 可复算：raw→派生→32 拍成片→接触表/SRT/metadata；架构图自动生成 |
| 真板/评测/部署脚本 | `scripts/board_run.py`、`scripts/board_watchdog.py`、`scripts/board_soak.py`、`scripts/board_dynamic_eval.py`、`scripts/board_barge_probe.py`、`scripts/board_power_bench.py`、`scripts/capture_board_ui_clip.py`、`scripts/collect_remote_control_evidence.py`、`scripts/w2_kitchen_eval.py`、`scripts/deploy_zaoling.sh` | 看门狗/deploy：优先 switch_app、AX_POOL 压力保护、KitchenUI.close 释放、run_app.txt 直拉；`board_power_bench.py` 新增 `--sleep-fps`/按状态聚合；`capture_board_ui_clip.py` 真板 UI 动态截屏采集；`w2_kitchen_eval.py` 6 场景标签集入口校验（无真实帧返回 INCOMPLETE） |
| 代码库：本轮相关 | `kitchen/board_ui.py`（后台暗帧跳过 + `low_light_sleep` 仅巡检页阻塞 + `close()`）、`scripts/board_run.py`、`scripts/board_watchdog.py`、`scripts/deploy_zaoling.sh` | 低光回归已修；AX_POOL/重启链加固 |
| 测试：本轮 | `tests/test_voice_stuck_restart_fix.py`（原失败已通过）、`tests/test_night_low_light_sleep.py`（新增 recipe 暗帧保持 live 识别测试）、`tests/test_board_soak_watchdog_dynamic.py`（AX_POOL 阈值/switch_app 测试）、`tests/test_p0_feedback_console_metrics.py`（部署测试同步 run_app/launcher_daemon 口径）、round4/5 hardware angles | 全量 2231 passed / 71 skipped / 0 failed（201.98s，collected 2302；2026-12-29 23:59 复核） |
| 对外文档 | `README.md`、`docs/EVAL.md`、`docs/METRICS.md`、`docs/REVIEW-PACKET.md`、`video/SHOTLIST.md`、`docs/REMOTE-LOAD-BENCH.md` | README/SHOTLIST/EVAL 已同步；REMOTE-LOAD-BENCH 保留三态 60s 负载与 30 分钟长稳未通过历史 |
| 待补真拍 | P0：true danger 红屏/喊话 `04a_danger_board.mp4`（`04a_alert_board/04b_phone_push/05` 已以 warn 级真拍补齐；`02.mp4` 已接 s03）；P1：`06_usb_barge.mp4`、`08_a.mp4`、手动多图合并（`03.mp4` 已接 s05d；`07c_suspend_resume.mp4` 已接 s07b/s07c） | 补齐后重渲终稿并跑 `review_packet.py --strict` |

## 表 4 · 官方材料清单速查（可直接照此提交）

| 官方要求 | 当前提供物 | 状态 | 缺口 / 备注 |
|---|---|---|---|
| 演示视频 ≤3min | `video/zaoling_showcase_hybrid_draft_20261228.mp4`（175.9s，32 拍，SHA `07cb3b40…`，s03 真拍 02、s05 真拍 04a_alert_board/04b_phone_push/05、s05d 真拍 03、s07b/s07c 真拍 07c；VXO 待新片复测）+ SHOWCASE/SHOTLIST | ⚠️ 候选，F5 pending | 4 拍示意 17.5s（s09a–d）；true danger 红屏与 06/08_a、手动多图合并仍缺；终稿前不删 `hybrid_draft` |
| 项目说明 | `docs/PROJECT.md`（v3.7 3 技能）+ `docs/PITCH.md` + `docs/SUBMISSION.md` | ✅ | 终稿后更新成片 SHA/链接 |
| 开源仓库 | `https://github.com/JaceHo/ZaoLing`（public，MIT；本轮已推送） | ✅ | 提交前匿名复核 200 与公开 HEAD |
| 事件日志样本 | `data/events.jsonl` 夹具/事件链；`scripts/golden_path_demo.py` chain ok(9)；live 管理台 1558 条/5 条不一致透明；远程 4 条审计哈希 | ✅ | 视频/文档口径一致；不藏失败项 |
| 真机评测 | `docs/EVAL.md` + `docs/METRICS.md`（MAP p50 1.29s / max 1.62s；预筛 58.3–75%；12-28 动态审计 1276 轮/160.1h + 最近 24h 233 轮 unknown 10.73%；新省电短测 sleep 0.25fps/CPU 15.41%/唤醒 552–616ms；post-fix 362s WARN；看门狗/内置麦边界） | 🟡 部分 | W2 真实厨房 6 场景标签化评测未完成；W6 post-fix 24h 已 FAIL/作废重跑（先修采样器再重跑，不宣称通过） |
| 远程控制/日志/截图证据 | `docs/REMOTE-CONTROL-EVIDENCE-2026-12-28.md` + JSON + 640×480 真板截图 | ✅ | 单次链路实测；30 分钟长稳未过；手机远程确认规划中 |
| 提交问卷 | `docs/SUBMISSION.md` 入口 + 截止 2027-01-15 | ⚠️ 未提交 | 补 P0 终稿后填；回执存 `~/cowork/scratch/pinecam-spark/` |

**一句话结论（2026-12-29 23:59 更新）**：s03 真拍 `02.mp4`、s05 真拍 `04a_alert_board / 04b_phone_push / 05`（warn 级，非 danger）、s05d 真板语音 `03.mp4` 与 s07b/s07c 真板任务挂起/恢复 `07c_suspend_resume.mp4` 已接入，成片 175.9s / 32 拍 / SHA `07cb3b40…`，余 4 拍示意（s09a–d，17.5s）；现在唯一能直接踩死初审的仍是 **F5 真板动态实拍终稿（true danger 红屏/喊话仍缺；成片仍 `hybrid_draft`）**；W2、W6 重跑与新片 VXO 复测仍为非阻断项。
