# 灶灵 ZaoLing · 2026-12-28 完整成片候选与脚本（三个本事厨房 Agent · 32 拍 VXO 版；正文为历史快照，当前见 v16 横幅）

> **2027-01-01 v21 开头两拍重设计（当前最新）**：用 VXO 审计整支蓝图并重设计前两拍：s01a 5.76s 真实厨房全幅海报钩子（右侧去手机支架实拍 + 左侧超大「多功能厨房 / Agent」+「巡检 · 烹饪 · 语音，三技能助理」+「真实厨房实拍」「电磁炉也能用」），口播「多功能厨房 Agent，巡检、烹饪、语音。三技能助理。」（5.64s）；s01b 5.9s「三样本事，各管一件事」+ 三张真板证据卡（巡检安全屏 / 琥珀核桃仁 / 语音记忆界面；看安全 / 管一餐 / 随时问；卡片细目与口播去重），口播「巡检看安全，烹饪管一餐；语音随时问，问完就回原模式。」（5.69s）；片尾 s12a/s12b 不变，其余 29 拍时间相对 v21c 后移 1.18s（相对 v21d 后移 0.78s）；成片 31 拍 / 179.163s / 4299 帧 / 1080p / 39,730,918B / SHA-256 `6b19d174…` / -14.6 LUFS / -2.1 dBTP；VXO 显式主蓝图 `L_VXO=0.0895`（L_top 0.0653 / L_bottom 0.1138；v20=0.1006）/ healthy / gate PASS / coverage 0.9955。
>
> **2027-01-01 v20 口号刷新（历史基线 v20，已被 v21 取代）**：片头 s01a 4.6s，左标题「多功能厨房 Agent / 巡检 · 烹饪 · 语音助理」+ 副句「安全巡检 · 烹饪教学 · 语音问答」，口播「多功能厨房 Agent，巡检、烹饪、语音助理。」（4.39s，收尾约 0.6s）；片尾 s12a 3.2s，品牌名 +「您的家庭厨房智能助理」，口播「灶灵，您的家庭厨房智能助理。」（3.00s），小字「一块松果 CAM · 电磁炉也能用 · 语音问完自动回原模式」；s01b 4.8s、s12b 4.5s CTA 不变；全片 31 拍 / 176.903s / 4245 帧 / 1920×1080 / 38,307,423B / SHA-256 `1442f0a5edf8feb3209dde61a5fbdf5c1f74621dfbf841fa160a393a25c55a24` / VXO `L_VXO=0.1006`（L_top 0.0868 / L_bottom 0.1145）/ gate PASS / healthy / coverage 0.9955；TTS run `zaoling-microbeats-edge-zf-xiaoxiao-slogan-v20`。
>
> **2027-01-01 v14 s09a 去掉多余「小灵」语音（历史基线 v14，已被 v15 取代）**：s09a 真板原声里用户问「小灵你好，今天该吃什么了」后，小灵回答开头多重复了一次「小灵」；已从素材 `10_voice_meal_memory.mp4` 的 2.9–4.22s（raw d7cb 约 42.0–43.2s）切掉重复唤醒词，保留用户「小灵你好」与干净回答「今天刚做好…可以去热吃哦」（2.92s 起播），尾部静音保持 7.5s 槽位；总时长 178.403s、其余 31 拍与音频隐私规则未改；成片 178.403s / 38,417,633B / SHA-256 `18073313d9b839a7d256aa9c819a7e5860e332d4a5f31bf2d4cec91fc0ff21b6`；VXO `L_VXO=0.0863` / `gate=PASS` / `coverage=0.9955` / `E1-measured`；记录 `data/showcase_xiaoling_trim_v14_20270101.json`。

> **2027-01-01 v13 s02b 文案按用户口径（历史基线 v13，已被 v14 取代）**：旁白改为「手机拍照补食材；远程运维省电刷新，能随时关闭，五分钟没操作也能自动关闭。」（7.488s，仍在 7.6s 槽位内，总时长 178.403s 不变），画面同步改为「可随时关闭 · 5 分钟没操作也能自动关闭」；其余 31 拍与音频隐私未改；成片 178.403s / 38,409,567B / SHA-256 `fb5cf972c0fadcc49cf9d4829f4498c38e485791fbfa2682990970b759c937c0`；VXO `L_VXO=0.0863` / `gate=PASS` / `coverage=0.9955` / `E1-measured`；记录 `data/showcase_auto_close_wording_v13_20270101.json`。

> **2027-01-01 v12 s02b 自动关闭文案修正（历史基线 v12，已被 v13 取代）**：s02b 旁白把有歧义的「五分钟不用自动关」修正为「五分钟没操作自动关闭」（重录 7.272s，原 7.6s 槽位不变，总时长仍 178.403s），画面同步改为「5 分钟无操作自动关闭 · 可随时手关」；其余 31 拍、画面素材、音频隐私与真声段未改；成片 178.403s / 38,413,369B / SHA-256 `c5ed07f397333a9781b5bf7a08859239a1c7d7499b225fd97e187f43cc6f7b98`；VXO `L_VXO=0.0863` / `gate=PASS` / `coverage=0.9955` / `E1-measured`；记录 `data/showcase_auto_close_wording_v12_20270101.json`。

> **2027-01-01 v11 3 技能分工与全片去重复标签（历史基线 v11，已被 v12 取代）**：s01b 标题改为「3 个技能，各管一件事」、旁白重录为「三个技能，各管一件事。」（2.54s，替换含糊的「巡检、烹饪、语音，都会。」），三张卡保留明确分工（巡检=安全 / 烹饪=一餐 / 语音=对话）；全片去掉左上与右上章节 pill 重复的 kicker pill（s01b 的「3 技能」、s09a 的「语音 · 饮食记忆」等全部去重），s01b 底部 footer 改为素材溯源、不再重复三连句；成片 178.403s / 38,394,562B / SHA-256 `f93dfb9c2fbb95c4bcace004ec54377bf30917caf60c06939d9c3b8129375048`；VXO `L_VXO=0.0863` / `gate=PASS` / `coverage=0.9955` / `E1-measured`；记录 `data/showcase_skills_clarity_v11_20270101.json`。

