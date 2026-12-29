# 灶灵 ZaoLing · Desktop 真实素材摄入与编辑记录（2026-12-27 晚）

> 范围：把 `~/Desktop` 上 2026-12-27 晚新产出的真板/手机原片与截图，用确定性脚本改写成可入投稿/答辩的真实素材镜头与派生图。
> 结论：**已接入 3 段真实素材镜头（`video/shots/01.mp4`、`07.mp4`、`09.mp4`）+ 7 张真实派生图 + 1 段 66.2s 原声真实素材预剪（DRAFT）**；公开仓只存裁剪后的派生件，不复制 Desktop 原片。
> 权威清单（含 sha256 / 裁剪框 / 限制）：`data/desktop_media_ingest_20261227.json`；脚本：`scripts/ingest_desktop_media.py`、`scripts/build_real_footage_preview.py`。
> 口径：两份视频都仍带 `DRAFT`，**不是 F5 终稿**（本文为 12-27 快照）。2026-12-29 后续：`02.mp4` 已接入 s03，`04a_alert_board / 04b_phone_push / 05` 已作为 warn 级真拍接入 s05；true danger 红屏仍缺，详见 `docs/SUBMISSION-READINESS-2026-12-28-R3.md` §0.4。

## 1. 原始输入与取舍

| 原始文件（`~/Desktop`） | 规格 | 内容（已看画面 + 听写） | 取舍 | 产出 |
|---|---|---|---|---|
| `d7cb75f7e9e41189a7bef31eb1dcc794.mp4` | 80.73s · 720×1280 · 30fps · 约 24MB | 入户门→厨房全景（13–19s）→灶台上方真板硬件近景（20–52s）→真板做菜完成态「琥珀核桃仁，做好了，趁热吃」（62–69s）。原声：回家、叫小宁问今天吃什么、烹饪模式、完成提示 | **采用**：厨房全景 + 真板硬件 + 完成态 | `video/shots/01.mp4`、`07.mp4`（末段）、`assets/demo/console_*` 配套证据；预剪 b1/b2/b3 |
| `e58a4900419aac3975e17e87f7aec328.mp4` | 68.97s · 720×1280 · 30fps · 约 21MB | 多数画面失焦/模糊；可辨「改食材、白菜换娃娃菜/油麦菜、食材放镜头下」等口述 | **不剪入成片**：文字不可读；仅作为交互线索记录，不冒充演示 | 无 |
| `Weixin Videos2026-12-27_221944_558.mp4` | 257.83s · 544×960 · 29fps · 约 48MB | 手机 `/capture` 补图选图（约 8–19s）、手机 `/control` 远程控制页（约 120–232s）、食材池 16 样/推荐/开始教学「醋溜白菜」约 12 分钟/省 15–25 元、真实灶台鸡肉/蛋液 B-roll（240–256s） | **采用**：手机补图 + 教学口播原声 + 灶台 B-roll | `video/shots/09.mp4`；预剪 b4/b5/b6a/b6b |
| `Weixin Image_20261227222037_28_30.jpg` 等 4 张 | 1080×2340 | 手机 `/capture` 已收照片记录、`/control` 首屏、`/capture` 首页、`/control` 远程控制画面 | **采用**：缩至 720px 宽；无手机号/联系人 | `assets/demo/phone_capture_20261227.png`、`phone_capture_inbox_20261227.png`、`phone_remote_20261227.png`、`phone_remote_ready_20261227.png` |
| `Screenshot 2026-12-27 at 21.44.13.png` | 2560×1440 | 管理台远程控制镜像：核对食材 / 食材池(15) / 相机看到 3 样 | **采用**：只裁真板镜像 + 远程控制面板；排除浏览器书签/地址栏/Dock/通知 | `assets/demo/console_pool_20261227.png`（715×710） |
| `Screenshot 2026-12-27 at 21.59.24.png` | 2560×1440 | 管理台「灶台私厨 / 推荐 3/4 玉米炒虾仁 / 食材 16 样 / 缺 1 样虾仁 / 约 12 分钟 / 省 15–25 元」 | **采用**：同上裁剪 | `assets/demo/console_recommend_20261227.png`（715×650） |
| `Screenshot 2026-12-27 at 22.07.41.png` | 2560×1440 | 管理台「跟着做 / 玉米排骨汤 第 7/8 步 / 计时 19:51 / 风险 unknown / 暂时没看清画面，请留意现场」 | **采用**：失败路径证据，同上裁剪 | `assets/demo/console_step_unknown_20261227.png`（715×633） |
| `Screenshot 2026-12-27 at 22.26.18.png`、`22.27.41.png` | 2560×1440 | 聊天/会话窗口，与项目无关且含个人会话界面 | **排除**：不入视频、不入派生图、不入公开仓 | 无 |

