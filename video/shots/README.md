# 真拍镜头替换目录

按分镜编号放入 `01.mp4` … `09.mp4`（或同编号图片）后，运行：

```bash
/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/make_demo_animatic.py
```

当前已自动检测到的整段替换：`01.mp4`、`07.mp4`、`09.mp4`。

2027-01-01 audio v4 s09 真实原声替换新增派生镜头（均已接入 178.403s 终稿；仅用户语音匿名化 ~1.21×，小灵/板端回答保留原声 1.0×；**0 拍 MOTION MIMIC**）：
- `10_voice_meal_memory.mp4`（7.500s / 1920×1080，raw d7cb 原声：用户 29.0–31.9s「小灵你好，今天该吃什么了」+ 小灵 43.3–46.6s 饮食记忆回答；2027-01-01 去掉回答开头多余的「小灵」唤醒词，回答前移到 2.92s、尾部留静音保持 7.5s；视频 B-roll 取同源 61.0–68.5s 真板屏显示「饭团刚做好…趁热吃」）→ s09a；
- `10_voice_patrol_mode.mp4`（3.684s / 1920×1080，raw 223344 22.30–23.45s「巡检模式」+ 27.70–30.20s 小灵「好嘞，回到巡检模式」；真板巡检屏）→ s09b；
- `10_voice_recipe_switch.mp4`（5.708s / 1920×1080，raw 234535 24.45–30.15s「换到醋溜白菜 → 换到玉米炒虾仁 → 开始教学」；真板菜谱切换屏）→ s09c；
- s09d 用真实板端语音界面截图 `assets/demo/board_voice_memory_20261229.jpg` + 边界卡（无衍生视频）；

2027-01-01 audio v3 真实原声扩展派生镜头（同样保留在 v4 终稿；仅用户语音匿名化 ~1.21×，小灵/板端回答保留原声 1.0×）：
- `10_manual_patrol_voice.mp4`（6.5s / 1920×1080，源 `223344_636` 36.2–37.5s「手动巡检」+ 41.65–46.85s 板端「请用手机拍灶台和水槽，拍完点完成巡检」）→ s04a；
- `10_cook_recommend.mp4`（6.2s / 1920×1080，源 `234535_195` 3.0–4.4s「先看推荐」+ 9.4–14.2s 板端推荐 3 道菜）→ s06b；
- `10_cook_timer_voice.mp4`（7.5s / 1920×1080，源 `234535_195` 67.4–74.9s「暂停一下」+ 板端「本步计时先暂停，还剩约 9 分 33 秒…」）→ s07a；
- `audio/10_danger_voice.m4a`（6.9s，源 `222659_518` 2.85–9.75s 用户真实讲解：离开厨房/灶台还热/15 秒内没人回/升级告警）→ s05a 0–3.1s + s05b 3.1–6.9s；
- `audio/10_admin_voice.m4a`（7.5s，源 `213048_062` 66.2–73.0s + 75.2–75.9s 管理台恢复挂起任务/校验通过讲解）→ s10a（同源手机录像，音画非同帧同步）；
- `09_manual_patrol_merge.mp4`（5.15s 窗口接入 s04b：真手机飞书手动巡检告警消息）；
- `08_a.mp4`（7.5s 窗口接入 s10a：管理台恢复挂起任务 → 校验通过）；