> **2027-01-01 v10 voice label cleanup（历史基线 v10，已被 v11 取代）**：s09a 饮食记忆拍去掉与右上章节 pill 重复的左上「语音 · 饮食记忆」kicker，并去掉与底部 provenance 重复的「真板原声：用户问吃什么，小灵按饮食记忆回答」副标题；右上 `23/32 · 语音 · 饮食记忆` 与底部完整原声/匿名化说明保留；仅 s09a 文字层变化，成片 178.403s / 38,714,623B / SHA-256 `266bea9915cd53a836b95eeaf4e6259a3a1f3d116c5c16cd178f7543946e9d9a`；记录 `data/showcase_voice_dup_fix_v10_20270101.json`。

> **2027-01-01 v9 ops clarity（历史基线 v9，已被 v10 取代）**：s02b 总览页改为「管理台 · 补食材 / 远程运维」：capture 明示=手机补食材（拍冰箱/橱柜→记进食材本），control 明示=管理台「远程控制」Tab + 手机 /control 同套运维通道；补上省电刷新（关闭仅 5 秒最小心跳，0 截屏 / 0 轮询）、无操作 5 分钟自动关闭、可随时手动关、仅私网可用、点画面即点板端、远程不能确认在场；远程控制图改用管理台远程控制 Tab + 手机 /control 合成说明图 `assets/demo/live_remote_dual_20270101.png`；s01b 3 技能卡改为 巡检=安全（自动巡检/手机补拍）/ 烹饪=一餐（食材池/分步教学）/ 语音=对话（小灵唤醒/带上下文），去掉三张卡重复「同一个 Agent」；厨房主视觉 `assets/demo/kitchen_hero_nostand_20270101.png` 由原帧 AI 修图移除台面手机支架（原 `kitchen_hero_20261227.png` 保留作溯源）；s02b 旁白重录为「手机拍照补食材；远程运维省电刷新，五分钟不用自动关，也能随时手关。」（6.768s），其余 16 条 TTS 与 15 拍真实交互人声内容未改（整体响度归一使语音增益 2.3→2.2 dB）；终稿 178.403s / 38,718,297B / SHA-256 `75d4eb9e…`；记录 `data/showcase_ops_clarity_v9_20270101.json`、`data/kitchen_hero_nostand_20270101.json`。

> **2027-01-01 v8 visual（历史基线）**：s08a/s08b/s08c 营养 UI 卡不再用无实时帧占位的旧真板快照，改为当前 KitchenUI 离屏渲染 `data/board_nutrition_ui_live_20270101.png`（640×480；实时台面格填入 W2 真板相机帧 `video/w2_frames/w2_feiteng_zhengqi_06.jpg`，非空占位；营养数字为预置 1 顿示例数据，标签「板端 UI 渲染 · 营养示例数据」，非真板截图）；仅 s08 画面变化，音频内容与 v7 一致（解码 PCM MD5 `64c149a5c8b58fd86fe5531550b29411`）；v8 终稿 178.403s / 37,923,835B / SHA-256 `41fec12f…`（已被 v9 替代）；记录 `data/board_nutrition_ui_live_20270101.json`、`data/showcase_nutrition_live_ui_v8_20270101.json`。

> **2027-01-01 audio privacy fix v7（历史基线 audio v7，已被 v9 取代；优先于以下更早历史正文）**：按用户 00:50 截图定位，真正混入的其他家人聊天声在 s05a 口播源 `10_danger_voice.m4a` 约 2.10–2.72s（raw 222659 约 4.95–5.52s，约 260–294Hz 高基频声，位于「离开厨房模式」与「灶台还热的话」之间）；v7 在 s05a 把 2.10–2.72s 替换为 `05_danger_ack.mp4` 5.20–5.82s 干净环境底噪（0.62s），保留 0–2.10s 与 2.72–3.10s 用户讲解（匿名化 ~1.21×），s05b 不变。v6 误判的 s03a 环境底保持干净底噪 12.0–14.3s（不回滚），s05c「确认在场」两次用户语音仍全部移除（仅保留 danger 红屏→绿框画面 + 干净环境声 5.2–6.7s + 7.0–11.8s）。v7 终稿 14 拍真实交互人声（s05a 已去家人声）+ 1 拍真板画面/环境声（s05c）+ 17 拍 Edge-TTS，仅用户语音匿名化 ~1.21×、小灵/板端原声 1.0×，最终混音无家人聊天声、无重复确认人声；记录 `data/audio_privacy_fix_v7_20270101.json`。**CTA v5 品牌片尾重设计**：s12a/s12b 改为 `brand_outro` 居中品牌片尾（居中 App 动态图标 960,290 + 唯一 CTA 卡与 URL；s12b 6.0s，口播“开源仓库在 GitHub：JaceHo 斜杠 ZaoLing，搜灶灵也能找到。”，不再说“或看屏幕上的网址”）。终稿 `video/zaoling_showcase_20261230_final.mp4`（178.403s / 32 拍 / 1920×1080 / 24fps / 37,641,666B / SHA-256 `8dc3cd6ffdb4c154d7939e9bd7c7991308675d46a3d93606afa588da93af221c`；-14.6 LUFS / -2.0 dBTP）。14 拍真实交互人声（s03a/s04a/s04b/s05a/s05b/s05d/s06b/s07a/s07b/s07c/s09a/s09b/s09c/s10a）+ 1 拍真板画面/环境声（s05c）+ 17 拍 Edge-TTS `zf_xiaoxiao` 旁白；所有真声拍零 TTS 桥接、无叠音；仅用户语音匿名化 ~1.21×，小灵/板端回答保留原声 1.0×。**0 拍 MOTION MIMIC**：原 s09a–d 4 拍 17.5s 示意已全部替换为真实原始素材——s09a 7.5s 饮食记忆问答（raw d7cb 原声 + 同源 61.0–68.5s 真板屏 B-roll 显示「饭团刚做好…趁热吃」）、s09b 3.65s 巡检模式切换（raw 223344）、s09c 5.7s 连续换菜+开始教学（raw 234535）、s09d 3.8s 真实板端语音界面截图 + 内置麦声学打断未通过边界卡。VXO 对 v7 终稿重测 `L_VXO=0.0862` / `gate=PASS` / `coverage=0.9955`。记录 `data/audio_real_voice_replacement_s09_v4_20270101.json`；旧 v3 174.703s / 16dc9620… 为历史基线。审计包 `final/` 与 `attic/` 仅本地保留、gitignore；W6 v2 24h soak 运行中（非 PASS）。

