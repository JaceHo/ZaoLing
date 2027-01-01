# 《灶灵 ZaoLing》演示视频镜头表（2026-12-29 · 32 拍三个本事版；v15 当前口径见顶部横幅）

> **⚠️ 2027-01-01 v15 口号统一与片头/片尾重渲（当前最新，优先于本文历史内容）**：主句「一块板，一个 Agent，三个本事。盯灶，教做菜，随时问。」；s01a 三行主句 + 副句、s01b 三张卡「盯灶 / 教做菜 / 随时问」、s02a「三个本事，共用一块板」、s12a 片尾「一块板，一个 Agent，三个本事」+ 三 pill；17 条 Edge-TTS 全量重录（`zaoling-microbeats-edge-zf-xiaoxiao-slogan-v15`），其余 28 拍画面未改；当前终稿 `video/zaoling_showcase_20261230_final.mp4`（178.403s / 32 拍 / 1920×1080 / 38,368,903B / SHA-256 `0e9a32e3c0f078b1fc021b4c33b036ce2d834f472023a6b7db8292ae37a284b6`）；VXO `L_VXO=0.0867 / gate=PASS / coverage=0.9955 / E1-measured`；audit -14.65 LUFS / -1.93 dBTP；14 拍真实交互人声 + 1 拍真板画面/环境声（s05c）+ 17 拍 Edge-TTS 旁白，**0 拍 MOTION MIMIC**；仅用户语音匿名化 ~1.21×，小灵/板端回答保留原声 1.0×。本文旧正文中的 `hybrid_draft`、`07cb3b40…`、F5 pending、4 拍示意为历史；当前状态以 `docs/SUBMISSION-READINESS-2027-01-01.md` 为准。


> 当前产物：`video/zaoling_showcase_hybrid_draft_20261228.mp4`（**175.9s / 32 拍 / 1920×1080 / 24fps / 37,126,975B / SHA-256 `07cb3b40…`**，2026-12-29 23:59 重渲：s03a–c 真板巡检 `video/shots/02.mp4`；s05a–c 真板警告/真飞书推送/板端确认 `04a_alert_board.mp4 / 04b_phone_push.mp4 / 05.mp4`；s05d 真板语音模式 `03.mp4`（小灵唤醒 + 记忆汇报）；s07b/s07c 真板任务挂起/恢复 `07c_suspend_resume.mp4`（16.0s 拆 2×8.0s）；2026-12-30 对 32 拍 / 175.9s 新主成片（SHA `07cb3b40…`，37,126,975B）重跑 VXO `ingest + loss`（`vxo-loss/1.2`）：`L_VXO=0.0856`、`L_top=0.0554`、`L_bottom=0.1164`、`grade=healthy`、`gate=PASS`、`coverage=0.9955`、`E1-measured`；旧 30 拍 / 160.5s 读数 `0.0757` 对应旧 hash `e27204ab…`（`vxo-loss/1.1`），仅作历史记录）；字幕 32 条；接触表 `video/storyboard_showcase_contact_sheet_20261228.png`（6×6）。
> **当前终稿不再是 `hybrid_draft`**：`video/zaoling_showcase_20261230_final.mp4`（v15：178.403s / 32 拍 / 1920×1080 / 38,368,903B / SHA `0e9a32e3…`）已封版，`review_packet.py --strict` PASS；s09a–c 真板原声裁切接入、s09d 真实板端语音界面截图 + 边界卡，**0 拍 `MOTION MIMIC`**；s05 true danger 链（`04a_danger_board.mp4` / `04b_danger_push.mp4` / `05_danger_ack.mp4`）、s03 真板巡检 `02.mp4`、s05d 语音模式 `03.mp4`、s07b/s07c 任务挂起/恢复 `07c_suspend_resume.mp4` 均真板/真机实拍。`hybrid_draft`/旧 175.9s/`07cb3b40…` 为历史快照，不再代表当前终稿。
> 历史产物（只作存档）：170s 分镜草稿 `video/zaoling_demo_animatic_draft.mp4`、66s 原声预剪 `video/zaoling_real_footage_preview_draft_20261227.mp4`、`video/shots/01/07/09.mp4`。这三段真实素材仍被 `scripts/ingest_desktop_media.py` 自动检测并接入历史动画草稿 v3；32 拍成片另用 `video/clips/d7_*_20261227.mp4` 与 live 静帧，下表保留自动检测登记。