2026-12-29 新增 `02.mp4`：真板巡检屏实拍（15.5s / 1920×1080，裁切放大+去抖+视频/音频降噪，20:46→20:47 刷新三项全 [OK]），已接入 32 拍成片 s03a–c；2027-01-01 音轨重建为 speaker-aware（用户「自动巡检」与笑声 1.12×；小灵「好，马上开始巡检」保留原声；视频流未动；SHA `dc5b62e0…`），成片 s03a 接入真实语音交互（用户声累计 ~1.21×、小灵原声 1.0×、用户笑声省略）；处理记录 `data/shot_02_processing_20261229.json`、`data/audio_s03a_voice_revision_20270101.json`。
2026-12-29 再新增同一源片拆出的三段真拍，已接入 s05a–c（处理记录 `data/shot_04_05_processing_20261229.json`）：
- `04a_alert_board.mp4`：真板「警告（中）· 灶台电源表面有水渍」，15.3s / 1920×1080（**warn 级，不是 danger 红屏**）；
- `04b_phone_push.mp4`：真机飞书「灶灵·巡检告警」单向推送，8.6s / 1080×1512（无手机号/头像/token；不出现手机确认）；
- `05.mp4`：真板设备旁点「确认在场」→「已确认在场（90s 内有效）」，16.3s / 1920×1080（不是语音「我在这里」）。
2026-12-29 又新增 `03.mp4`：真板语音模式实拍（24.0s / 1920×1080，裁切 720×440 + 去抖 + 视频/音频降噪；小灵唤醒 → 你问「今天厨房怎么样」→ 灶灵回答「今天家里一切正常，不过灶台电线有点乱，记得收拾一下哦」；最近话题 食材 16 样），已接入 s05d；处理记录 `data/shot_03_processing_20261229.json`，静帧 `assets/demo/board_voice_memory_20261229.jpg`。
2026-12-29 再新增 `07c_suspend_resume.mp4`：真板任务挂起/恢复实拍（16.0s / 1920×1080，整帧去抖 + 裁切 512×288 + 视频/音频降噪；真人「先停一下」→ 顶部「⏸ 挂起 1 项 · 回来继续」/「已挂起 · 玉米炒虾仁 第 1/5 步」→ 真人「回来继续」→「已恢复挂起任务 · 玉米炒虾仁 第 1/5 步 · 计时 10:00 → 9:41」），已拆成 2×8.0s 接入 s07b / s07c；处理记录 `data/shot_07c_processing_20261229.json`，静帧 `assets/demo/board_suspend_20261229.jpg`、`assets/demo/board_resumed_20261229.jpg`。
2026-12-30 新增 `08_a.mp4`：管理台「记录与报告」证据链动态（9.93s / 1920×1080 / 30fps），裁切、SIFT 稳像、校平、轻度降噪/锐化；画面依次展示清理后概览（带图证据 911/1312、照片 911/911、哈希链 OK·1312 条、复核时间 21:27:30）、「恢复挂起任务 · 玉米炒虾仁 #1229」详情，以及原始元数据 JSON 的 `meta.verify` `state_ok`（`before/after`、`task_resume`、`task_id d3816fe7`、`expected_idx 2`）。处理记录 `data/shot_08a_processing_20261230.json`，静帧 `assets/demo/admin_evidence_{overview,verify,after}_20261230.jpg`。当前 32 拍主成片尚未重渲接入，放在 s10a 接入队列。
2026-12-30 22:05 隐私匿名化与 danger 候选（2027-01-01 更新：`03` / `07c_suspend_resume` / `05_danger_ack` 已做 speaker-aware 重建——仅用户语音 1.12×，小灵/板端回答保留原声 1.0×，新 SHA 见 `data/audio_speaker_split_revision_20270101.json`）：
- 新候选 `04a_danger_board.mp4`（16.0s / 1920×1080，源自 `Weixin Videos2026-12-30_214730_293.mp4` 67–83s）：真板 **danger 红屏**（灶台锅具干烧风险）已裁切/去抖/降噪，真人旁白已变调；但源音轨 70–76s 未拾到可听 danger 喊话（`danger_voice_audible=false`），因此仍不接 s05b，避免和现有 warn 推送口径冲突。
- 新候选 `05_danger_ack.mp4`（22.0s / 1920×1080，源自同片 88–110s）：danger 红屏 → 板端 `source=voice` 确认在场 → 绿框「已确认在场（90s 内有效）」；真人确认声已变调。
- 现有 `04a_alert_board.mp4`、`04b_phone_push.mp4`、`05.mp4` 已统一变调匿名化（05 底部手部已模糊）；`03.mp4`、`07c_suspend_resume.mp4`、`05_danger_ack.mp4` 按说话人分段：仅用户语音变调 1.12×，小灵/板端回答保留原声（1.0×）；旧草稿 `zaoling_real_footage_preview_draft_20261227.mp4` 与 `final/zaoling-showcase-vxo-audit-20261228/*.mp4` 也已对音轨做变调匿名化（画面流不变，历史报告 SHA 指 anonymize 前版本）。记录：`data/privacy_anonymization_20261230.json`。
- 主成片已用匿名化镜头重渲为 175.875s（`video/zaoling_showcase_hybrid_draft_20261228.mp4`，新 SHA `8b49e644…`）；因缺 danger 喊话 + danger 推送，仍保留 `hybrid_draft`，strict 仍 FAIL（仅 F5）。
- 当前仍缺：true danger 可听喊话版 `04a`、danger 推送 `04b`（P0）；`06_usb_barge`、手动多图合并（P1）。
2026-12-30 22:50 leftover 接入与终稿（P0 F5 闭环）：
- 新 `04b_danger_push.mp4`（8.0s / 1080×1544 / 30fps，源自 `Weixin Videos2026-12-30_222659_518.mp4` 40.0–43.85s）：近景手机飞书 **danger** 消息（灶灵·巡检告警 / 位置：厨房 / 隐患：风险danger：离开厨房期间无人看管，灶台仍热（视觉判断，非实测温度）/ 置信度：高 / 请及时查看 + 现场图 / 10:19 PM）；crop=720:1030:0:200 + 去抖/降噪/锐化 + 慢放 2.078×；无声静音轨，无手、无个人头像、无手机号/token；已接 s05b。
- `04a_danger_board.mp4` / `05_danger_ack.mp4` 已分别接 s05a / s05c（板端日志有 `voice_callout` 与 `source=voice` 确认；手机录像音轨未拾取喊话）。
- 新 P1 候选 `09_manual_patrol_merge.mp4`（8.7s / 1080×1920，源自 `Weixin Videos2026-12-30_223344_636.mp4` 220.0–228.7s）：手机飞书「手动巡检补拍 + 巡检告警全文 + 水槽现场图」全屏消息近景；crop=350:640:25:170 避开顶部头像与右侧手，去抖/降噪/锐化，真人解说变调 1.12×；无手/无头像/无手机号/token；未接入主成片（可选加分，单独材料可直接用）。
- 终稿 `video/zaoling_showcase_20261230_final.mp4`（32 拍 / 178.403s / 1920×1080 / 37,639,782B / SHA `e1f536b8…`；audio v4：15 拍真实交互原声 + 17 拍 Edge-TTS 旁白、零 TTS 桥接、0 拍 MOTION MIMIC；仅用户语音匿名化 ~1.21×，小灵/板端回答保留原声 1.0×）；`review_packet.py --strict` PASS（pending=0）；审计包 `final/`、`attic/` 已从 GitHub 取消跟踪并 gitignore，仅本地保留。
- 未用：`316a90cb…`（warn 水渍推送）、`222647_692`（手机 danger 仅 0–2s 可读后入镜手）。仍缺：`06_usb_barge`；W2 严格 6 场景原图、W6 24h soak、长时省电见 `docs/SUBMISSION-GAPS-AUDIT-2026-12-30.md`。
未放入的段继续使用 `video/slides/` 的自动分镜卡。
08 默认分段：前 8s 管理台事件链 + 后 10s 自动生成的架构一页图（`assets/demo/architecture_one_pager.png`，无需提供）；放入 `08_a.mp4` 可只替换前 8s 证据镜头，放入 `08.mp4` 可整段 18s 替换。
2026-12-27 真实素材来源/裁剪/隐私排除见 `docs/DESKTOP-MEDIA-INGEST-2026-12-27.md`；素材缺口与验收口径见 `docs/VIDEO-SHOT-PROVIDE-AUDIT-2026-12-27.md`。
注意：`docs/DEMO-SCRIPT.md` 约束手机远程确认=规划中、真机内置麦声学打断=2026-12-27 复测未通过。