> **历史正文说明**：以下 §1 逐拍表与正文为 2026-12-28/30 的 175.9s 候选快照（含旧口号与旧 s09 示意），仅作历史留档；当前 v16 176.903s 终稿逐拍表见 `docs/DEMO-SCRIPT.md`，主句为「多功能厨房 Agent，巡检、烹饪、语音助理。安全巡检，烹饪教学，语音问答。灶灵，您的家庭厨房智能助理。」，s09a–c 为真实原声裁切、s09d 为真实板端语音界面截图 + 边界卡，**0 拍 MOTION MIMIC**。

> 产物：`video/zaoling_showcase_hybrid_draft_20261228.mp4`（**175.9s / 32 micro-beats / 1920×1080 / 24fps / H.264 + AAC 48kHz 立体声 / 37,126,975 bytes（35.41 MiB）**；**2026-12-29 重渲：s03a–c 换入真板巡检屏实拍 `video/shots/02.mp4`；s05a–c 换入真板警告/真飞书推送/板端确认实拍 `04a_alert_board.mp4` / `04b_phone_push.mp4` / `05.mp4`；s05d 换入真板语音模式实拍 `03.mp4`（小灵唤醒 + 记忆汇报）；s07b/s07c 换入真板任务挂起/恢复实拍 `07c_suspend_resume.mp4`（16.0s 拆 2×8.0s）**）
> 校验：SHA-256 `07cb3b40f6fa8a979acbbc48b8e0425b969f007e61cc818c385e0da5dc07b910` · 分镜接触表 `video/storyboard_showcase_contact_sheet_20261228.png`（6×6 / 32 拍）· 字幕 `video/zaoling_showcase_20261228.zh.srt`（32 条，外挂不烧录）
> VXO 审计：`docs/VXO-AUDIT-SHOWCASE-2026-12-28.md`（2026-12-30 对 32 拍 / 175.9s 新片复测，`vxo-loss/1.2`：`L_VXO=0.0862`、`L_top=0.0554`、`L_bottom=0.1171`、`gate PASS / healthy`、`coverage 0.9955`、`E1-measured`；旧 30 拍 / 160.5s 读数 `0.0757` 对应旧 hash `e27204ab…` / `vxo-loss/1.1`，仅历史）
> CRO 审计：`docs/CRO-SHOWCASE-VIDEO-2026-12-28.md`（3 技能主线 / 4 个示意拍 / 诚实边界）
> Live 素材溯源：`docs/LIVE-MEDIA-INGEST-2026-12-28.md` · `data/live_media_ingest_20261228.json` · 远程控制证据：`docs/REMOTE-CONTROL-EVIDENCE-2026-12-28.md` · `data/remote_control_evidence_20261228.json`
> 定位：**3 技能厨房 Agent 成片候选**，不是终稿。主线是「一个 Agent，3 个技能，帮你打理厨房」：巡检（自动 / 手动多图）→ 烹饪（食材池 / 教学 / 家庭设置 / 营养 / 提醒 / 记忆）→ 语音（事实与自由问答 / 上下文）；管理台 / 远程控制 / 手机补拍 / 真实食材照片用 2026-12-28 live 页面与冰箱实拍照片穿插。2026-12-29 已补齐并接入真板实拍：`02.mp4` → s03a–c（巡检屏三项 [OK] 全无隐患）；同一段 54s 真板/手机源片拆成 `04a_alert_board.mp4` / `04b_phone_push.mp4` / `05.mp4` → s05a–c（真实「警告（中）· 电源表面有水渍 → 飞书推送 → 设备旁点确认在场 90s 内有效」，**不是 danger 红屏/喊话**）；`03.mp4` → s05d（真板语音模式：小灵唤醒 → 你问「今天厨房怎么样」→ 灶灵回答「今天家里一切正常，不过灶台电线有点乱，记得收拾一下哦」；最近话题 切到烹饪 · 食材 16 样）；`07c_suspend_resume.mp4` → s07b/s07c（真板任务挂起/恢复：真人「先停一下」→ 挂起徽标/原步骤保留 → 真人「回来继续」→ 已恢复挂起任务 · 第 1/5 步 · 计时 10:00 → 9:41；16.0s 裁切/去抖/降噪后拆 2×8.0s）。剩余 **4 拍 MOTION MIMIC / 17.5s / 9.9%** 仅 `s09a/b/c/d`；真 danger 红屏/喊话 `04a_danger_board.mp4` 仍缺，文件名保留 `hybrid_draft`，`scripts/review_packet.py` 的 F5 真板成片项仍 `pending=1`。

## 1. 时间线 / 32 拍微切（175.9s = 原 30 拍 160.5s + s05d 7.4s + s05d→s07 真板任务栈 +8.0s，每拍 ≤8s）

