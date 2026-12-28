# 灶灵 ZaoLing · 2026-12-28 完整成片候选与脚本

> 产物：`video/zaoling_showcase_hybrid_draft_20261228.mp4`（159.0s / 1920×1080 / 24fps / H.264 + AAC / 43.2 MB）
> 校验：SHA-256 `905b07f80933be9549b9de7c7252dd92978e0cb3eb497f512a0fc207f1efb71a` · 分镜接触表 `video/storyboard_showcase_contact_sheet_20261228.png` · 配音字幕 `video/zaoling_showcase_20261228.zh.srt`
> 定位：**完整成片候选**（intro → 真板素材 → 同帧三目标 → App/管理台 → danger 路径 → 人在环路 → 语音 → 烹饪 → 任务栈 → 证据链 → 架构 → 片尾）。缺失真板动态镜头用**画面内明确标注的 MOTION MIMIC** 补位；文件名保留 `hybrid_draft`，因此 `scripts/review_packet.py` 的 F5 真板成片项仍保持 pending=1，不把示意补位冒充真板实拍。

## 1. 时间线 / 场景故事（12 场，159.0s）

| # | 时间 | 场景 | 时长 | 素材 | 旁白脚本 |
|---|---|---|---|---|---|
| 01 | 0:00.0–0:04.5 | `hook` · 片头钩子 | 4.5s | 真实素材 | 离开厨房，灶还热着怎么办？ |
| 02 | 0:04.5–0:16.5 | `intro` · 一块板，三种模式 | 12.0s | 真实素材 | 这是灶灵，一块装在灶台上方的松果 CAM。巡检、烹饪、语音，三种模式共用同一块板、同一套状态机。 |
| 03 | 0:16.5–0:33.5 | `vision` · 同一帧，三个目标一起看 | 17.0s | 真实素材 | 同一帧画面，它同时看灶台、水槽和人在不在场。模型输出结构化隐患与置信度，确定性状态机做跨帧判断；看不清就报 unknown，不假报 safe。 |
| 04 | 0:33.5–0:47.5 | `app_admin` · 同一个入口，三块屏 | 14.0s | 真实素材 | 电脑管理台、手机补拍页和远程控制页，看到的是同一套状态和同一份证据；手机只负责上传和查看，决策仍在板端。 |
| 05 | 0:47.5–1:05.5 | `danger` · 离开厨房 ≠ 离开画框 | 18.0s | 真实素材 | 真正危险的不是看到火，而是离开厨房后，灶还热、画面里又没人。十五秒宽限一过，升级为 danger：屏幕红条、语音喊话、手机推送，同一时刻写进哈希事件链。 |
| 06 | 1:05.5–1:17.5 | `confirm` · 设备旁说一句：我在这里 | 12.0s | MOTION MIMIC（画面内标注） | 设备旁一句「我在这里」，确认窗口内就降级为 safe；手机远程确认仍在规划，不冒充已实现。 |
| 07 | 1:17.5–1:33.0 | `voice` · 边做边问，顺序多轮 | 15.5s | MOTION MIMIC（画面内标注） | 回到厨房，直接问：鸡蛋要煎多久？语音模式接住追问。顺序多轮和 USB 近端输入已验证；内置麦声学打断复测未通过，如实标注。 |
| 08 | 1:33.0–1:58.0 | `cook` · 同一块板，灶台私厨 | 25.0s | 真实素材 | 同一块板，换个身份就是灶台私厨。拍台面、手机补图、随口说，三源汇成一个食材池；先核对，再推荐。一百六十三道真实菜谱本地确定性检索，不让模型自由编步骤。做菜时每一步有语音和计时；看不清就报 unknown，提醒留意现场。 |
| 09 | 1:58.0–2:08.0 | `stack` · 先等等 / 回来继续 | 10.0s | MOTION MIMIC（画面内标注） | 做到一半被叫走？说「先等等」，任务挂起；回来说「回来继续」，它接着刚才的步骤和计时。 |
| 10 | 2:08.0–2:16.5 | `evidence` · 每一步，都留证据 | 8.5s | 真实素材 | 每一步动作都有验证、带图事件和 SHA-256 哈希链，可回看、可复核。 |
| 11 | 2:16.5–2:30.5 | `arch` · 本地 MiniCPM 三层混合架构 | 14.0s | 架构流程图（自动生成） | 模型不是 API 套壳：板端听和看，MiniCPM 做判定和问答；菜谱、计时、任务栈和失败兜底交给确定性工程。 |
| 12 | 2:30.5–2:39.0 | `outro` · 片尾 · 灶灵 ZaoLing | 8.5s | 品牌片尾 | 我家厨房请了个灶灵：替我盯灶，也教我开小灶。开源仓库：GitHub 搜索 JaceHo 斜杠 ZaoLing。 |

