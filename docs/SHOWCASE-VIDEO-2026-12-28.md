# 灶灵 ZaoLing · 2026-12-28 完整成片候选与脚本（3 技能厨房 Agent 版）

> 产物：`video/zaoling_showcase_hybrid_draft_20261228.mp4`（160.5s / 1920×1080 / 24fps / H.264 + AAC / 53.2 MiB）
> 校验：SHA-256 `155ae6cccc65d0f80ac58f387759bae7403071a18815da2fa01cdef542d09d99` · 分镜接触表 `video/storyboard_showcase_contact_sheet_20261228.png` · 配音字幕 `video/zaoling_showcase_20261228.zh.srt`
> CRO 审计：`docs/CRO-SHOWCASE-VIDEO-2026-12-28.md`（含 F1–F6 初审淘汰项 / W1–W6 终评胜负手 / 损失账本 / 12 场更新表）
> Live 素材溯源：`docs/LIVE-MEDIA-INGEST-2026-12-28.md` · `data/live_media_ingest_20261228.json`
> 定位：**3 技能厨房 Agent 完整成片候选**。主线是「一个 Agent，3 个技能，帮你打理厨房」：巡检（自动 / 手动多图）→ 烹饪（食材池 / 教学 / 家庭设置 / 营养 / 提醒 / 记忆）→ 语音（事实与自由问答 / 上下文）；管理台 / 远程控制 / 手机补拍 / 真实食材照片用 2026-12-28 live 页面与冰箱实拍照片穿插，不抢 3 技能主线。缺失真板动态镜头用**画面内明确标注的 MOTION MIMIC** 补位；文件名保留 `hybrid_draft`，因此 `scripts/review_packet.py` 的 F5 真板成片项仍保持 pending=1，不把示意补位冒充真板实拍。

## 1. 时间线 / 场景故事（12 场，160.5s）

| # | 时间 | 场景 | 时长 | 素材 | 旁白脚本 |
|---|---|---|---|---|---|
| 01 | 0:00.0–0:06.0 | `hook` · 片头 · 一个 Agent 帮你打理厨房 | 6.0s | 真实厨房静帧 + 排版 | 灶灵，一个帮你打理厨房的 Agent：巡检、烹饪、语音。 |
| 02 | 0:06.0–0:18.0 | `overview` · 3 个技能，帮你打理厨房 | 12.0s | 真实厨房/真板片段 + 4 张 live 2026-12-28 卡（管理台 /capture /control / 真实食材照片） | 巡检看安全，烹饪管一餐，语音随时问；管理台、远程控制、手机补图和真实食材照片，都串在同一条链路上。 |
| 03 | 0:18.0–0:33.0 | `patrol_auto` · 巡检 · 自动盯当前视野 | 15.0s | live 2026-12-28 管理台远程控制 Tab（板端预览 + 告警 + 自动/手动巡检入口）+ 结构化示意 | 自动巡检只看当前视野：同一帧看灶台、水槽、人在不在。模型给判断，状态机做决定；看不清就报 unknown，不假报 safe。 |
| 04 | 0:33.0–0:46.0 | `patrol_manual` · 巡检 · 手机多图补拍 | 13.0s | live 手机 /capture + 已收记录（真实食材缩略图）+ live /control + 流程说明 | 看不到或想补多个位置，就点手动巡检：手机一次传多张灶台、水槽，合并成一份报告；补图页把巡检补拍和补充食材严格分开。 |
| 05 | 0:46.0–1:01.0 | `patrol_loop` · 巡检 · 判定→动作→确认 | 15.0s | live 2026-12-28 板端 640×480 当前屏幕 + MOTION MIMIC（画面内标注） | 离开厨房、灶有余温且无人，十五秒后升级 danger：红条、喊话、推送；误报在设备旁说「我在这里」降级，手机远程确认未上线。 |
| 06 | 1:01.0–1:16.0 | `cook_pool` · 烹饪 · 食材池 → 推荐 | 15.0s | 真实管理台 21:44 / 21:59 截图 + 真实冰箱/冻柜食材照片 2×2（live photo inbox） | 烹饪不是甩菜谱：拍台面、手机补图、随口说，三源汇成一个食材池；先核对家里有什么，再从 163 道本地真实菜谱里推荐，缺什么明说。 |
| 07 | 1:16.0–1:32.0 | `cook_teach` · 烹饪 · 分步教 + 提醒 + 任务栈 | 16.0s | 真板完成态实拍片段 + MOTION MIMIC（画面内标注） | 选好菜就开火：每一步有语音、屏幕步骤卡和计时提醒；看不清就报 unknown。做到一半被叫走，说先等等，任务挂起；回来说回来继续，接着原步骤和计时走。 |
| 08 | 1:32.0–1:48.0 | `cook_home` · 烹饪 · 家庭设置 / 营养 / 记忆 | 16.0s | 真板营养条渲染（示例数据）+ 能力卡 | 它还会记住你家：家庭档案、忌口和份量；确认吃掉哪一顿，才记一顿，粗估营养并推荐下一顿缺什么；说错了能改、能删，不编造。 |
| 09 | 1:48.0–2:05.5 | `voice` · 语音 · 事实自由问答，带上下文 | 17.5s | 真板硬件静帧 + MOTION MIMIC（画面内标注） | 语音不只是问菜谱：鸡蛋煎多久、今天吃了什么、刚才巡检怎么样，都能顺着当前上下文答。顺序多轮和 USB 近端随时打断已验证；内置麦声学打断还没通过，如实说明。 |
| 10 | 2:05.5–2:17.5 | `evidence` · 动作验证 + 证据链 | 12.0s | live 2026-12-28 管理台记录与报告（1558 条审计、哈希链 OK、5 条照片不一致标红）+ 哈希链示意 | 每一步动作都有验证和带图事件，写进 SHA-256 哈希链，可回看、可复核、可导出；低光看不清就报 unknown，夜间自动休眠省电。 |
| 11 | 2:17.5–2:31.5 | `arch` · 本地 MiniCPM 三层混合架构 | 14.0s | 架构流程图（自动生成） | 不是 API 套壳：板端听和看，MiniCPM 做判定和问答；菜谱、计时、任务栈和失败兜底交给确定性工程，3 技能才稳定闭环。 |
| 12 | 2:31.5–2:40.5 | `outro` · 片尾 · 灶灵 ZaoLing | 9.0s | 品牌片尾 + 真实厨房静帧 | 灶灵，一个帮你打理厨房的三技能 Agent；开源仓库 GitHub 搜索 JaceHo 斜杠 ZaoLing。 |