| # | ID | 时间 | 时长 | 场景标题 | 素材 / 画面 | 旁白 | 示意 |
|---|---|---|---:|---|---|---|---|
| 1 | s01a | 0:00.0–0:02.8 | 2.8s | 片头 · 一个 Agent 帮你打理厨房 | real kitchen still + typography | 一个 Agent，帮你打理厨房。 |  |
| 2 | s01b | 0:02.8–0:06.0 | 3.2s | 片头 · 3 个技能各管一件事 | real kitchen still + 3 skill cards | 三个技能，各管一件事。 |  |
| 3 | s02a | 0:06.0–0:10.4 | 4.4s | 总览 · 3 技能共用一块板 | real kitchen still + 3 skill cards | 巡检看安全，烹饪管一餐，语音随时问； |  |
| 4 | s02b | 0:10.4–0:18.0 | 7.6s | 总览 · 管理台 / 补食材 / 远程运维 | 4 live 画面（管理台 / 补食材合成 / 远程控制双端合成 / 真实食材） | 手机拍照补食材；远程运维省电刷新，能随时关闭，五分钟没操作也能自动关闭。 |  |
| 5 | s03a | 0:18.0–0:25.0 | 7.0s | 自动巡检 · 只看当前视野（真板实拍原声） | real board patrol clip with voice interaction (2026-12-29, 0.75–7.75s: user 自动巡检 → ZaoLing 好，马上开始巡检) + all-OK status cards | 用户：自动巡检 → 小灵：好，马上开始巡检。（用户语音已匿名化；小灵回答保留原声） |  |
| 6 | s03b | 0:25.0–0:28.4 | 3.4s | 自动巡检 · 模型判断 → 状态机决策 | real board patrol clip continuation + labeled model/state cards | 模型给判断，状态机做决定； |  |
| 7 | s03c | 0:28.4–0:33.0 | 4.6s | 自动巡检 · unknown 不假报 safe | real board patrol clip continuation + unknown boundary cards | 看不清就报 unknown，不假报 safe。 |  |
| 8 | s04a | 0:33.0–0:37.1 | 4.1s | 手动巡检 · 手机多图补拍 | live phone /capture screenshot | 看不到或想补多个位置，就点手动巡检： |  |
| 9 | s04b | 0:37.1–0:41.9 | 4.8s | 手动巡检 · 多图合并成一份报告 | labeled multi-photo merge flow + live capture list | 手机一次传多张灶台、水槽，合并成一份报告； |  |
| 10 | s04c | 0:41.9–0:46.0 | 4.1s | 手动巡检 · 巡检补拍 / 补充食材隔离 | live capture list + control screenshots + isolation cards | 补图页把巡检补拍和补充食材分开。 |  |
| 11 | s05a | 0:46.0–0:49.1 | 3.1s | 巡检闭环 · 离开厨房 + 真板告警 | real board warning clip (2026-12-29, warn-level water stain) + status cards | 离开厨房且无人，先发警告； |  |
| 12 | s05b | 0:49.1–0:54.7 | 5.6s | 巡检闭环 · 告警同步真飞书推送 | real phone Feishu push clip (2026-12-29, warn-level water stain) | 板端告警同步推到手机：位置、隐患和现场截图； |  |
| 13 | s05c | 0:54.7–1:01.0 | 6.3s | 巡检闭环 · 设备旁确认，手机远程确认未上线 | real board on-device confirm clip (2026-12-29) + boundary cards | 设备旁点「确认在场」，90 秒内降级；手机远程确认未上线。 |  |
| 14 | s05d | 1:01.0–1:08.4 | 7.4s | 语音 · 小灵唤醒 + 记忆汇报（真板实拍） | real board voice mode clip (2026-12-29, 小灵 wake word + question + answer + recent-topic memory) + status cards | 小灵唤醒，问今天厨房怎么样；它答：家里一切正常，灶台电线有点乱。 |  |
| 15 | s06a | 1:08.4–1:15.7 | 7.3s | 烹饪 · 三源汇成食材池 | real admin pantry screenshot + source flow | 烹饪不是甩菜谱：拍台面、手机补图、随口说，三源汇成一个食材池； |  |
| 16 | s06b | 1:15.7–1:23.4 | 7.7s | 烹饪 · 先核对 → 163 道菜谱推荐 | admin recommendation screenshot + real fridge/freezer photos | 先核对家里有什么，再从 163 道本地真实菜谱里推荐，缺什么明说。 |  |
| 17 | s07a | 1:23.4–1:31.4 | 8.0s | 烹饪 · 分步教学 + 提醒 + unknown | real board completion clip + labeled step/reminder cards | 选好菜就开火：每一步有语音、屏幕步骤卡和计时提醒；看不清就报 unknown。 |  |
| 18 | s07b | 1:31.4–1:39.4 | 8.0s | 烹饪 · 先停一下，真板立即挂起原步骤 | real board task-suspend clip (2026-12-29, human voice 先停一下 + suspended badge/step retained) | 做到一半说先停一下，真板立即挂起，保留玉米炒虾仁第 1/5 步。 |  |
| 19 | s07c | 1:39.4–1:47.4 | 8.0s | 烹饪 · 回来继续，原步骤和计时接着走 | real board task-resume clip (2026-12-29, human voice 回来继续 + restored step 1/5 and restarted timer 10:00 → 9:41) | 回来说回来继续，回到玉米炒虾仁第 1/5 步；本步计时按现在重新计十分钟。 |  |
| 20 | s08a | 1:47.4–1:52.6 | 5.2s | 烹饪 · 家庭档案 / 忌口 / 份量 | board nutrition UI (sample data) + family capability cards | 它还会记住你家：家庭档案、忌口和份量； |  |
| 21 | s08b | 1:52.6–1:59.9 | 7.3s | 烹饪 · 只记确认餐次，营养粗估 ±30% | board nutrition UI (sample data) + boundary cards | 确认吃掉哪一顿，才记一顿，粗估营养并推荐下一顿缺什么； |  |
| 22 | s08c | 1:59.9–2:03.4 | 3.5s | 烹饪 · 说错能改、能删，不编造 | board nutrition UI + edit/delete cards | 说错了能改、能删，不编造。 |  |
| 23 | s09a | 2:03.4–2:10.1 | 6.7s | 语音 · 带上下文的自由问答 | real board still + labeled dialogue mimic | 语音不只是问菜谱：鸡蛋煎多久、今天吃了什么、刚才巡检怎么样， | **MOTION MIMIC** |
| 24 | s09b | 2:10.1–2:12.6 | 2.5s | 语音 · 自动带入当前厨房状态 | real board still + labeled context chips | 顺着当前上下文答。 | **MOTION MIMIC** |
| 25 | s09c | 2:12.6–2:17.1 | 4.5s | 语音 · 顺序多轮 + USB 近端打断已验证 | real board still + verification cards | 顺序多轮和 USB 近端随时打断已验证； | **MOTION MIMIC** |
| 26 | s09d | 2:17.1–2:20.9 | 3.8s | 语音 · 内置麦声学打断未通过 | real board still + honest boundary card | 内置麦声学打断还没通过，如实说明。 | **MOTION MIMIC** |
| 27 | s10a | 2:20.9–2:28.4 | 7.5s | 证据链 · 动作 → 验证 → 带图事件 → SHA-256 | real live admin records page + hash-chain flow | 每个动作都有验证和带图事件，写进 SHA-256 哈希链，能回看、复核、导出。 |  |
| 28 | s10b | 2:28.4–2:32.9 | 4.5s | 证据链 · 低光 unknown + 自动休眠省电 | real live admin records page + lowlight/sleep cards | 低光看不清就报 unknown，夜间自动休眠省电。 |  |
| 29 | s11a | 2:32.9–2:39.8 | 6.9s | 架构 · 不是 API 套壳 | docs-derived architecture one-pager | 不是 API 套壳：板端听和看，MiniCPM 做判定和问答； |  |
| 30 | s11b | 2:39.8–2:46.9 | 7.1s | 架构 · 确定性工程闭环 | docs-derived architecture one-pager | 菜谱、计时、任务栈和失败兜底交给确定性工程，3 技能才稳定闭环。 |  |
| 31 | s12a | 2:49.0–2:52.6 | 3.6s | 片尾 · 一个 Agent，3 个技能，帮你打理厨房 | brand_outro · 居中品牌片尾（深青黑 + halo + 动态 App 图标） | 灶灵，三技能厨房 Agent。 |  |
| 32 | s12b | 2:52.6–2:58.0 | 6.0s | 片尾 · 唯一 CTA：开源仓库 | brand_outro · 居中 CTA 卡 + 唯一 URL + 动态 App 图标 | 开源仓库在 GitHub：JaceHo 斜杠 ZaoLing，搜灶灵也能找到。 |  |