> 说明：21:44（15 样）与 21:59（16 样）两张管理台截图相隔 15 分钟，是同一真实链路中「先核对、后推荐」的两个时刻，不是互相矛盾的数据；预剪里已如实标注时间。

## 2. 派生镜头（`video/shots/`，均 1920×1080 / 24fps / H.264 / 静音）

设计原则：原始素材都是 9:16 竖屏；不硬裁成 16:9 损失画面，而用「左侧保留完整竖屏画面卡片 + 右侧证据栏 + 底部来源/隐私注」的编辑部版式，文字全部 Pillow 后期叠加（ffmpeg 无 drawtext 滤镜）。

| 文件 | 时长 / 大小 | 内容 | 来源时间段 | 备注 |
|---|---|---|---|---|
| `01.mp4` | 12.0s / 1.82MB | 真板实拍：左厨房全景 6s + 真板硬件近景 6s | d7cb 13.8–19.8s；31.5–38.5s | 「我出门了」away 触发镜头仍缺，可后续整段覆盖 |
| `07.mp4` | 25.0s / 1.46MB | 4 拍：核对食材（21:44 真实管理台）6.5s → 推荐 3/4 玉米炒虾仁（21:59）6.5s → 第 7/8 步 unknown（22:07）5.5s → 真板完成态 6.5s | 3 张管理台裁剪截图；d7cb 62.4–68.9s | 失败路径 unknown 真实保留；板端完整操作实拍仍待补 |
| `09.mp4` | 5.0s / 0.97MB | 真实灶台 B-roll + 品牌收束（开源仓库地址） | Weixin 0–5s | 仅收束；无隐私信息 |

`video/zaoling_demo_animatic_draft.mp4`（v3，170.046s，7.16MB）已自动接入以上 3 段替换镜头；未提供的段继续用分镜卡/架构一页图。`video/storyboard_contact_sheet.png` 改为从**最终 MP4 各场景中点**抽帧并带场景标签，能直接反映真实素材。

## 3. 原声真实素材预剪（`video/zaoling_real_footage_preview_draft_20261227.mp4`）

- 规格：**66.217s** / 1920×1080 / 24fps / H.264 + AAC 48k stereo / 7.80MB；`mean_volume -21.5 dB`、`max_volume -1.5 dB`（loudnorm I=-16 输出）。
- 设计：**音频优先**（保留手机/板端现场原声，按语义剪开），视频按原片相应时间段或真实管理台截图配画面；字幕为助手听写整理（SenseVoice 复核），不是逐字司法转写；全程 `DRAFT`，结尾明示「非最终投稿片」。
- 分镜（音频全部来自 `d7cb` 或 `Weixin` 原片；仅做剪切、轻降噪/响度整理）：

| 段 | 时长 | 原声来源（原片时间） | 画面来源 | 字幕要点 |
|---|---|---|---|---|
| 片头 | 2.6s | 静音标题卡 | d7cb 厨房帧 | 「真实素材预剪」+ DRAFT 声明 |
| b1 回家 | 6.0s | d7cb 1.8–7.8s | d7cb 13.8–19.8s（厨房全景） | 每天疲惫地回到家里 |
| b2 开问 | 7.0s | d7cb 26.0–33.0s | d7cb 31.5–38.5s（真板硬件） | 小宁，你好，今天该吃什么呢？ |
| b3 完成态 | 6.4s | d7cb 64.0–70.4s | d7cb 62.4–68.8s（真板屏幕完成态） | 继续做琥珀核桃仁；第五步——做好了，趁热吃 |
| b4 手机补图 | 9.0s | Weixin 10.0–19.0s | Weixin 10.0–19.0s | 现在可以手机补图，选择之前拍过的照片 |
| b5 核对→推荐 | 15.5s | Weixin 199.0–214.5s | 21:44 核对食材 + 21:59 推荐（两张真实管理台裁剪） | 食材池已经有 16 个食材了；看推荐：琥珀核桃仁、醋溜白菜、玉米炒虾仁 |
| b6a 开始教学 | 10.7s | Weixin 230.5–241.2s | Weixin 230.5–241.2s | 醋溜白菜，5 步，约 12 分钟；预计比点外卖省 15–25 元 |
| b6b 分步 | 6.3s | Weixin 241.2–247.5s | Weixin 241.2–247.5s | 白菜 400 克，斜刀片成薄片，帮叶分开 |
| 片尾 | 2.6s | 静音标题卡 | Weixin 厨房帧 | github.com/JaceHo/ZaoLing；P0 镜头待补声明 |

