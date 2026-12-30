# 灶灵 ZaoLing · 视频与素材缺口审计（需你提供什么）

> 日期：2026-12-27（**2026-12-30 更新**：`08_a.mp4` 已供并处理为 9.93s / 1080p 证据链镜头 `video/shots/08_a.mp4`，待重渲接入 s10a；已接入 `02.mp4` / `04a_alert_board.mp4` / `04b_phone_push.mp4` / `05.mp4` / `03.mp4` / `07c_suspend_resume.mp4`，当前成片 `video/zaoling_showcase_hybrid_draft_20261228.mp4` 175.9s / 32 拍）｜ 对应分镜：`docs/DEMO-SCRIPT.md`、`docs/SHOWCASE-VIDEO-2026-12-28.md`
> 结论先说：**架构一页图不用你提供**——我已从 `docs/MODEL-CONTRIBUTION.md` + `docs/LOCAL-MODEL.md` 生成 `assets/demo/architecture_one_pager.png`，并插入 **08 后半段（10s）**；你只需要补下面表中带有具体文件名的真拍镜头/真实截图 + W2 真实厨房动态帧集。

## 0. 一页看懂（最小动作集）

| 层级 | 要你做什么 | 数量 | 预计耗时 | 现金成本 | 解锁的评审项 |
|---|---|---|---|---|---|
| **P0 必拍** | 真板动态：`01.mp4`（已供）、`02.mp4`（已供）、`04a_alert_board / 04b_phone_push / 05`（已供 warn 级真拍）、true danger 红屏/喊话 `04a_danger_board.mp4`（仍缺） | 剩 1 段（true danger） | 0.5–1h 拍摄 + 0.5h 整理 | ≈0 | **F5 真板实拍成片** + W4 传播力 |
| **P1 强烈建议** | `06_usb_barge.mp4`；手动多图合并真板录屏（`08_a.mp4` 已供并处理，待接入 s10a；`03.mp4` 与 `07c_suspend_resume.mp4` 已供并接入） | 剩 2 段 | 1–2h 拍摄 | ≈0 | W1/W3/W4/W5：边做边问、动作验证与事件链 |
| **P1 数据（W2）** | 真实厨房 6 场景 × ≥10 帧，带标签清单（≥60 张） | ≥60 帧 + 1 份 CSV/JSON | 4–8h（含厨房时段） | ≈0 | **W2 最高性价比升级**：真实动态 unknown 率/预筛跳过率 |
| **P2 可选** | `07d_phone_capture.mp4`、`09.mp4`、新界面备用截图 | 2 段 + 若干图 | 0.5–1h | ≈0 | 传播细节 / 答辩补充；不做也不卡投稿 |
| **无需你提供** | 架构一页图 + 全部分镜卡/草稿重渲 | 已生成 | 0 | 0 | 08 架构段、SHOTLIST、草稿 |

> 拍摄顺序建议：下一步只剩 **true danger 红屏/喊话** 这一项 P0；补齐后重渲正式终稿并去掉 `hybrid_draft`。P1 的 `06_usb_barge` 与手动多图合并可随后补；`08_a.mp4` 素材已供并处理完成，重渲时接入 s10a。W2 与 W6 仍独立待做。

## 1. 现状盘点（2026-12-27 审计时）