### 1.1 逐场 CRO 要点（带走 / 下一场钩子 / 改法）

| # | 观众带走（takeaway） | 下一场钩子（bridge） | 本版改法 |
|---|---|---|---|
| 01 | 5 秒内知道：灶灵是一个帮你打理厨房的 3 技能 Agent（巡检/烹饪/语音），不是三个 App | 这 3 个技能怎么协作？→ 总览 | 去掉以灶安全为全局钩子的旧首屏；94px 身份句 + 42px 3 技能副句 + 证据 pill + 真厨房实拍 |
| 02 | 一块板、一个 Agent、3 技能；管理台 / 远程控制 / 手机补拍 / 真实食材照片都是同一条链路上的真实证据 | 先摊开巡检：自动盯当前视野，手动多图补拍 → | 按 JTBD 给 3 技能总览；底部 4 张 live 缩略图把管理台 / 手机 /capture / 手机 /control / 真实食材照片可视化穿插 |
| 03 | 自动巡检 = 当前视野同帧三目标；管理台同屏看到板端画面与告警；模型判断、状态机决策，unknown 不假报 safe | 当前视野看不到怎么办？→ 手机手动多图补拍 | 左侧换 live 管理台远程控制 Tab（板端预览 + 当前告警 + 自动/手动巡检入口），不再用旧 22:53 截图 |
| 04 | 挡视角/多位置 → 手机多图补拍合并成一份报告；巡检补拍/补充食材严格隔离；真实食材缩略图 + 远程控制同屏穿插 | 拍到了，下一步怎么判定和处置？→ | 左侧换 live 手机 /capture；底部并排 live 已收记录（真实食材缩略图 + 场景标签）与 live /control 页面 |
| 05 | away+灶热+无人→15s→danger 三端动作；误报在设备旁确认，手机远程确认未上线 | 巡检闭环讲完，摊开烹饪技能：先看食材池 → | 左侧换 live 2026-12-28 板端 640×480 当前屏幕（告警 + 自动/手动巡检入口）；安全边界与 MIMIC 保留 |
| 06 | 真实冰箱食材照片 + 拍台面/手机补图/随口说 → 一个食材池；先核对，再从 163 道本地菜谱推荐 | 选好菜，它怎么教你做？→ | 烹饪技能第 1 场：左侧真实管理台食材池；下方 2×2 真实冰箱/冻柜照片（白菜/青椒、鸡蛋、排骨/肉、冻虾/冻品）→ 7 张照片入食材本 |
| 07 | 分步教学 + 计时提醒 + unknown；被叫走可挂起，回来从原步骤和计时继续 | 除了做菜，它还怎么懂你家？→ | 把教学/提醒/失败路径/任务栈收进烹饪技能，不再单列任务栈大场；示意明确标注 |
| 08 | 家庭设置（家庭档案/忌口/份量）+ 营养粗估 + 四类持久记忆；只记确认餐次、可改可删、非医疗建议 | 做饭时手忙，或者想随口问点事实？→ 语音技能 | 用一场把家庭设置/营养粗估/记忆讲全，标注示例数据与粗估边界 |
| 09 | 语音是事实/自由问答：不限菜谱，自动带入当前菜/步骤、食材池、计时、巡检状态、饮食记忆；边界如实标注 | 三技能都会动作，怎么证明不是黑箱？→ | 语音从“做饭边问”扩展为事实/自由问答 + 上下文，展示跨烹饪/巡检/饮食记忆三类问题 |
| 10 | 动作→验证→带图事件→SHA-256 链，可回看/复核/导出；真实管理台把哈希通过与 5 条照片不一致都标出来；低光 unknown + 省电休眠 | 这套 3 技能 Agent 靠什么跑起来？→ 架构 | 左侧换 live 管理台记录与报告（1558 条审计 / 哈希链 OK / 5 条照片不一致主动标红复核），不藏未通过项 |
| 11 | 板端听看 + MiniCPM 判定问答 + 确定性闭环：3 技能共用一个 Agent 稳定运行 | 最后，记住灶灵是什么 → | 架构场对齐 3 技能 Agent 主线与模型/确定性分工（W3） |
| 12 | 记住「一个 Agent，3 个技能，帮你打理厨房」；行动是去 GitHub 看开源仓库 | END | 片尾只保留一个身份记忆点和唯一 CTA（开源仓库 / MIT / 可复跑） |