> 32 拍 = 原 12 场 30 拍 + s05d 真板语音/记忆汇报（7.4s）+ s07b/s07c 真板任务挂起/恢复扩展（8.0s 净增）；其中 6 句旁白（s01a/s01b/s04c/s09b/s10a/s12a）为适配神经 TTS 改成更口语的短句，不新造 UI/食材/证据；`data/showcase_film_20261228.json` 记录逐拍字段、TTS 实测时长、takeaway、mimic_segments 与 limitations。

### 1.1 3 技能主线与 CRO 要点

| 段落 | 时间 | 观众带走 | 下一段钩子 |
|---|---|---|---|
| 01 片头（s01a–b） | 0–6s | 一个 Agent、3 个技能（巡检/烹饪/语音），不是三个 App；2.8s 内出现身份句 | 3 个技能怎么协作？→ 总览 |
| 02 总览（s02a–b） | 6–18s | 一块板/同一相机/同一状态机；管理台、远程控制、手机补拍、真实食材照片同链路 | 先摊开巡检 → |
| 03–05 巡检 + 小灵语音（s03a–s05d） | 18–68.4s | 自动只看当前视野；手机多图补拍合并一份报告且场景隔离；离开厨房+画面无人→真板警告（中）水渍→真飞书推送；设备旁点「确认在场」90s 内有效；小灵唤醒 → 问今天厨房怎么样 → 灶灵回答家里一切正常、灶台电线有点乱（最近话题 食材 16 样）；手机远程确认未上线（非 danger 红屏，danger 仍缺） | 巡检闭环讲完，摊开烹饪 → |
| 06–08 烹饪（s06a–s08c） | 68.4–123.4s | 真实冰箱照片+三源食材池 → 先核对 → 163 道本地菜谱推荐；分步/计时/unknown；真板任务挂起/恢复（真人口令+挂起徽标+第 1/5 步+计时 10:00→9:41）；家庭档案/营养粗估 ±30%/只记确认餐次/可改可删 | 除了做菜，它还怎么懂你家/随口问事实？→ 语音 |
| 09 语音（s09a–d） | 123.4–140.9s | 事实/自由问答，自动带入当前菜/步骤/食材/计时/巡检/饮食记忆；顺序多轮+USB 近端已验证；内置麦未通过如实标注 | 三技能都会动作，怎么证明不是黑箱？→ 证据链 |
| 10 证据链（s10a–b） | 140.9–152.9s | 动作→验证→带图事件→SHA-256 链可回看/复核/导出；live 管理台不藏 5 条照片不一致；低光 unknown + 省电 | 靠什么跑起来？→ 架构 |
| 11 架构（s11a–b） | 152.9–166.9s | 板端听看 + MiniCPM 判定问答 + 确定性工程闭环，3 技能共用一个 Agent | 最后记住灶灵是什么 → |
| 12 片尾（s12a–b） | 169.0–178.6s | 居中品牌片尾：动态 App 图标 + 「一个 Agent，3 个技能，帮你打理厨房」；唯一 CTA GitHub `JaceHo/ZaoLing`，口播 JaceHo 斜杠 ZaoLing / 搜灶灵也能找到 | END |

## 2. 从 raw 到成片的链路

> 架构一页图于 2026-12-28 升级为**分层流程图**：`板端边缘层（相机/麦克风/预筛/NPU 小模型）→ 模型路由（可选 LAN 本地 / qa 默认云端 MAP）→ 两层 MiniCPM 能力节点 → 板端确定性闭环（结构化判定 → 状态机 → 风险分级 → 动作 → SHA-256 事件链 → 管理台/手机）`，由 `scripts/make_architecture_onepager.py` 自动生成（s11a/b 整幅使用）。

```
~/Desktop 原始素材（仅本机，不入库）
  ├─ d7cb75f7…mp4（真板实拍：厨房 / 真板 / 完成态）
  ├─ Weixin Videos2026-12-27_221944_558.mp4（手机 /control 录屏 + 灶台 B-roll）
  ├─ Screenshot 2026-12-27 at 22.53.42.png（管理台远程控制实时画面）
  └─ 已有的手机补拍/收件箱截图 + 21:44/21:59 管理台食材池/推荐截图（派生入库）
        │
        ▼  scripts/prepare_showcase_20261228.py（历史派生）+ 已入库派生素材
assets/demo/kitchen_hero_20261227.png            真厨房帧（d7 15.5s）
assets/demo/board_hardware_hero_20261227.png     真板屏幕帧（d7 56.8s）
assets/demo/board_done_hero_20261227.png         真板完成态帧（d7 65.0s）
assets/demo/cook_broll_hero_20261227.png         灶台 B-roll 帧（Weixin 246.0s）
assets/demo/console_remote_board_20261227.png    真实管理台镜像 685×695（22:53，danger 红条）
assets/demo/console_pool_20261227.png            真实管理台食材池/推荐镜像（21:44 / 21:59）
assets/demo/console_step_unknown_20261227.png    真实管理台第 7/8 步 unknown 镜像
assets/demo/phone_capture_20261227.png           真实手机补拍页截图
assets/demo/phone_capture_inbox_20261227.png     真实手机补拍收件箱截图
assets/demo/phone_remote_ready_20261227.png      真实手机 /control 截图
data/board_nutrition_ui.png                      旧板端营养条渲染（2026-12-22，无实时帧占位，仅历史证据）
data/board_nutrition_ui_live_20270101.png        当前 KitchenUI 离屏渲染营养页（实时台面格为 W2 真板相机帧；营养为示例数据）
video/clips/d7_kitchen_20261227.mp4              真厨房竖屏片段 5.5s（14.0–19.5s）
video/clips/d7_board_20261227.mp4                真板屏幕片段 6.5s（56.6–63.1s）
video/clips/d7_board_done_20261227.mp4           真板完成态片段 6.0s（62.4–68.4s）
video/clips/weixin_phone_remote_20261227.mp4     手机 /control 真实录屏 14.0s（178.0–192.0s）
video/clips/weixin_cook_broll_20261227.mp4       灶台 B-roll 8.0s（244.0–252.0s，备用）

板端 live（2026-12-28 10:31–10:37 CST，ego-browser + SSH；原始 capture 仅本机）
  ├─ 管理台 `/` 今日看板 / 远程控制 Tab / 记录与报告 / 菜谱与食材
  ├─ 手机 `/capture` 上传页 + 已收记录；手机 `/control` 开启态
  ├─ 板端 `/api/hw-test/screen.jpg` 640×480 当前巡检屏幕
  └─ 板端 `photo_inbox/inbox` 5 张真实冰箱/冻柜照片
        │
        ▼ 派生入库（明细见 docs/LIVE-MEDIA-INGEST-2026-12-28.md / data/live_media_ingest_20261228.json）
assets/demo/live_admin_home_20261228.png / live_admin_home_wide_20261228.png
assets/demo/live_admin_remote_20261228.png        管理台远程控制 Tab（板端预览 + 告警 + 自动/手动入口）
assets/demo/live_admin_records_20261228.png       管理台记录与报告（采集时 1558 条审计 / 哈希链 OK / 5 条不一致标红）
assets/demo/live_admin_pantry_20261228.png        管理台菜谱与食材
assets/demo/live_board_screen_20261228.jpg        板端当前 640×480 巡检屏幕
assets/demo/live_capture_mobile_20261228.png / live_capture_wide_20261228.png
assets/demo/live_capture_list_wide_20261228.png   已收记录（场景标签 + 真实食材缩略图）
assets/demo/live_control_wide_20261228.png / live_control_mobile_on_20261228.png
assets/demo/live_ingredient_cabbage_20261228.png / eggs / meat / freezer
assets/demo/live_ingredients_mosaic_20261228.png  4 张真实冰箱/冻柜照片 2×2

2026-12-28 12:22 远程控制单次证据（新增，不替换视频中的 live 页面）
  scripts/collect_remote_control_evidence.py --apply
  → data/remote_control_evidence_20261228.json
  → assets/demo/remote_control_board_20261228.jpg（640×480，59,370B）
  → docs/REMOTE-CONTROL-EVIDENCE-2026-12-28.md
        │
        ▼  scripts/build_showcase_film_microbeats.py（在 build_showcase_film.py 基础上按 32 拍微切重渲）
video/zaoling_showcase_hybrid_draft_20261228.mp4
video/storyboard_showcase_contact_sheet_20261228.png
data/showcase_film_20261228.json   ← 32 拍时间线、逐拍旁白、TTS 实测时长、mimic_segments、limitations
video/zaoling_showcase_20261228.zh.srt
```

