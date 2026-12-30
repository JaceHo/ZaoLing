# 灶灵 ZaoLing · 投稿缺口/待更新素材总审计（2026-12-30 22:05 CST）

> 对象：`/Users/jace/code/zaoling` 当前工作树（32 拍 / 175.9s 主成片已用匿名化镜头重渲，SHA `7d71999d…`）。
> 结论：**初审 F5 硬缺口只剩 true danger 的手机推送（04b）**；04a 现场板端确实已 `voice_callout` + 用户语音确认（板端 events/audit 可证），但这条微信录像音轨没拾取到喊话电平（70–76s 约 -44dB 底噪），若评审接受“红屏 + 板端 voice_callout/ack 日志 + 语音确认”，04a/05 可直接接；否则补一条近距离响度版。`02`、`03`、`07c`、`08_a` 已闭环；全部已提交材料的人声已变调匿名化、旧 05 手部已模糊。W2 候选帧 71 帧 READY 但严格采集协议不达标；W6 24h soak 仍 FAIL/作废重跑；新省电仅 10.91s 短测。

## 1. 需你提供 / 需更新的素材与验证表

| 优先级 / 方面 | 为什么（硬闸/加分） | 当前实测 | 需要你给什么 | 怎么做（一次拍全） | 我如何验证 / 接入 |
|---|---|---|---|---|---|
| **P0 · `04a_danger_board.mp4`** | F5 硬闸：true danger 红屏 + 喊话 + 状态变化；缺它 strict 不过、成片只能叫 hybrid_draft | 🟡 **现场已喊话+已确认，录像音轨未录清**：`04a_danger_board.mp4`（16.0s / 1080p，源 214730 的 67–83s，SHA `65867efb…`）画面有 danger 红屏与状态变化；板端 `events.jsonl` 21:42:05 `actions=[screen_alert,voice_callout,push]`，`audit.jsonl` 21:42:21 `feedback.cue=danger` / `voice=巡检发现 1 处需要留意：灶台锅具干烧风险`；用户现场确认听到并语音确认（21:42:47 ack `source=voice`）。**但微信录像 70–76s 音轨只有 -44dB 底噪，手机没把喊话拾取进去**；尚未接 s05b | ① 若评审接受“红屏+板端 voice_callout/ack 日志+语音确认”→ 不用补拍，直接接 s05a（配 05_danger_ack）；② 若要成片可听喊话 → 补一条手机贴近板端扬声器、外放音量开大的 ≥15s 实拍 | 先等 04b danger 推送补齐后一起接 s05a/b/c；若需补录：安全触发 danger，手机靠近扬声器录红屏+可听喊话 ≥15s，无字幕水印 | 听音轨/ASR 确认喊话；逐帧看到红屏 danger、状态变化；核对板端 `voice_callout` 与 ack `source=voice`；接入 s05b 后跑 `review_packet.py --strict` |
| **P0 · `04b_phone_push.mp4`（danger 版）** | F5：真实手机单向收到 danger 推送；不能拿 warn 冒充 | ❌ 仍缺 danger 版；现有 `04b_phone_push.mp4` 是 **warn 水渍飞书推送**（8.6s / 1080×1512，SHA `68c78561…`，已人声变调）；无手机号/头像/token，但没有 danger 告警 | ≥8s 另一台手机真实收到 danger 推送；只拍单向通知/飞书消息；遮手机号、token、头像；能读到告警文字 + 现场截图 + 时间；**不拍手机确认** | danger 触发后用另一台手机对准锁屏/飞书通知录 ≥8s；不要点确认；后期只做遮挡和裁切，不伪造通知 | 逐帧核对 `danger` 文字/现场图/时间；无手机号/token/头像；无“手机远程确认已上线”；接入 s05b |
| **P0 · `05.mp4`（danger 版）** | F5：true danger 状态下人在设备旁说「我在这里」或触屏 → 降级 safe；warn 确认不算闭环 | 🟡 **部分**：新候选 `05_danger_ack.mp4`（22.0s / 1080p，源 214730 的 88–110s，SHA `eeeac0fd…`，人声已变调）已覆盖 danger 红屏 → 约 96s 屏框变绿「已确认在场（90s 内有效）」；板端 audit 21:42:47 `source=voice`，before alert=true → after alert=false；尚未接 s05c（等 04b danger 同步） | **不用补拍这条**（除非想同现场重拍）；只需补 04b danger 推送后一起接 s05c；若重拍可顺手一拍到底 | 同一 danger 现场录到降级 ≥15s 后停；导入后裁切/去抖/降噪/人声变调 | 前后帧确认 danger→已确认在场/safe；板端 audit `source=voice` / `ack`；接入 s05c 后 strict |
| **P0 · `02.mp4`** | 巡检全 [OK] 真板动态（首页已闭环） | ✅ **已完成**：15.5s / 1080p / SHA `93da6fa9…`，源自 204856；20:46→20:47 刷新三目标全 [OK]；已裁切+去抖+降噪；音轨是板端合成语音（自动巡检/马上开始巡检），无真人声 | **不需要重拍** | — | 已核：`data/shot_02_processing_20261229.json`；预览 `assets/demo/board_patrol_safe_20261229.jpg` |
| **P1 · `03.mp4`（语音/记忆）** | 终评加分：小灵唤醒 + 有记忆的厨房语音汇报 | ✅ **已完成并匿名化**：24.0s / 1080p / SHA `4fe856fc…`，源自 213245；小灵唤醒→问「今天厨房怎么样」→回答 +「最近话题 食材 16 样」；真人声已变调（1.12x），视频流不变，接入 s05d | **不需要重拍**；若要拿「设备主动语音汇报」加分，才需另拍**无唤醒主动播报**「今天厨房一切正常」 | 可选：真板语音/巡检模式等设备主动播报 ≥10s；否则按“唤醒问答+记忆”口径讲 | 已核：`data/shot_03_processing_20261229.json`；匿名化记录 `data/privacy_anonymization_20261230.json`；预览 `assets/demo/board_voice_memory_20261229.jpg` |
| **P1 · `06_usb_barge.mp4`** | 语音多轮/USB 近端打断证据；当前 s09a–d 4 拍仍 MOTION MIMIC（17.5s / 9.9%） | ❌ 缺；内置麦声学打断 2026-12-27 复测未通过，只能拍 QA USB 近端路径 | ≥15s 真板实拍：QA USB 近端连续多轮问答 + USB 近端打断；屏幕出现「你问 / 灶灵回答」连续轮次；不要拍成内置麦打断 | 接 QA USB 麦，问 2–3 轮并中途用 USB 近端打断；固定拍清屏幕轮次 | 核对屏幕「你问/灶灵回答」、打断前后轮次与音频；标注“QA USB 近端，不是内置麦”；可替换 s09a–c |
| **P1 · `08_a.mp4`** | 证据链动态展示；当前 s10a 仍是静态管理台记录页 + 哈希链流程卡 | ✅ **素材已供并处理**：`video/shots/08_a.mp4`（9.93s / 1920×1080 / 30fps / SHA `ceb6701e…`），手机翻拍管理台；裁切/稳像/校平/降噪后展示 1312 条·照片 911/911·哈希链 OK 概览 + `task_resume` #1229 `state_ok` JSON；音轨静音无真人；尚未重渲接入 s10a | **不需要重拍** | 已有素材；下一步重渲时接入 s10a | 已核：`data/shot_08a_processing_20261230.json`；静帧 `assets/demo/admin_evidence_{overview,verify,after}_20261230.jpg` |
| **P1 · 手动巡检多图合并** | 可选加分：真板手动补拍/多图合并流程 | ❌ 缺真板录屏 | 真板手动巡检/多图合并操作录屏（≥8–10s） | 真板进入手动巡检/补拍页，完成一次多图选择/合并并录屏 | 核对屏幕操作与合并结果；可选，不阻塞 P0 |
| **终评 W2 · 严格 6 场景标签集** | 终评最高性价比：真实厨房 unknown/预筛；结构已补齐但严格采集协议未过 | 🟡 续审后候选 **71 帧**（`video/w2_frames/` 私有）：空灶 12、沸腾蒸汽 12、明火离人 12、人进出 12、弱光逆光 12、水槽线缆 11；结构校验 **READY**；但 `round` 间隔中位 123.1s（327 张仅 1 对 ≤5s）、混用两套机位、沸腾帧仅起泡无明显白色蒸汽云、预测 `NOT_RUN` | 若要严格 W2：固定机位、默认 qa，6 场景各 12 帧、同场景连续帧间隔 2–5s，640×480 JPEG 原图不裁切；或接受把 71 帧作为“候选池/真实厨房补证”并在材料里如实降级说明 | 固定松果 CAM 原机位；每个场景连续开会/巡检/补拍出 12 帧（2–5s 间隔），manifest 写清 steam/反光/遮挡；另跑真板/模型预测 | `scripts/w2_kitchen_eval.py` 校验 READY + 跑 `predictions.jsonl`；人工抽检连续间隔/同机位/原图尺寸；`~/Desktop` 素材已审：无松果 CAM 原图、裁切违规，不纳入 W2 |
| **终评 W6 · 24h post-fix soak** | 终评成熟度；旧结果 FAIL，不能宣称通过 | ❌ 仍 FAIL/作废：12-28 23:13 快照 samples=3639 / 37184s / restarts=1 / stale=2885 / console_failures=4 / mem_min=5.1MB；采样器已修（19 tests） | 无需新素材；需一个无部署、无重启的 24h 窗口让真板稳定跑 | 真板可达后 `board_soak.py` 起 24h（避开部署/省电干扰），结束后拉 JSON | 最终 JSON `verdict=PASS`、duration≥24h、app_restarts=0、stale 可解释、console_failures=0；旧 FAIL 留档 |
| **终评 · 新省电量化复测** | 终评：省电效果不能只说 10.91s 短测 | 🟡 仅 10.91s 短测（sleep 预览 0.25fps / CPU 26.78→15.41% / 唤醒 552–616ms）；非 24h、无瓦数 | 无需新素材；需更长时间/默认 30/90s 参数与可复算日志；如要瓦数需接功率计 | 与 W6 同窗口或单独长测，记录唤醒/CPU/内存/功耗 | 复算 JSON；无功率计不写瓦数 |
| **隐私匿名化（全材料）** | 用户要求：所有投稿材料不得出现真人可识别图像/声音 | ✅ 已处理：`03`、`04a_alert_board`、`04b_phone_push`、`05`（底部手部模糊）、`07c`、`04a_danger_board`、`05_danger_ack` 人声统一 pitch 1.12x 变调；旧草稿 `zaoling_real_footage_preview_draft_20261227.mp4` 与旧 `final/` 审计快照音轨也已变调（画面流不变，历史报告 SHA 指匿名化前版本）；主成片已重渲 | 无需你提供；若后续补拍带真人声，自动同流程处理 | 原始备份在 `scratch/zaoling-p0-214730/originals_shots` 与 `originals_legacy`；记录 SHA/参数在 `data/privacy_anonymization_20261230.json` | 复核文件 SHA 与 `privacy_anonymization_20261230.json`；听感/ASR 仅能辨认变调后语音；`02/08_a` 无真人 |
| **终稿收口** | 补 P0 后去 `hybrid_draft`，跑 strict | ⚠️ 已用匿名化镜头重渲：32 拍 / 175.9s / SHA `7d71999d…`，仍名 `hybrid_draft`；4 拍 s09a–d MOTION MIMIC 17.5s；`review_packet --strict` 仍 FAIL（仅 F5） | 优先补 **04a 可听喊话** 与 **04b danger 推送** 两件；P1 可选 | 我收到后：裁切/去抖/降噪/变调→接入 s05a/b/c（含 05_danger_ack）→重渲→更新 VXO/评审包/final→strict | `review_packet.py --strict` PASS；`hybrid_draft` 改名/删除；全量面板与文档同步 |