## 2. 从 raw 到成片的链路

> 架构一页图于 2026-12-28 升级为**流程/图结构**：`板端边缘层（相机/麦克风/预筛/NPU 小模型）→ 模型路由（可选 LAN 本地 / qa 默认云端 MAP）→ 两层 MiniCPM 能力节点 → 板端确定性闭环（结构化判定 → 状态机 → 风险分级 → 动作 → SHA-256 事件链 → 管理台/手机）`，由 `scripts/make_architecture_onepager.py` 自动生成（本版 `arch` 场景整幅使用，1920×1080）。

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
data/board_nutrition_ui.png                      板端营养条渲染（示例数据）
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
assets/demo/live_admin_records_20261228.png       管理台记录与报告（1558 条审计 / 哈希链 OK / 5 条不一致标红）
assets/demo/live_admin_pantry_20261228.png        管理台菜谱与食材
assets/demo/live_board_screen_20261228.jpg        板端当前 640×480 巡检屏幕
assets/demo/live_capture_mobile_20261228.png / live_capture_wide_20261228.png
assets/demo/live_capture_list_wide_20261228.png   已收记录（场景标签 + 真实食材缩略图）
assets/demo/live_control_wide_20261228.png / live_control_mobile_on_20261228.png
assets/demo/live_ingredient_cabbage_20261228.png / eggs / meat / freezer
assets/demo/live_ingredients_mosaic_20261228.png  4 张真实冰箱/冻柜照片 2×2
        │
        ▼  scripts/build_showcase_film.py（Pillow 合成 1920×1080 场景版式 + ffmpeg zoompan/视频叠窗/转场/编码 + say Tingting TTS + 轻量环境底乐）