- 听写校正记录：原 ASR 对「小宁 / 醋溜白菜 / 一人份」等有变体；为避免口播未确认信息，字幕**不写份数**，其他只保留可听清并与 `kitchen/recipes.json`（醋溜白菜 5 步 / 12 分钟 / 白菜 400 克斜刀片成薄片）一致的要点。「省 15–25 元」在 225–242s 原片复核可听。
- 复算命令：
  ```bash
  /opt/homebrew/opt/python@3.12/bin/python3.12 scripts/ingest_desktop_media.py
  /opt/homebrew/opt/python@3.12/bin/python3.12 scripts/build_real_footage_preview.py
  /opt/homebrew/opt/python@3.12/bin/python3.12 scripts/make_demo_animatic.py
  ```

## 4. 隐私与合规处理

- Desktop 原始视频/截图不复制入公开仓；只提交裁剪/缩放后的派生件与哈希清单。
- 管理台裁剪框只保留真板镜像与远程控制面板：浏览器书签、地址栏、局域网地址、Dock、通知全部排除；抽查见 `console_pool/recommend/step_unknown` 三张派生图。
- 手机截图只保留 ZaoLing `/capture`、`/control` 页面；无手机号、账号、联系人；系统状态栏仅时间等非身份信息。
- 22:26 / 22:27 两张聊天窗口截图已排除；未进入任何派生产物。
- 原片 01 抽油烟机上的设备二维码标签随竖屏画面缩放，分辨率不足以解码，也未作为链接使用；不含个人身份信息。
- `e58a...mp4` 失焦镜头整段不剪入成片，避免用模糊画面充当「真拍」。

## 5. SOTA 选型与工具记录

- **Skill used: `sota`**（双轨检索）+ **`video-promo`（本地已审）** + 在线 `ffmpeg-cli` 参考。
  - 本地 `sota_search.py` 命中 `video-promo`（`/Users/jace/cowork/skills/video-promo/SKILL.md`，已读全）：音频优先、前 3 秒钩子、文字全部后期叠加、静帧/真实镜头、真相比夸张、降级不崩；其定位是 6–60s promo 管道，不直接替代 170s 长片拼接，本任务只取其编辑原则。
  - 在线 `npx skills` 检索：`heygen-com/hyperframes`（190 万 installs，React 渲染偏重，不适合确定性 ffmpeg 管道）、`melvynx/video-agent-skills@short-editing`（4.9K installs，但 Snyk Fail / Socket Warn，**因安全审计不通过被否**）、`henkisdabro/wookstar-claude-plugins@ffmpeg-cli`（103 installs，三项安全审计 Pass；参考其 ffmpeg 滤镜/叠加/合成实践，不新增依赖）、`prunaai/video-editing` 等不匹配。
  - 最终选型：**本地 `video-promo` 原则 + 既有确定性 Pillow/ffmpeg 管道 + 在线 `ffmpeg-cli` 参考**；未安装其它 skill；本地选型日志在 `~/cowork/scratch/sota-routing.log`。
- 工具：Python 3.12（Pillow）+ ffmpeg/ffprobe（无 drawtext/subtitles 滤镜，用 Pillow 叠字）；SenseVoice（`/Users/jace/code/ai/voice-venv`）做原声听写/字幕复核。

## 6. 限制与仍未完成（如实保留）

- **F5 终稿仍缺 P0 镜头**：`02.mp4`（巡检同帧三目标动态）、`04a_danger_board.mp4`（danger 红屏/喊话）、`04b_phone_push.mp4`（真实手机推送）、`05.mp4`（设备旁确认降级）；当前 01/07/09 已接入真实素材，但不等于 F5 完成。
- `01.mp4` 缺「我出门了」away 触发瞬间；`07.mp4` 的板端画面来自管理台镜像截图 + 完成态实拍，不是板端屏幕全程实拍；`09.mp4` 只是收束 B-roll。
- 预剪是 **DRAFT**：没有安全告警、设备旁确认、语音模式/打断镜头；只有做饭链路；不能当 170s 投稿终稿，也不改变 `review_packet.py` 的 `pending=1`。
- W2 真实厨房 6 场景 × ≥10 帧标签化评测未采；W6 post-fix 24h soak 未满；任务栈真板真人语音验收录屏未做；内置麦声学打断 2026-12-27 复测未通过、口径不变。