## 2. W2 续审结论（2026-12-30 21:26）

- 板端当前 `audit.jsonl` 1312 行，最新 2026-12-30 20:20:07，无新增超过本地快照时间窗的记录；本地只读快照 1388 行（含清理前记录）与 873 张照片，已扫全部 327 张 `round` 照片 + 169 条 cooking/dry-burn 命中。
- 补入：空灶 6 帧（12-28 08:02 / 09:12 / 10:07 / 10:08 / 10:50 / 20:35）；沸腾蒸汽 12 帧（12-28 19:58–20:24 锅具沸腾起泡；顶视机位未见明显白汽；其中 1 帧右上角有人手）。
- `scripts/w2_kitchen_eval.py` 对 71 帧结构校验 `status=READY`（6 场景各≥10、合计≥60、640×480 JPEG、manifest 字段齐全）；输出 `data/board_dynamic_eval_real_kitchen.json`；`predictions.status=NOT_RUN`，所以还没有 6 场景标签精度/unknown 率可宣称。
- `~/Desktop` 8 个视频 + 10 张图片均为真板 UI 录屏/手机 App/管理台截图（204856 已入 02、211826 已入 warn 级 04/05、213245 已入 03、234535 已入 07c、210844 管理台、12-27 221944 手机 App、d7cb/e58 设备展示）；**没有松果 CAM 原机位空灶/沸腾蒸汽 640×480 原图**；裁切手机视频进 W2 会违反“原图 640×480 JPEG、不要裁切”，未纳入。
- 因此：**71 帧可 wire 为候选池/真实厨房补证，不能 wire 成严格 W2 标签集**；严格 W2 仍需固定机位 6×12=72 帧连续 2–5s 重采 + 预测。

## 3. 预览文件

- 视频素材状态预览：`/Users/jace/cowork/scratch/zaoling-w2-device-audit/preview_video_states.jpg`
- W2 空灶 12 + 沸腾 12 预览：`/Users/jace/cowork/scratch/zaoling-w2-device-audit/preview_w2_kongzao_boil.jpg`
- W2 本地私有帧目录：`video/w2_frames/`（gitignore）
- 审计 JSON：`data/w2_device_records_audit_20261230.json`、`data/board_dynamic_eval_real_kitchen.json`