| 类别 | 现状 | 说明 |
|---|---|---|
| `video/shots/` 真拍替换文件 | **7 个真实素材镜头 + 1 份 README**（2026-12-29 更新） | `01.mp4`、`07.mp4`、`09.mp4`（12-27 历史）+ `02.mp4`（真板巡检屏，已接入 s03a–c）+ `04a_alert_board.mp4` / `04b_phone_push.mp4` / `05.mp4`（同源真拍：警告（中）水渍→真飞书推送→设备旁确认在场 90s 内有效，已接入 s05a–c）+ `03.mp4`（真板语音模式：小灵唤醒→今天厨房怎么样→今天家里一切正常/灶台电线乱；最近话题食材 16 样，已接入 s05d）；**仍缺 true danger 红屏/喊话 `04a_danger_board.mp4`**；整体仍是 DRAFT（`hybrid_draft`），不冒充 F5 终稿 |
| 自动分镜卡 | `video/slides/01.png` … `09.png` + `08_architecture.png` | 由 `scripts/make_demo_animatic.py` 生成；明确标注 ANIMATIC DRAFT |
| 真实界面/管理台截图 | `assets/demo/` 6 张旧截图 | `audit_records.png`、`board_patrol_ui.png`、`console_home.png`、`notify_feishu.png`、`recipe_detail_modal.png`、`capture_mobile.png`；分辨率/时间不一，仅作兜底 |
| 架构一页图 | **已生成**：`assets/demo/architecture_one_pager.png`（1920×1080） | 来源：`docs/MODEL-CONTRIBUTION.md` + `docs/LOCAL-MODEL.md`；脚本：`scripts/make_architecture_onepager.py`；内容：板端边缘小模型 / 本地 MiniCPM（可选 LAN）/ 云端 MAP 默认 / 断网兜底 + 447MB 边界 |
| 08 分段 | 前 8s 管理台事件链 + 动作验证；后 10s 架构一页图 | 08 总时长仍 18s；支持 `08_a.mp4` 只替换前 8s，或 `08.mp4` 整段 18s 替换 |
| 草稿规格 | **v3** 170.05s / 1920×1080 / 24fps / 合成配音（01/07/09 已替换真实素材） | 重渲命令：`/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/make_demo_animatic.py`；`storyboard_contact_sheet.png` 按最终 MP4 中点抽帧 |
| 原声真实素材预剪 | **66.22s DRAFT**：`video/zaoling_real_footage_preview_draft_20261227.mp4` | 原声来自 `~/Desktop` 的 d7cb/weixin 原片 + 真实管理台截图；字幕为听写整理；**不含安全告警/确认/语音镜头，非投稿终稿**；脚本 `scripts/build_real_footage_preview.py` |
| 本轮新增真实派生图 | 7 张（`assets/demo/*20261227.png`） | 3 张管理台裁剪（核对食材/推荐/第7-8步 unknown）+ 4 张手机 `/capture`、`/control` 真实页；来源与裁剪见 `docs/DESKTOP-MEDIA-INGEST-2026-12-27.md` |

## 2. 分镜镜头审计表（按编号 → 文件名）

**规格统一要求**：横屏 16:9，优先 1920×1080（4K 也可以，脚本会自动缩放裁切到 1920×1080）；帧率 24/30fps 均可；**镜头时长 ≥ 表中时长**（脚本按分镜截断/循环补齐，太长会截断，关键动作请放在前 80%）；有环境声/人声更好，没有也可由草稿配音覆盖。文件名必须**完全一致**，放入 `video/shots/`。

