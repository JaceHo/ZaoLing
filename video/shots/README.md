# 真拍镜头替换目录

按分镜编号放入 `01.mp4` … `09.mp4`（或同编号图片）后，运行：

```bash
/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/make_demo_animatic.py
```

当前已自动检测到的整段替换：`01.mp4`、`07.mp4`、`09.mp4`。

2026-12-29 新增 `02.mp4`：真板巡检屏实拍（15.5s / 1920×1080，裁切放大+去抖+视频/音频降噪，20:46→20:47 刷新三项全 [OK]），已接入 32 拍成片 s03a–c；处理记录 `data/shot_02_processing_20261229.json`。
2026-12-29 再新增同一源片拆出的三段真拍，已接入 s05a–c（处理记录 `data/shot_04_05_processing_20261229.json`）：
- `04a_alert_board.mp4`：真板「警告（中）· 灶台电源表面有水渍」，15.3s / 1920×1080（**warn 级，不是 danger 红屏**）；
- `04b_phone_push.mp4`：真机飞书「灶灵·巡检告警」单向推送，8.6s / 1080×1512（无手机号/头像/token；不出现手机确认）；
- `05.mp4`：真板设备旁点「确认在场」→「已确认在场（90s 内有效）」，16.3s / 1920×1080（不是语音「我在这里」）。
2026-12-29 又新增 `03.mp4`：真板语音模式实拍（24.0s / 1920×1080，裁切 720×440 + 去抖 + 视频/音频降噪；小灵唤醒 → 你问「今天厨房怎么样」→ 灶灵回答「今天家里一切正常，不过灶台电线有点乱，记得收拾一下哦」；最近话题 食材 16 样），已接入 s05d；处理记录 `data/shot_03_processing_20261229.json`，静帧 `assets/demo/board_voice_memory_20261229.jpg`。
2026-12-29 再新增 `07c_suspend_resume.mp4`：真板任务挂起/恢复实拍（16.0s / 1920×1080，整帧去抖 + 裁切 512×288 + 视频/音频降噪；真人「先停一下」→ 顶部「⏸ 挂起 1 项 · 回来继续」/「已挂起 · 玉米炒虾仁 第 1/5 步」→ 真人「回来继续」→「已恢复挂起任务 · 玉米炒虾仁 第 1/5 步 · 计时 10:00 → 9:41」），已拆成 2×8.0s 接入 s07b / s07c；处理记录 `data/shot_07c_processing_20261229.json`，静帧 `assets/demo/board_suspend_20261229.jpg`、`assets/demo/board_resumed_20261229.jpg`。
2026-12-30 新增 `08_a.mp4`：管理台「记录与报告」证据链动态（9.93s / 1920×1080 / 30fps），裁切、SIFT 稳像、校平、轻度降噪/锐化；画面依次展示清理后概览（带图证据 911/1312、照片 911/911、哈希链 OK·1312 条、复核时间 21:27:30）、「恢复挂起任务 · 玉米炒虾仁 #1229」详情，以及原始元数据 JSON 的 `meta.verify` `state_ok`（`before/after`、`task_resume`、`task_id d3816fe7`、`expected_idx 2`）。处理记录 `data/shot_08a_processing_20261230.json`，静帧 `assets/demo/admin_evidence_{overview,verify,after}_20261230.jpg`。当前 32 拍主成片尚未重渲接入，放在 s10a 接入队列。
仍缺 true danger 红屏/喊话 `04a_danger_board.mp4`（P0）与 `06_usb_barge`、手动多图合并（P1）。
未放入的段继续使用 `video/slides/` 的自动分镜卡。
08 默认分段：前 8s 管理台事件链 + 后 10s 自动生成的架构一页图（`assets/demo/architecture_one_pager.png`，无需提供）；放入 `08_a.mp4` 可只替换前 8s 证据镜头，放入 `08.mp4` 可整段 18s 替换。
2026-12-27 真实素材来源/裁剪/隐私排除见 `docs/DESKTOP-MEDIA-INGEST-2026-12-27.md`；素材缺口与验收口径见 `docs/VIDEO-SHOT-PROVIDE-AUDIT-2026-12-27.md`。
注意：`docs/DEMO-SCRIPT.md` 约束手机远程确认=规划中、真机内置麦声学打断=2026-12-27 复测未通过。