video/zaoling_showcase_hybrid_draft_20261228.mp4
video/storyboard_showcase_contact_sheet_20261228.png
data/showcase_film_20261228.json   ← 时间线、逐场旁白、TTS 实测时长、takeaway/bridge/cro_fix、mimic_segments、限制
video/zaoling_showcase_20261228.zh.srt
```

所有 raw Desktop 原片/原图与 live 原始截图仍只留本机；仓库只提交裁剪后的派生图与派生片段。22:53 截图裁剪排除了浏览器 chrome、地址栏、Dock 与通知；22:26/22:27 个人聊天截图继续排除；`up_stove.jpg` / `up_sink.jpg` 测试上传不当作食材照片展示。

## 3. 明确标注的补位与示意（不冒充真拍）

| 段落 | 时间 | 性质 | 画面内标注 |
|---|---|---|---|
| 05 巡检判定→确认（`patrol_loop`） | 46.0–61.0s | MOTION MIMIC：live 2026-12-28 板端屏幕 + 确认交互示意 | `MOTION MIMIC · 确认交互示意（真拍待补）`；「安全边界：确认必须在设备旁；手机远程确认仍为规划中，不冒充已实现」；`/control` 只做远程查看与控制 |
| 07 烹饪任务栈（`cook_teach`） | 76.0–92.0s | MOTION MIMIC：真实真板完成态片段 + 任务栈卡片 | pill `交互示意 · 真拍待补`；「任务栈实现与单测已入库；真人语音验收录屏待补拍」 |
| 09 语音上下文问答（`voice`） | 108.0–125.5s | MOTION MIMIC：真实真板硬件静帧 + 对话气泡 | 画面内 `示意补位`；「语音交互为标注示意；真板动态片段待补拍」；边界说明「已验证：顺序多轮 + QA USB 近端随时打断；未通过：内置麦声学打断（2026-12-27 复测）」 |
| 03 自动巡检右侧三目标 | 18.0–33.0s | 结构化输出重构示意 | 左侧 live 2026-12-28 管理台远程控制 Tab；底部「右：结构化输出重构示意 · 同帧三目标真板动态待补拍」 |
| 05 手机推送 | 46.0–61.0s | 推送 UI 示意（画面未展开大卡） | 旁白/文案只讲三端动作；手机远程确认明确未上线；`/control` 只做查看/控制 |
| 10 哈希链 | 125.5–137.5s | 哈希链结构示意 | 「哈希链示意（SHA-256 · prev → next）」；左侧 live 2026-12-28 管理台记录与报告（含 5 条照片不一致标红） |

## 4. 仍缺的真板动态镜头（保持诚实边界）

- F5 P0：`02.mp4`（同帧三目标动态）、`04a_danger_board.mp4`（danger 红屏/喊话）、`04b_phone_push.mp4`（真实手机推送脱敏）、`05.mp4`（设备旁「我在这里」确认降级）。
- P1：`03.mp4`（主动语音汇报）、`06_usb_barge.mp4`（QA USB 近端打断）、`07c_suspend_resume.mp4`（真人语音挂起/恢复）、`08_a.mp4`（证据链/审计动态）、手动巡检真板多图合并。
- 口径不变：内置麦声学打断 2026-12-27 复测未通过；近端输入路径支持随时打断；手机远程确认仍是规划中，`/control` 只能讲远程查看/控制。
- 03/05 已改用 2026-12-28 live 管理台远程控制 Tab / 板端 640×480 当前屏幕；10 已改用 live 管理台记录与报告（显示哈希链 OK · 1558 条；照片不一致 5 条主动标红复核，不藏未通过项）。
- 08 场板端营养条使用示例数据（369 千卡等），不是真实用户饮食；粗估 ±30%、非医疗建议、只记录确认餐次、可改可删。
- 烹饪子幕来自不同真实餐次：06 左侧为 21:44/21:59 管理台食材池/推荐、下方为 live photo inbox 的 4 张真实冰箱/冻柜照片；07 为真板完成态实拍；08 为示例营养条；不伪造成同一次做菜。
- 04 截图中手机 /capture 的列表是「补充食材 · 已并入」场景；巡检补拍仅以同一页的场景隔离说明表达，不拿补充食材记录冒充巡检记录。

## 5. 复现与验收

```bash
# 1) 从本机 ~/Desktop 原始素材重建派生图/派生片段（可选；仓库已含派生文件）
/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/prepare_showcase_20261228.py

# 2) 重渲完整成片（Pillow + ffmpeg + macOS say；约 2–3 分钟）
/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/build_showcase_film.py

# 3) 只预览 12 张场景版式（不编码、不配音）
/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/build_showcase_film.py --plates-only
```

实测验收（2026-12-28 3 技能厨房 Agent 版 + live 素材穿插）：
- 成片 `duration=160.500s`（≤180s），1920×1080，24fps，H.264 + AAC 48kHz 立体声；`size=55,741,741 bytes`（53.2 MiB）；`volumedetect` mean −17.9 dB / max −1.5 dB。
- 12 场全部按时间线落盘，逐场 TTS 均未截断：hook 5.29/6.0 · overview 11.65/12.0 · patrol_auto 12.17/15.0 · patrol_manual 12.65/13.0 · patrol_loop 12.85/15.0 · cook_pool 14.55/15.0 · cook_teach 15.42/16.0 · cook_home 13.34/16.0 · voice 16.99/17.5 · evidence 11.33/12.0 · arch 12.99/14.0 · outro 7.26/9.0。
- 接触表 12 格均为成片中段抽帧，标题为「3 技能厨房 Agent 版」；`hybrid_draft` 文件名让 `review_packet.py` 仍把 F5 视为 pending。
- 字幕 `video/zaoling_showcase_20261228.zh.srt` 12 条，按新旁白与实测 TTS 时长重建；元数据 `data/showcase_film_20261228.json` 含每场 `takeaway / bridge / cro_fix` 与 `mimic_segments`。
- 架构一页图整幅使用并保留薄膜进度条；`scripts/claims_lint.py` 通过。
- live 素材采集与派生清单：`docs/LIVE-MEDIA-INGEST-2026-12-28.md` · `data/live_media_ingest_20261228.json`（2026-12-28 10:31–10:37 CST，ego-browser 本机登录态 + SSH）。