| 优先级 | 文件名 | 分镜 / 时长 | 现在用的兜底画面 | 你要拍 / 截什么（具体动作） | 验收口径（怎样算过） |
|---|---|---|---|---|---|
| **P0（部分已供）** | `01.mp4` | 01 · 12s | **已供真实素材版**：厨房全景+真板实拍（12s）；缺「我出门了」away 触发镜头 | 真实厨房台面：松果 CAM 放在台面/支架，640×480 屏显示实时相机；手入镜/侧拍说“我出门了”；屏幕切到 away 状态 | 板子本体 + 屏幕实时画面 + 厨房环境同框；away 触发可见；不要只拍 Mac 屏幕 |
| **P0 ✅** | `02.mp4`（2026-12-29 已补） | s03a–c · 18–33s | 已从静态/流程卡替换为真板巡检屏实拍 15.5s / 1920×1080 / 30fps；裁切放大+去抖+视频/音频降噪 | 20:46:18 → 20:47:10/20:47:33 自动巡检刷新；灶台/水槽/人在场均 `[OK] 未见厨房安全隐患`，本轮无新事件；证据 `data/shot_02_processing_20261229.json` |
| **P0（warn 级已供）** | `04a_alert_board.mp4`（2026-12-29 已补） | s05a · 3.1s | 已替换旧 live 屏 + 条件卡 | 真板巡检屏：离开厨房 + 画面无人 → 警告（中）· 灶台电源表面有水渍，底部 `[!] 灶台：电源表面有水渍（中）`、`[OK] 水槽`、`[OK] 人在场` | **警告（中）warn，不是 danger 红屏/喊话**；已裁切/去抖/降噪；见 `data/shot_04_05_processing_20261229.json` |
| **P0（仍缺 true danger）** | `04a_danger_board.mp4` | 04 前段 · ≥15s | 当前用 warn 级 `04a_alert_board.mp4`（如实标非 danger） | 真实厨房反例：away + 灶台有余温/灶热 + 画面无人 → 真板升级 `danger`：红屏告警 + 语音喊话（可录到声音/扬声器） | 真板 + 真实厨房；danger UI 与语音/告警可辨；**不要为拍摄制造无人看管明火**，可用关火余温/受控演示并如实说明 |
| **P0（已供 warn 级）** | `04b_phone_push.mp4`（2026-12-29 已补） | s05b · 5.6s | 已替换旧静态卡 | 真实 iPhone 飞书「灶灵·巡检告警」：位置厨房 / 隐患电源表面有水渍 / 置信度中 / 现场画面中未见人 / 建议及时擦干 + 现场图；**单向通知** | 正文可读、无手机号/头像/token；不出现手机确认；对应同一 warn 级事件（非 danger）；见处理记录 |
| **P0（已供）** | `05.mp4`（2026-12-29 已补） | s05c · 6.3s | 已替换旧静态卡 | 真板设备旁点「确认在场」→ 状态条「已确认在场（90s 内有效）· 上次巡检 21:13:15」；仍显示警告与离开厨房模式 | 设备旁触屏确认可见；**是触屏，不是语音「我在这里」**；不出现手机远程确认；见处理记录 |
| **P1 ✅** | `03.mp4`（2026-12-29 已补） | s05d · 7.4s | 已替换为真板语音模式实拍 24.0s / 1920×1080，取 16.5–23.9s | 小灵唤醒 → 你问「今天厨房怎么样」→ 灶灵回答「今天家里一切正常，不过灶台电线有点乱，记得收拾一下哦」；最近话题 切到烹饪 · 食材 16 样；裁切 720×440 + 去抖 + 视频/音频降噪 | 是用户先问再回答，不写成无条件主动播报；不证明内置麦声学打断；证据 `data/shot_03_processing_20261229.json` |
| **P1** | `06_usb_barge.mp4` | 06 · ≥15s | 品牌 Logo 分镜卡 | 语音模式顺序多轮问答（问“鸡蛋要煎多久” → 回答 → 再追问）；若拍打断，**只拍 QA USB 近端输入路径**并让字幕/口播注明“近端输入路径” | 屏幕出现“你问/灶灵回答”与连续轮次；**不把内置麦声学打断拍成已通过**；qa 默认 MAP `MiniCPM-o 5.5 Realtime` |
| **P1（已用真实截图/完成态实拍覆盖）** | `07a_pool.mp4` | s06/s07a · 68.4–91.4s | **当前 32 拍已用** 真实管理台食材池/推荐 + 2×2 真实冰箱照片 + 真板完成态实拍；仍需完整板端做菜步骤实拍 | 说“今天吃什么” → 拍台面（或手机补图）→ 食材池确认页（chips/数量可见） | 确认页真实出现；三源入口至少展示板端拍台面；手机补图可另给 `07d` |
| **P1** | `07b_cook.mp4` | s07a · 83.4–91.4s | 真板完成态 clip + 步骤/提醒卡标注 | 推荐两菜 → 选菜 → 分步做菜页 + 语音 + 计时；镜头能看清菜名/步骤 | 菜名、步骤、计时至少两项可读；体现 163 道本地菜谱确定性检索 |
| **P1 已补** | `07c_suspend_resume.mp4` | s07b/s07c · 91.4–107.4s | ✅ **2026-12-29 真板实拍接入**（16.0s 拆 2×8.0s；去抖+裁切+视频/音频降噪，4 段句间 jump-cut） | 做菜中真人说“先停一下” → 顶部“⏸ 挂起 1 项 · 回来继续”+“已挂起玉米炒虾仁 第 1/5 步” → 说“回来继续” → “已恢复挂起任务 · 第 1/5 步 · 计时 10:00” → 计时 9:41 走表 | 挂起徽标与恢复后的步骤/计时可见（10:00→9:41）；**对比 PineType 的关键镜头**；不冒充单次连续无剪辑录像，不证明内置麦声学打断 |
| **P1 ✅ 已供待接入** | `08_a.mp4`（2026-12-30 已供） | s10a · ≥8s（成片内 7.5s） | 已处理为 `video/shots/08_a.mp4`（9.93s / 1920×1080 / 30fps / SHA `ceb6701e…`）；当前 32 拍 s10a 仍是静态记录页 + 哈希链流程卡，重渲时替换 | 源片：live 管理台记录与报告（清理后 1312 条、照片 911/911、哈希链 OK、复核时间 21:27:30）+「恢复挂起任务 · 玉米炒虾仁 #1229」详情 + 原始元数据 JSON `meta.verify` `state_ok`（before/after、task_resume、task_id d3816fe7）；裁切/稳像/校平/降噪 | 哈希链/复核与 `verify state_ok` 字段可读；无敏感信息；见 `data/shot_08a_processing_20261230.json`；不宣称 ack 或 true danger |
| **P2** | `07d_phone_capture.mp4` | 07 可选 · ≥6s | `capture_mobile.png` 缩略 | 手机打开 `/capture` 拍冰箱内腔上传 → 板端“收补图”并入食材池 | 手机页与板端确认同框可证；手机只上传不决策 |
| **P2（已供）** | `09.mp4` | 09 · ≥5s | **已供真实素材版**：真实灶台 B-roll + outro（5s，2026-12-27） | 可补拍更温暖的厨房收束镜头（可选，不强制） | 无隐私泄露；画面不抢台词；不做假字幕 |