## 2. 从 raw 到成片的链路

> 架构一页图已于 2026-12-28 升级为**流程/图结构**：`板端边缘层（相机/麦克风/预筛/NPU 小模型）→ 模型路由（可选 LAN 本地 / qa 默认云端 MAP）→ 两层 MiniCPM 能力节点 → 板端确定性闭环（结构化判定 → 状态机 → 风险分级 → 动作 → SHA-256 事件链 → 管理台/手机）`，由 `scripts/make_architecture_onepager.py` 自动生成（12 场 `arch` 场景整幅使用，1920×1080）。

```
~/Desktop 原始素材（仅本机，不入库）
  ├─ d7cb75f7…mp4（真板实拍：厨房 / 真板 / 完成态）
  ├─ Weixin Videos2026-12-27_221944_558.mp4（手机 /control 录屏 + 灶台 B-roll）
  ├─ Screenshot 2026-12-27 at 22.53.42.png（管理台远程控制实时画面）
  └─ 已有的 4 张手机图 + 3 张 21:44/21:59/22:07 管理台截图（上一轮已入库派生图）
        │
        ▼  scripts/prepare_showcase_20261228.py
data/showcase_film_ingest_20261228.json   ← raw/派生 SHA-256、裁剪框、抽取时间点、隐私与边界
assets/demo/kitchen_hero_20261227.png            真厨房帧（d7 15.5s）
assets/demo/board_hardware_hero_20261227.png     真板屏幕帧（d7 56.8s）
assets/demo/board_done_hero_20261227.png         真板完成态帧（d7 65.0s）
assets/demo/cook_broll_hero_20261227.png         灶台 B-roll 帧（Weixin 246.0s）
assets/demo/console_remote_board_20261227.png    真实管理台镜像 685×695（22:53，danger 红条）
assets/demo/console_remote_panel_20261227.png    真实远程控制侧栏 365×575
assets/demo/console_remote_overview_20261227.png 真实管理台总览 1065×730
video/clips/d7_kitchen_20261227.mp4              真厨房竖屏片段 5.5s（14.0–19.5s）
video/clips/d7_board_20261227.mp4                真板屏幕片段 6.5s（56.6–63.1s）
video/clips/d7_board_done_20261227.mp4           真板完成态片段 6.0s（62.4–68.4s）
video/clips/weixin_phone_remote_20261227.mp4     手机 /control 真实录屏 14.0s（178.0–192.0s）
video/clips/weixin_cook_broll_20261227.mp4       灶台 B-roll 8.0s（244.0–252.0s，备用）
        │
        ▼  scripts/build_showcase_film.py（Pillow 合成 1920×1080 场景版式 + ffmpeg zoompan/视频叠窗/转场/编码 + say Tingting TTS + 轻量环境底乐）
video/zaoling_showcase_hybrid_draft_20261228.mp4
video/storyboard_showcase_contact_sheet_20261228.png
data/showcase_film_20261228.json   ← 时间线、逐场旁白、TTS 实测时长、mimic_segments、限制
video/zaoling_showcase_20261228.zh.srt
```

所有 raw Desktop 原片/原图仍只留本机；仓库只提交裁剪后的派生图与派生片段。22:53 截图裁剪排除了浏览器 chrome、地址栏、Dock 与通知；22:26/22:27 个人聊天截图继续排除。