| 镜号 | 真实素材文件 | 取代 | 状态 |
|---|---|---|---|
| 01 | `video/shots/01.mp4`（真厨房全景 + 真板硬件） | 01 厨房全景 / 真板硬件 | 真实素材已接入（历史动画草稿 v3） |
| 02 | `video/shots/02.mp4`（真板巡检屏实拍 · 2026-12-29；2027-01-01 speaker-aware 音轨重建） | s03a–c 同帧三目标 / 模型→状态机 / unknown | ✅ 已接入 32 拍成片；裁切 960×540 → 去抖/轻降噪 → 1080p 15.5s；巡检三项全 [OK]；s03a 真实语音：用户「自动巡检」→ 小灵「好，马上开始巡检」（用户声 1.12×、小灵原声 1.0×；成片再对用户声追加 1.08×） |
| 03 | `video/shots/03.mp4`（真板语音模式：小灵唤醒 + 记忆汇报 · 2026-12-29） | s05d 真板语音问答与最近话题 | ✅ 已接入 s05d；24.0s / 1920×1080；裁切 720×440 → 去抖/视频降噪/轻锐化/音频降噪；UI 显示你问「今天厨房怎么样」→ 灶灵回答「今天家里一切正常，不过灶台电线有点乱，记得收拾一下哦」；最近话题 食材 16 样 |
| 04a | `video/shots/04a_danger_board.mp4`（真板 danger 红屏/喊话 · 2026-12-30） | s05a 真板 danger 画面 | ✅ 已接入 s05a；screen-only crop；真板 danger 红屏/喊话；**当前终稿使用 danger 版**（旧 `04a_alert_board.mp4` warn 版为历史） |
| 04b | `video/shots/04b_danger_push.mp4`（真手机飞书 danger 告警 · 2026-12-30） | s05b 真实单向推送 | ✅ 已接入 s05b；phone-screen crop；无手/无头像/无手机号/token；原人声丢弃、静音；不出现手机确认；**当前终稿使用 danger 版**（旧 `04b_phone_push.mp4` warn 版为历史） |
| 05 | `video/shots/05_danger_ack.mp4`（真板 danger 语音确认 · 2026-12-30） | s05c 板端语音确认实拍 | ✅ 已接入 s05c；audio v2.1 取 3.7–5.2s 用户语音确认（已匿名化 ~1.21×）+ 7.0–11.8s 绿框「已确认在场（90s 内有效）」，剪去 5.2–7.0s 无声等待；本拍无小灵语音回答；**当前终稿使用 danger ack 版** |
| 07c | `video/shots/07c_suspend_resume.mp4`（真板任务挂起/恢复 · 2026-12-29） | s07b/s07c 任务挂起与恢复 | ✅ 已接入 s07b/s07c；16.0s / 1920×1080 / 30fps；整帧 deshake + 裁切 512×288 + 视频降噪/轻锐化 + 音频降噪；真人「先停一下」→ 顶部 `⏸ 挂起 1 项 · 回来继续` / `已挂起 · 玉米炒虾仁 第 1/5 步` → 真人「回来继续」→ `已恢复挂起任务 · 玉米炒虾仁 第 1/5 步` · 计时 10:00 → 9:41；拆 2×8.0s |
| 07 | `video/shots/07.mp4`（真板 + 完成态） | 07 真板完成态 | 真实素材已接入（历史动画草稿 v3） |
| 09 | `video/shots/09.mp4`（真实灶台 B-roll + 片尾） | 09 片尾 | 真实素材已接入（历史动画草稿 v3） |

## 当前 32 拍与素材状态