所有 raw Desktop 原片/原图与 live 原始截图仍只留本机；仓库只提交裁剪后的派生图与派生片段。22:53 截图裁剪排除了浏览器 chrome、地址栏、Dock 与通知；22:26/22:27 个人聊天截图继续排除；`up_stove.jpg` / `up_sink.jpg` 测试上传不当作食材照片展示。

## 3. 明确标注的补位与示意（不冒充真拍）

| 段落 | 时间 | 拍 | 性质 | 画面内标注 / 口径 |
|---|---|---|---|---|
| s05a/b/c 巡检告警→推送→确认（`patrol_loop`） | 46.0–61.0s（3.1+5.6+6.3s） | 3 拍 | **真板/真机实拍（2026-12-30 danger 链）**：`04a_danger_board.mp4` 红屏 + `04b_danger_push.mp4` 真飞书推送 + `05_danger_ack.mp4` 语音确认→绿框「已确认在场（90s 内有效）」；**2027-01-01 audio v2.1**：s05c 取 05_danger_ack 3.7–5.2s 用户语音确认（已匿名化 ~1.21×）+ 7.0–11.8s 绿框环境声，剪去 1.8s 无声等待（画面内披露）；本拍无小灵语音回答 | 安全边界：确认必须在设备旁；手机远程确认仍是规划中；`/control` 只做远程查看与控制；s05a 手机录像未拾取板端喊话 |
| s05d 小灵唤醒→语音汇报（`s05_voice_report`） | 61.0–68.4s（7.4s） | 1 拍 | **真板实拍（2026-12-29）**：`03.mp4` 语音模式，画面/状态卡呈现小灵唤醒 → 你问「今天厨房怎么样」→ 灶灵回答「今天家里一切正常，不过灶台电线有点乱，记得收拾一下哦」；**2027-01-01 audio v2.1**：只取 03.mp4 16.5–23.9s 的小灵回答（保留原声 1.0×）+ 用户「好的，谢谢你」（已匿名化 ~1.21×），不叠 TTS | 口径：是用户先问再回答，不写成无条件主动播报；不证明内置麦声学打断；**该 7.4s 窗口不含更早的唤醒/提问原声**（由画面与状态卡表达） |
| s07b/s07c 烹饪任务栈（`cook_teach`） | 91.4–107.4s（8.0+8.0s） | 2 拍 | **真板实拍（2026-12-29）**：`07c_suspend_resume.mp4`（16.0s 拆 2×8.0s），真人口令「先停一下 / 回来继续」+ 顶部 `⏸ 挂起 1 项 · 回来继续` + `已挂起/已恢复挂起任务 · 玉米炒虾仁 第 1/5 步` + 计时 `10:00 → 9:41`；**2027-01-01 audio v2.1**：真人口令匿名化 ~1.21×、小灵应答保留原声 1.0×，1.15s 起叠短 TTS 桥接「真板立即挂起原步骤。」(2.23s) / 「原步骤和计时接着走。」(2.38s)，不压 4s 后板端应答 | 口径：jump-cut 句间拼接；不证明内置麦声学打断；不把 07c 当单次连续无剪辑录像；旁白与真实对话分轨混音、不重叠 |
| s09a–d 语音上下文问答（`voice`） | 123.4–140.9s（6.7+2.5+4.5+3.8s） | 4 拍 | MOTION MIMIC：真实板端硬件静帧 + 对话气泡/上下文/验证/红色未通过卡 | 画面内 `示意补位`；「语音交互为标注示意；真板动态片段待补拍」；边界说明「已验证：顺序多轮 + QA USB 近端随时打断；未通过：内置麦声学打断（2026-12-27 复测）」 |
| s10a 哈希链 | 140.9–148.4s | 1 拍 | 哈希链结构示意 | 「哈希链示意（SHA-256 · prev → next）」；左侧 live 管理台记录与报告（采集时 1558 条 / 5 条不一致标红） |