### 2.1 备用截图（P2，只在没有视频时补位；不强制）

| 文件名（建议） | 内容 | 用途 | 时间 |
|---|---|---|---|
| `board_task_stack.png` | 真板菜谱页右上角“⏸ 挂起 1 项 · 回来继续”徽标 | 07 备用 / 答辩 | 5min |
| `audit_verify_detail.png` | 审计事件展开 `meta.verify`（ack/state_ok/action_id） | 08 备用 / W1 证据 | 10min |
| `board_danger_ui.png` | 真板 danger 红屏告警（含可读文案） | 04 备用 | 5min |
| `board_ack_safe.png` | 设备旁确认后的 safe 降级屏 | 05 备用 | 5min |
| `board_omni_ui.png` | 真板语音模式“你问 / 灶灵回答 / 操作提示” | 06 备用 | 5min |
| `phone_push.png` | 脱敏后的真实手机推送截图 | 04 备用 | 5min |
| `phone_capture.png` | 手机 `/capture` 页（脱敏） | 07 备用 | 5min |

> 这些截图放到 `assets/demo/` 或 `video/shots/` 均可；如果已有同内容视频，可跳过。

## 3. W2 真实厨房动态帧标签集（最高性价比升级，不是视频镜头）

| 项 | 要求 |
|---|---|
| 目的 | 回答终评 W2：真实厨房动态帧的 **unknown 率**、预筛跳过率、条件边界，替换“历史统计主要来自办公桌”的软肋 |
| 场景（6 类） | ① 空灶 ② 沸腾蒸汽 ③ 明火离人（安全替代见下） ④ 人进出 ⑤ 弱光/逆光 ⑥ 水槽/线缆干扰 |
| 数量 | 每类 **≥10 帧**，合计 **≥60 帧**（建议每类 12 帧，留 2 帧冗余） |
| 采集口径 | 松果 CAM 原机位、默认 qa 配置（MAP `MiniCPM-V-4.7-1B` + 板端预筛）；同一场景连续帧间隔 2–5s；原图 640×480 JPEG；不要裁切/美颜/加水印 |
| 标签清单 | 同目录放 `manifest.csv`（或 `.json`）：`file,scene,expected_risk,expected_targets,note`；`scene` 用上述 6 类；`expected_risk` = `safe/warn/danger/unknown`；`note` 写是否蒸汽/反光/遮挡等 |
| 安全边界 | **不要为拍“明火离人”制造无人看管明火**。可用关火余温、受控小演示（人在安全距离/有人监护并如实注明）或历史真实帧替代；如实标注场景条件，不冒充 |
| 交付与复算 | 放 `video/w2_frames/`（或某网盘链接）；助手跑 `scripts/board_dynamic_eval.py` + 标签评测脚本，输出 `data/board_dynamic_eval_real_kitchen.json`（只含聚合数字/不公开原图）并回填 `docs/EVAL.md`/`docs/METRICS.md` |
| 耗时 / 成本 | 4–8h（含厨房时段）；0 现金 |