| 拍 | 时间 | 场景 | 素材状态 | 口径要点 |
|---|---|---|---|---|
| s01a–b | 0:00–0:06 | 片头 · 一块板，一个 Agent，三个本事 / 盯灶，教做菜，随时问 | ✅ 真实厨房静帧 + 排版 + 3 张本事卡 | 2.8s 主句；s01b 卡片徽章「盯灶 / 教做菜 / 随时问」6s 内完成 |
| s02a–b | 0:06–0:18 | 总览 · 三个本事共用一块板 / live 入口 | ✅ 真实厨房/真板片段 + 管理台/手机补食材/远程控制说明卡 | 管理台 / `/capture`（手机补食材）/ `/control`（远程运维，可随时关闭、5 分钟没操作也能自动关闭）/ 真实食材同链路 |
| s03a–c | 0:18–0:33 | 自动巡检 · 只看当前视野 / 模型→状态机 / unknown | ✅ **真板巡检屏实拍原声** `video/shots/02.mp4` + 三目标 [OK] 卡/流程卡 | 2026-12-29 实拍：灶台/水槽/人在场均 [OK] 未见厨房安全隐患；20:46→20:47 刷新仍全 [OK]；s03a 真板语音：用户「自动巡检」→ 小灵「好，马上开始巡检」（用户语音匿名化、小灵回答原声） |
| s04a–c | 0:33–0:46 | 手动巡检 · 多图补拍 / 合并一份报告 / 场景隔离 | ✅ live 手机 `/capture` + 已收记录 + `/control` | 巡检补拍/补充食材严格隔离；手动多图合并真板录屏待补（P1） |
| s05a–c | 0:46–1:01 | 巡检闭环 · 真板 danger 红屏→真飞书推送→设备旁语音确认 | ✅ **真板/真机实拍**（3 拍 15.0s）：`04a_danger_board` + `04b_danger_push` + `05_danger_ack` | 离开厨房+无人→真板 danger 红屏/喊话；真实飞书单向推送（静音、手机屏裁切）；设备旁语音确认→绿框「已确认在场（90s 内有效）」；audio v2.1 保留用户语音确认（已匿名化 ~1.21×，剪 1.8s 无声等待；无小灵语音回答）；手机远程确认未上线；s05a 手机录像未拾取喊话 |
| s05d | 1:01.0–1:08.4 | 语音 · 小灵唤醒 + 记忆汇报（真板实拍） | ✅ **真板语音模式实拍** `03.mp4`（7.4s，取 03 的 16.5–23.9s）+ 3 状态卡 | 画面/状态卡呈现小灵唤醒 → 你问「今天厨房怎么样」→ 灶灵回答「今天家里一切正常，不过灶台电线有点乱，记得收拾一下哦」；**audio v2.1 真实原声含小灵回答（保留原声 1.0×）+ 用户「好的，谢谢你」（已匿名化 ~1.21×）**（不含更早唤醒/提问）；最近话题 食材 16 样；不是无条件主动播报 |
| s06a–b | 1:08.4–1:23.4 | 烹饪 · 三源食材池 / 先核对→163 道菜谱推荐 | ✅ 真实管理台 + 2×2 真实冰箱/冻柜照片 | 真实照片/管理台来自 21:44/21:59 与 live 收件箱，不伪造成同一次 |
| s07a–c | 1:23.4–1:47.4 | 烹饪 · 分步教学+提醒+unknown / 真板任务挂起 / 真板回来继续 | ✅ 真板完成态实拍（s07a）+ **真板实拍** `07c_suspend_resume.mp4`（s07b 1:31.4–1:39.4；s07c 1:39.4–1:47.4，各 8.0s） | 真人口令「先停一下 / 回来继续」+ 顶部 `⏸ 挂起 1 项 · 回来继续` + `已挂起/已恢复挂起任务 · 玉米炒虾仁 第 1/5 步` + 计时 10:00 → 9:41；**audio v2.1 真人口令已匿名化 ~1.21×、小灵应答保留原声 1.0×，并在 1.15s 起叠短 TTS 桥接**；句间 jump-cut，非单次连续无剪辑录像 |
| s08a–c | 1:47.4–2:03.4 | 烹饪 · 家庭档案 / 只记确认餐次±30% / 可改可删 | ✅ 真板营养条（示例数据）+ 能力卡 | 非医疗、只记确认餐次、可改可删 |
| s09a–d | 2:02.3–2:23.0 | 语音 · 饮食记忆 / 切回巡检模式 / 连续换菜 / 内置麦未通过 | ✅ **真板原声裁切 + 真板语音界面截图**：s09a `10_voice_meal_memory`、s09b `10_voice_patrol_mode`、s09c `10_voice_recipe_switch`、s09d 真实语音界面截图 + 边界卡；**0 拍 MOTION MIMIC** | P1 补 `06_usb_barge.mp4`（不阻塞）；**近端输入路径支持随时打断；内置麦声学打断未通过（2026-12-27 复测）** |
| s10a–b | 2:20.9–2:32.9 | 证据链 · 动作→验证→带图事件→SHA-256 / 低光+省电 | ✅ live 管理台记录与报告（采集时 1558 条 / 链 OK / 5 条不一致标红）+ 哈希链示意 | P1 补 `08_a.mp4` 真板/审计动态；不藏未通过项 |
| s11a–b | 2:32.9–2:46.9 | 架构 · 不是 API 套壳 / 确定性工程闭环 | ✅ `assets/demo/architecture_one_pager.png` 分层流程图（脚本自动生成） | 板端听看 + MiniCPM 判定问答 + 确定性工程 |
| s12a–b | 2:49.0–2:58.0 | 片尾 · 三个本事记忆点 / 唯一 CTA 开源仓库 | ✅ 居中品牌片尾「一块板，一个 Agent，三个本事」+ 三 pill + 动态 App 图标（无左右重复 URL） | 唯一 CTA：GitHub `JaceHo/ZaoLing`；口播 JaceHo 斜杠 ZaoLing / 搜灶灵也能找到 |