## 3. 明确标注的补位与示意（不冒充真拍）

| 段落 | 时间 | 性质 | 画面内标注 |
|---|---|---|---|
| 06 设备旁确认（`confirm`） | 65.5–77.5s | MOTION MIMIC：真实真板照片 + 声波/状态机动画 | 右上 `MOTION MIMIC · 交互示意`；图面 `示意补位`；底部「设备旁确认动作尚未拍到；手机远程确认仍为规划中，不冒充已实现」 |
| 07 语音模式（`voice`） | 77.5–93.0s | MOTION MIMIC：真实真板照片 + 对话气泡 | 同一标注体系；画面内写明「内置麦声学打断：2026-12-27 复测未通过」及「不夸大『可随时打断』」 |
| 09 任务栈（`stack`） | 118.0–128.0s | MOTION MIMIC：真实完成态照片 + 挂起/恢复卡片 | 右上 `MOTION MIMIC · 交互示意`；「会话栈实现与单测已入库；真人语音验收录屏待补拍」 |
| 03 同帧三目标右侧卡 | 16.5–33.5s | 结构化输出重构示意 | 左侧为真实管理台镜像 22:53；底部写明「右：结构化输出重构示意 · 真板动态三目标待补拍」 |
| 05 手机推送卡片 | 47.5–65.5s | 推送 UI 示意 | 卡片内写明「飞书机器人通道已就绪 · 推送界面示意（真拍脱敏待补）」 |
| 10 哈希链 | 128.0–136.5s | 哈希链结构示意 | 「哈希链示意（SHA-256 · prev → next）」 |

## 4. 仍缺的真板动态镜头（保持诚实边界）

- F5 P0：`02.mp4`（巡检同帧三目标动态）、`04a_danger_board.mp4`（danger 红屏/喊话）、`04b_phone_push.mp4`（真实手机推送脱敏）、`05.mp4`（设备旁「我在这里」确认降级）。
- P1：`03.mp4`（主动语音汇报）、`06_usb_barge.mp4`（QA USB 近端打断）、`07c_suspend_resume.mp4`（真人语音挂起/恢复）、`08_a.mp4`（证据链/审计动态）。
- 口径不变：内置麦声学打断 2026-12-27 复测未通过；近端输入路径支持随时打断；手机远程确认仍是规划中，`/control` 只能讲远程查看/控制。
- 现有场景中 22:53 管理台截图的三条隐患行是修复前同帧复用显示的真实旧记录；片中只把它当「真实管理台镜像/告警红条」证据，右侧三目标卡明确标为结构化输出重构示意，不宣称截图里三目标已各自正确判定。

## 5. 复现与验收

```bash
# 1) 从本机 ~/Desktop 原始素材重建派生图/派生片段（可选；仓库已含派生文件）
/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/prepare_showcase_20261228.py

# 2) 重渲完整成片（Pillow + ffmpeg + macOS say；约 2 分钟）
/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/build_showcase_film.py

# 3) 只预览 12 张场景版式（不编码、不配音）
/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/build_showcase_film.py --plates-only
```

实测验收（2026-12-28）：
- 成片 `duration=159.000s`，1920×1080，24fps，H.264 + AAC 48kHz 立体声；峰值/响度安全（`volumedetect` max −1.4 dB，环境底乐间隙 RMS ≈ −42.4 dB）。
- 12 场全部按时间线落盘，逐场 TTS 均未截断（最长 cook 23.25s / 25.0s；outro 8.19s / 8.5s）。
- 接触表 12 格均为成片中段抽帧；`hybrid_draft` 文件名让 `review_packet.py` 仍把 F5 视为 pending。
- 架构一页图已升级为流程图版并同步重渲成片：`assets/demo/architecture_one_pager.png`（1920×1080，2× 超采样）+ `scripts/make_architecture_onepager.py`；成片 `arch` 段与分镜接触表已同步更新。