合计明确标注的 `MOTION MIMIC` 为 **4 拍 / 17.5s（9.9%）**；其余 28 拍使用真实素材、真实 live 页面或自动生成架构图。**s07b/s07c（91.4–107.4s）已于 2026-12-29 换入真板任务挂起/恢复实拍 `video/shots/07c_suspend_resume.mp4`**：16.0s / 1920×1080 / 30fps / 480 帧，整帧 deshake + 裁切 512×288 + hqdn3d + unsharp + 音频 highpass/afftdn/loudnorm；4 段源片（68.0–71.8 / 80.0–84.2 / 98.0–102.7 / 117.9–121.2s）句间拼接；处理证据 `data/shot_07c_processing_20261229.json`，静帧 `assets/demo/board_suspend_20261229.jpg` / `board_resumed_20261229.jpg`。**s03a–c（18.0–33.0s）已于 2026-12-29 换入真板巡检屏实拍 `video/shots/02.mp4`**：16:9 裁切放大、去抖、视频/音频降噪，20:46:18 → 20:47:10/20:47:33 自动巡检刷新；灶台 / 水槽 / 人在场逐条 `[OK] 未见厨房安全隐患`，`本轮无新事件`；处理证据 `data/shot_02_processing_20261229.json`。**s05a–c（46.0–61.0s）同日换入同一段真板/手机源片拆出的 `04a_alert_board.mp4` / `04b_phone_push.mp4` / `05.mp4`**：离开厨房 + 画面无人 → 警告（中）水渍屏 → 真飞书告警消息（单向）→ 设备旁点「确认在场」后显示「已确认在场（90s 内有效）」；**不是 danger 红屏/喊话，也不是语音「我在这里」**；处理证据 `data/shot_04_05_processing_20261229.json`。**s05d（61.0–68.4s）同日接入真板语音模式实拍 `03.mp4`**：小灵唤醒 → 今天厨房怎么样 → 今天家里一切正常，不过灶台电线有点乱，记得收拾一下哦；最近话题 切到烹饪 · 食材 16 样；处理证据 `data/shot_03_processing_20261229.json`。营养条画面为示例数据（369 千卡等），标注 `示例数据 / ±30% 非医疗 / 只记确认餐次 / 可改可删`。

## 4. 仍缺的真板动态镜头（保持诚实边界）

- **F5 P0**：`02.mp4` 已接入 s03a–c（真板巡检屏，三项全 [OK]）；`04a_alert_board.mp4`、`04b_phone_push.mp4`、`05.mp4` 已接入 s05a–c（2026-12-29 真拍，warn 级水渍 → 真飞书推送 → 设备旁确认在场 90s 内有效）。**仍缺** true danger 红屏/喊话 `04a_danger_board.mp4`（若 F5 按原 danger 口径）；不把现有 warn 级素材标成 danger。
- **P1**：`03.mp4` 已接入 s05d（真板语音模式：小灵唤醒 + 回答 + 最近话题）；`07c_suspend_resume.mp4` 已接入 s07b/s07c（真板任务挂起/恢复）；`08_a.mp4`（9.93s / 1080p，管理台清理后概览 + `task_resume` #1229 `state_ok` JSON）已供并处理，待重渲接入 s10a，证据 `data/shot_08a_processing_20261230.json`；仍缺 `06_usb_barge.mp4`（QA USB 近端打断）、手动巡检真板多图合并。
- 口径不变：内置麦声学打断 2026-12-27 复测未通过；**近端输入路径支持随时打断**；手机远程确认仍是规划中，`/control` 只能讲远程查看/控制。
- 05 已用 2026-12-28 live 管理台远程控制 Tab / 板端 640×480 当前屏幕；03 已换 2026-12-29 真板语音模式实拍 `03.mp4`；10 用 live 管理台记录与报告（哈希链 OK；5 条照片不一致主动标红复核，不藏未通过项）。
- 烹饪子幕来自不同真实餐次：06 左侧为 21:44/21:59 管理台食材池/推荐、下方为 live photo inbox 的 4 张真实冰箱/冻柜照片；07a 为真板完成态实拍；08 为示例营养条（当前 KitchenUI 离屏渲染，实时台面格为 W2 真板相机帧 `w2_feiteng_zhengqi_06.jpg`）；不伪造成同一次做菜。
- 04 截图中手机 `/capture` 的列表是「补充食材 · 已并入」场景；巡检补拍仅以同一页的场景隔离说明表达，不拿补充食材记录冒充巡检记录。

## 5. 复现与验收

```bash
# 1) 从本机 ~/Desktop 原始素材重建派生图/派生片段（可选；仓库已含派生文件）
/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/prepare_showcase_20261228.py

# 2) 重渲 32 拍成片（Pillow + ffmpeg + edge-tts-local zf_xiaoxiao + 原创 BGM；需先确认 TTS 服务：~/code/ttsserv/ttsserv.sh status）
/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/build_showcase_film_microbeats.py
# 首次合成 32 句约 3 分钟；之后命中 .vxo/tools/tts/zaoling-microbeats-edge-zf-xiaoxiao 缓存

# 3) 只预览 32 张拍版式（不编码、不配音）
/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/build_showcase_film.py --plates-only

# 4) 远程控制证据（默认干跑；--apply 才开关真板远程）
/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/collect_remote_control_evidence.py
/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/collect_remote_control_evidence.py --apply
```