## 仍缺真板实拍镜头（验收口径）

| 优先级 | 文件 | 内容 | 替换 / 接入位置 |
|---|---|---|---|
| **P0** | `video/shots/04a_danger_board.mp4` | away + 灶热 + 无人 → **真板 danger 红屏/喊话**（受控演示或用关火余温，不制造无人看管明火） | 若有则替换 s05a 的 warn 级画面或在 s05 后补一拍；不把现有 warn 素材标成 danger |
| P1 | `video/shots/06_usb_barge.mp4` | QA USB 近端打断真实录屏（不可用内置麦冒充） | 可选补充；s09 已无示意/0 拍 MOTION MIMIC |
| P1 | `video/shots/08_a.mp4` | 动作验证 + 哈希链留痕动态特写 | 替换 s10a 哈希链示意 |
| P1 | 手动巡检真板多图合并录屏 | 手机多图上传 → 板端合并报告（巡检场景，不是补充食材） | 替换 s04b 流程示意 |

> 2026-12-29 已补 `02.mp4` 并接入 s03a–c（处理记录 `data/shot_02_processing_20261229.json`）；同一 54s 源片拆出 `04a_alert_board.mp4` / `04b_phone_push.mp4` / `05.mp4` 并接入 s05a–c（处理记录 `data/shot_04_05_processing_20261229.json`）；`03.mp4`（21:32 源片，裁切/去抖/视频+音频降噪）已接入 s05d（处理记录 `data/shot_03_processing_20261229.json`），静帧 `assets/demo/board_voice_memory_20261229.jpg`；`07c_suspend_resume.mp4`（23:45 源片，去抖/裁切/视频+音频降噪/句间 jump-cut）已接入 s07b/s07c（处理记录 `data/shot_07c_processing_20261229.json`），静帧 `assets/demo/board_suspend_20261229.jpg`、`board_resumed_20261229.jpg`；对应 s05 静帧 `assets/demo/board_warn_water_20261229.jpg`、`phone_push_warn_20261229.jpg`、`board_confirm_20261229.jpg`。剩余 P0 仅 **true danger 红屏/喊话**；补齐 P1 与真危险镜头后重渲正式终稿、去掉 `hybrid_draft`、跑 `scripts/review_packet.py --strict`。
>
> 口径：手机远程确认仍是规划中；`/control` 只做远程查看/控制/截屏/日志。2026-12-28 远程控制证据：`assets/demo/remote_control_board_20261228.jpg`（真板 640×480 截屏）、`data/remote_control_evidence_20261228.json`、`docs/REMOTE-CONTROL-EVIDENCE-2026-12-28.md`；它证明远程查看/控制/安全边界/截屏链路，不替代上述真拍镜头。

## 重渲命令

```bash
# 32 拍成片（当前主流程；TTS 服务 ~/code/ttsserv/ttsserv.sh status 先确认）
/opt/homebrew/bin/python3 scripts/build_showcase_film_microbeats.py

# 旧 170s 动画草稿重渲（历史存档）
/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/make_demo_animatic.py
```

- 严格口径：手机远程确认标「规划中」；真机内置麦声学打断不写成已通过；只拍已验证的 QA USB 近端路径或顺序多轮。
- 真实素材来源与隐私排除见 `docs/LIVE-MEDIA-INGEST-2026-12-28.md`、`docs/DESKTOP-MEDIA-INGEST-2026-12-27.md`、`docs/SHOWCASE-VIDEO-2026-12-28.md`。