> **2026-12-30 设备历史记录审计（续审后）**：板端 327 张 round 照片 + `~/Desktop` 全部图片/视频续审后，候选 **71 帧**（`video/w2_frames/` 本地私有）：明火离人 12 / 人进出 12 / 弱光逆光 12 / 水槽线缆干扰 11 / 空灶 12（补 6 帧）/ 沸腾蒸汽 12（补 12 帧，12-28 19:58–20:24 锅具沸腾起泡，顶视机位未见明显白色蒸汽云，1 帧右上角有人手）。`scripts/w2_kitchen_eval.py` 结构校验 **READY**（`data/board_dynamic_eval_real_kitchen.json`），但严格 W2 采集口径仍不达标：历史巡检间隔中位数 123.1s、混用近景/广角两套机位、蒸汽较弱、未跑预测；`~/Desktop` 素材不是松果 CAM 原图，裁切违规，未纳入。**只能作候选帧池/真实厨房补证，不能宣称严格 W2 标签集**；严格投稿仍需固定机位 6×12=72 帧连续 2–5s 重采并跑预测。详见 `data/w2_device_records_audit_20261230.json`。

## 4. 口径红线（拍摄/剪辑/字幕都必须守）

1. **手机远程确认 = 规划中**：手机只做补图、单向推送、只读回看；不能拍“手机点我在这里确认”。
2. **内置麦声学打断 = 2026-12-27 复测未通过**：统一口径“近端输入路径支持随时打断；内置麦声学打断未通过”；如拍打断只拍 QA USB 近端路径，不夸大。
3. **模型不是 API 套壳**：板端小模型做听/看/时序/兜底；MiniCPM-V 4.7-1B 做视觉判定；MiniCPM-o 5.5 Realtime（qa 云）/ 4.5 GGUF（dev 本地）做实时问答；菜谱 163 道为本地确定性检索，非模型生成。
4. **447MB 板端内存是硬约束**：不写“板上本地跑大模型”；本地 MiniCPM 跑在 Mac mini 局域网（可选），qa 默认 MAP。
5. **危险场景安全第一**：不摆设真实无人看管明火/不伪造火情；安全替代并如实说明。
6. **隐私**：手机号、头像、群名、飞书 ID、家庭成员正脸、门牌/快递信息一律打码；audit 原图不提交公开仓。
7. **草稿不冒充成片**：真拍镜头未齐前，文件名保持 `zaoling_demo_animatic_draft.mp4`；齐后重渲再改名/更新 README、REVIEW-PACKET、SUBMISSION-READINESS。