实测验收（2026-12-29 32 拍版，s03 + s05 + s05d + s07b/c 真拍接入后）：
- 成片 `duration=175.875s`（≤180s），4221 帧，1920×1080，24fps，H.264 + AAC 48kHz 立体声；`size=37,126,975 bytes`（35.41 MiB）；`SHA-256=07cb3b40…`；混音日志 **-14.1 LUFS / -1.3 dBTP**。
- 32 拍全部按时间线落盘，旁白为 edge-tts-local `zf_xiaoxiao`（zh-CN-XiaoxiaoNeural, speed 1.10）32/32 句、`overflow_count=0`、VO 起始 +0.06s；BGM 为 `scripts/showcase_music.py` 原创分层配乐，预混 -20.5 LUFS + sidechain ducking + 最终 -14.1 LUFS / -1.3 dBTP；单拍最长 8.0s；外挂字幕 32 条，`captions_burned=false`，`caption_safe_zone=true`。
- 接触表 `video/storyboard_showcase_contact_sheet_20261228.png` 为 6×6 / 32 拍中点抽帧。
- VXO 新片实测（2026-12-30，32 拍 / 175.9s，SHA `07cb3b40…`，`vxo-loss/1.2`）：`L_VXO=0.0862`（`L_top=0.0554`，`L_bottom=0.1171`），`gate PASS / healthy`，`coverage 0.9955`，`E1-measured`；`audio_design` 无 `robotic_tts_provider` 告警。旧 30 拍 `vxo-loss/1.1` 读数 0.0757 对应旧 hash `e27204ab…`，与旧 v1.0 的 0.0586 口径不同，仅历史，不直接相减；自动 optimizer 67s 方案已拒绝。
- 评审包 `final/zaoling-showcase-vxo-audit-20261228/final.mp4` 已同步为 2026-12-29 重渲的 32 拍主成片（SHA `07cb3b40…`，175.875s / 37,126,975B），与主成片一致；该目录内 `after_loss.json` / `after_report.md` / `storyboard.md` / `blueprint.md` / `changes.json` / `README.md` / `VXO-AUDIT.md` 已同步为 `vxo-loss/1.2` / `L_VXO=0.0862` 新读数；web 预览（960×540 / 6.75MB 与 640×360 / 3.19MB）已从新主成片重生成。旧 30 拍包备份在 `.vxo/final_backup_30beats_20261228/`（gitignored）。
- 以上 2026-12-29 验收为历史候选口径（`hybrid_draft` / F5 pending=1）；2027-01-01 当前终稿已去除 `hybrid_draft`，`scripts/review_packet.py --strict` PASS（tests=2312 / pending=0 / fail=0）。

实测验收（2027-01-01 v21 当前终稿，优先）：
- 成片（v21）`duration=179.163s` / 31 拍 / 4299 帧 / 1920×1080 / 24fps / H.264 + AAC 48k stereo；`39,730,918B`；SHA-256 `6b19d17424684009b3b47ae7e99bbdd4c91e548d4370f5ec34117c38c41f98e0`；VXO ingest 实测 `-14.7 LUFS / -1.9 dBTP`；VXO `L_VXO=0.0895 / L_top=0.0653 / L_bottom=0.1138 / gate=PASS / healthy / coverage=0.9955`（显式主蓝图；v20=0.1006）；s01a loss 0.054、s01b loss 0.096，首拍 5.76s 全幅钩子 + 第二拍 5.9s 真板三卡；其余 29 拍时间相对 v21c 后移 1.18s（相对 v21d 后移 0.78s）。
- 音频（audio v7 真实原声 + 隐私口径沿用至 v17）：14 拍真实交互人声（s03a/s04a/s04b/s05a/s05b/s05d/s06b/s07a/s07b/s07c/s09a/s09b/s09c/s10a）+ 1 拍真板画面/环境声（s05c）+ 16 拍 Edge-TTS `zf_xiaoxiao` 旁白；所有真声拍零 TTS 桥接、无叠音；**仅用户语音匿名化**（累计 ~1.21×），**小灵/板端回答保留原声（1.0×，不变调）**。新增场景与素材：`10_manual_patrol_voice.mp4`（s04a）、`09_manual_patrol_merge.mp4`（s04b）、`10_danger_voice.m4a`（s05a/b）、`10_cook_recommend.mp4`（s06b）、`10_cook_timer_voice.mp4`（s07a）、`10_admin_voice.m4a` + `08_a.mp4`（s10a，同源手机录像≠同帧同步）。记录：`data/audio_real_voice_expansion_v3_20270101.json`、`data/privacy_anonymization_20261230.json`。
- VXO 对当前终稿（v13）重跑 ingest+loss：`L_VXO=0.0863`、`L_top=0.0555`、`L_bottom=0.1171`、`grade=healthy`、`gate=PASS`、`coverage=0.9955`、`E1-measured`（场景文本沿用 base manifest + v11–v13 s01b/s02b 文案，仅作技术/结构留档）；评审包与 `final/`、`attic/` 审计包仅本地保留（已从 GitHub 移除并 gitignore）。
- `scripts/claims_lint.py` PASS；`review_packet.py --strict` PASS；`submission_link_check.py --online` PASS（本轮重跑结果见 READINESS 总表）；`pytest tests -q` 见总表。
- `scripts/claims_lint.py` 复核口径见 `docs/SUBMISSION-READINESS-2027-01-01.md`。

实测验收（历史：2027-01-01 audio v2.1 终稿）：
- 成片 `duration=175.875s`、35,375,007B、1920×1080 / 24fps / H.264 + AAC 48k stereo；SHA-256 `419dd2710d8a6781825b5df4ee5947abde4e52c037a45a9fd6cfdefc7b2325b1`；`-14.4 LUFS / -1.3 dBTP`（VXO ingest 报 -14.4 LUFS / -1.17 dBTP）。
- 真实原声与匿名化（audio v2.1 speaker-aware）：s03a/s05c/s05d/s07b/s07c 接入 05_danger_ack/03/07c_suspend_resume 的真实原声；**仅用户语音匿名化**（源 1.12× + 追加 1.08× = 累计 ~1.21× 音高/共振峰偏移、时长不变），**小灵/板端回答保留原声（1.0×，不变调）**；ASR 复核确认 s05c 用户确认在场、s05d 小灵回答+致谢、s07b/s07c 真人口令/板端应答均清晰可辨（s07b/s07c 隔离板端段 +12dB 可转出板端应答，机器转写有同音误识）；TTS 30 条（跳过 s03a/s05c/s05d，s07b/s07c 用短桥接）；BGM/ducking 保留。记录：`data/audio_anonymization_audiov2_20270101.json`、`data/audio_speaker_split_revision_20270101.json`。
- VXO 对终稿重跑 ingest/loss/export：`L_VXO=0.0862`（`L_top=0.0554` / `L_bottom=0.1171`）、`grade=healthy`、`gate=PASS`、`coverage=0.9955`、`E1-measured`；`final/zaoling-showcase-vxo-audit-20261228/final.mp4` 与主成片同 SHA；其 `storyboard.md`/`blueprint.md` 仍为 12-30 旧 manifest 文本，仅作技术/结构留档，不作为投稿主材料。
- `scripts/claims_lint.py` PASS（19 files / 0 violations）；`review_packet.py --strict` PASS（tests=2312 / pending=0 / fail=0）；`pytest tests -q` **2241 passed / 71 skipped / 0 failed**（2027-01-01 audio v2.1 重跑，200.75s）；`submission_link_check.py --online` PASS（19 docs / 38 local links / 8 external URLs / 0 broken）。
- `scripts/claims_lint.py` 通过（19 files，0 violations）；新增远程证据清单见 `docs/REMOTE-CONTROL-EVIDENCE-2026-12-28.md`。