## 5. 你拍完发我后，我固定做的收口流程

1. 校验文件名/时长/分辨率/是否覆盖关键动作；不合规格先退回或自动兼容；
2. 文件放入 `video/shots/` → 运行 `/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/make_demo_animatic.py` 重渲草稿/候选终稿；
3. 检查 `video/slides/`、`video/storyboard_contact_sheet.png`、`video/SHOTLIST.md`、`video/shots/README.md` 与总时长（≤180s）；
4. 若收到 W2 标签帧：跑动态评测 → 生成可复算 JSON → 更新 `docs/EVAL.md`、`docs/METRICS.md`、`docs/SUBMISSION-READINESS-2026-12-27.md`；
5. 重跑门禁：`claims_lint.py`、`metrics_report.py`、`coverage_report.py`、`review_packet.py`、全量 `pytest -q tests`（需要时）；
6. commit + push `github/main`（代理 `127.0.0.1:7890`），匿名 raw 校验关键文件 HTTP 200。

## 6. 当前仍未完成（截至 2026-12-27 晚，如实保留）

- [x] 2026-12-27 晚 Desktop 素材摄入：`scripts/ingest_desktop_media.py` + `scripts/build_real_footage_preview.py`；产出 3 段真实镜头（01/07/09）、7 张派生图、66.22s 原声预剪 DRAFT、`data/desktop_media_ingest_20261227.json`；详情 `docs/DESKTOP-MEDIA-INGEST-2026-12-27.md`。
- [x] 170s 动画草稿 v3 重渲（170.05s）：01/07/09 已替换为真实素材；`storyboard_contact_sheet.png` 改按最终 MP4 中点抽帧。
- [x] 2026-12-29：`02.mp4` 已接入 s03a–c；`04a_alert_board.mp4` / `04b_phone_push.mp4` / `05.mp4` 已接入 s05a–c（warn 级，不是 danger）；`03.mp4` 已接入 s05d（真板语音模式：小灵唤醒 + 回答 + 最近话题）。
- [ ] F5 真板实拍成片：仍缺 P0 **true danger 板端红屏/喊话 `04a_danger_board.mp4`**；01 的「我出门了」触发镜头可补拍覆盖。当前仍只有 DRAFT（`hybrid_draft`），不冒充终稿。
- [ ] P1：`06_usb_barge.mp4`、`08_a.mp4`、手动巡检真板多图合并；`07a/07b` 已由真实管理台截图 + 真板完成态覆盖，`07c_suspend_resume.mp4` 已补并接入 s07b/s07c，板端全程实拍仍可补。
- [ ] W2 真实厨房 6 场景 × ≥10 帧标签化动态评测：2026-12-30 续审后候选池 71 帧（空灶 12、沸腾蒸汽 12 等），结构校验 READY；但历史连续性/同机位/蒸汽清晰度不达标且预测未跑，仍不能直接当严格 W2 投稿，需固定机位 6×12 帧连续 2–5s 重采。
- [ ] W6 post-fix 24h soak 满时长：当前仅 clean 362s 短测（0 重启，WARN 为省电熄屏后审计静默）；旧 24h FAIL 保留。
- [x] 任务栈真板真人语音验收录屏：`07c_suspend_resume.mp4`（2026-12-29，16.0s）已接入；证据 `data/shot_07c_processing_20261229.json`。
- [ ] 真机内置麦声学打断：2026-12-27 复测未通过；暂不把修复列入投稿硬依赖（可选 1–2d DSP 返工）。
