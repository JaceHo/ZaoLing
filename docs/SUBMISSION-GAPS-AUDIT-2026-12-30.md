# 灶灵 ZaoLing · 投稿缺口/复审总表（2026-12-30 22:50 CST）

> 对象：`/Users/jace/code/zaoling` 当前工作树。
> 结论：**P0 F5 已闭环，`review_packet.py --strict` PASS（pending=0 / fail=0 / tests=2308）**。
> 终稿：`video/zaoling_showcase_20261230_final.mp4`（32 拍 / 175.875s / 1920×1080 / SHA `ecaf20c8…`）；s05a=`04a_danger_board.mp4`、s05b=`04b_danger_push.mp4`、s05c=`05_danger_ack.mp4`。

## 剩余素材/验证 Re-audit 表（方面 | Why | Current | Need what）

| 方面 | Why | Current | Need what |
|---|---|---|---|
| **P0 · `04a_danger_board.mp4`** | F5 硬闸：true danger 红屏 + 喊话；缺它 strict 不过 | ✅ **已接入终稿**：`04a_danger_board.mp4` 16.0s / 1080p，源 214730 的 67–83s；安全→danger 红屏；板端 `events.jsonl` 21:42:05 `actions=[screen_alert,voice_callout,push]`、`audit.jsonl` 21:42:21 `feedback.cue=danger` / `voice=巡检发现 1 处需要留意：灶台锅具干烧风险`，21:42:47 语音确认；**用户现场确认听到喊话并已确认**。限制：手机录像 70–76s 只有约 -44dB 底噪，喊话未被手机麦克风拾取；成片侧卡注“板端 voice_callout 记录”，不冒充录像可听 | **不用补拍**（按用户确认 + 板端日志口径）；除非终评强制要求录像音轨可听喊话，才补一条近距离响度版 |
| **P0 · `04b_phone_push.mp4`（danger 版）** | F5：真实手机单向收到 danger 推送 | ✅ **已补齐并接入 s05b**：`04b_danger_push.mp4` 8.0s / 1080×1544 / 30fps，源 leftover `222659_518` 40.0–43.85s 慢放 2.078×；可读“灶灵·巡检告警 / 位置：厨房 / 隐患：风险danger：离开厨房期间无人看管，灶台仍热（视觉判断，非实测温度）/ 置信度：高 / 请及时查看。+ 现场图 / 10:19 PM”；手机屏裁切无手、无个人头像、无手机号/token；原解说丢弃为静音轨；只拍单向通知 | **不用补拍** |
| **P0 · `05.mp4`（danger 版）** | F5：true danger 下设备旁语音/触屏确认 → 降级 | ✅ **已接入终稿 s05c**：`05_danger_ack.mp4` 22.0s / 1080p，源 214730 的 88–110s；danger 红屏 → 屏框变绿“已确认在场（90s 内有效）”；板端 audit 21:42:47 `feedback.source=voice`（before alert=true → after alert=false）；人声已变调 1.12×；s05c 取 4.5s 起展示红屏→语音确认→绿框 | **不用补拍** |
| **P0 · `02.mp4`** | 巡检全 [OK] 真板动态 | ✅ 已完成并匿名化：15.5s / 1080p / SHA `93da6fa9…`（以 `data/shot_02_processing_20261229.json` 为准）；源 204856；已接 s03a–c；音轨为板端合成语音，无真人 | **不需要重拍** |
| **P1 · `03.mp4`（小灵唤醒+记忆）** | 终评加分：唤醒 + 有记忆汇报 | ✅ 已完成并匿名化：24.0s / 1080p / SHA `4fe856fc…`；源 213245；小灵唤醒→问「今天厨房怎么样」→回答 +「最近话题 食材 16 样」；人声变调 1.12×；已接 s05d | **不需要重拍**；“设备主动播报「今天厨房一切正常」”仍是可选加分，未拍 |
| **P1 · `06_usb_barge.mp4`** | 语音多轮 / USB 近端打断证据；s09a–d 仍 4 拍 MOTION MIMIC 17.5s | ❌ 仍缺；内置麦打断 12-27 未通过，只能走 QA USB 近端；本轮 4 个 leftover 均不含 USB 近端打断 | ≥15s 真板实拍：接 QA USB 麦，连续 2–3 轮问答并中途 USB 打断，屏幕出现「你问 / 灶灵回答」；标注“QA USB 近端，不是内置麦” |
| **P1 · `08_a.mp4`** | 证据链动态展示；s10a 仍静态管理台+流程卡 | ✅ 素材已处理未接入：`08_a.mp4` 9.93s / 1080p / SHA `ceb6701e…`；手机翻拍管理台，裁切/稳像/降噪，静音无真人；s10a 尚未换 | 可选接入 s10a（需改 layout/时长，不阻塞 strict） |
| **P1 · 手动巡检多图合并** | 可选加分：真板手动补拍/多图合并 | 🟡 **本轮 leftover clip4 已给候选，未接入**：`09_manual_patrol_merge.mp4` 10.0s / 1080p，源 `223344_636` 180–190s；板端警告卡+红条+“手动巡检”按钮；人声变调 1.12×、无手/无人；但源板屏左缘在画面外、非全屏正对；clip4 前段另有手机 App 选 2 张图/上传/提交（含手，未裁） | 若要当投稿加分：用候选接入新 beat（可选）；或补拍一次手机 App 操作 + 板端结果正对全屏 ≥8–10s |
| **终评 W2 · 真实厨房 6 场景** | 终评最高性价比；严格协议需固定机位 | 🟡 **仍 71 帧 READY 但严格不达标**：空灶 12 / 沸腾 12 / 明火离人 12 / 人进出 12 / 弱光 12 / 水槽 11；`prediction NOT_RUN`；问题是 round 间隔中位 123.1s（非连续 2–5s）、混两套机位、沸腾无白色蒸汽云；`~/Desktop` 新 leftovers 全是真板/手机录屏，**不是松果 CAM 640×480 原图**；裁剪视频会违反“原图不裁切”，不能 wire 成严格 W2 | **严格 W2 仍需固定机位重采**：默认 qa，6 类各 12 帧、同场景连续 2–5s、640×480 JPEG 原图 + manifest.csv（写清蒸汽/反光）→ 再跑 `w2_kitchen_eval.py` + predictions；当前 71 帧只能作候选池/补证并如实降级 |
| **终评 W6 · 24h soak** | 成熟度硬证；旧结果 FAIL 作废 | ❌ 仍 FAIL/作废：samples=3639 / 37184s / restarts=1 / stale=2885 / console_failures=4；采样器已修；本轮无新 24h 数据 | 无需素材；真板稳定后跑无部署/无重启 24h，避开省电/部署；终态 JSON verdict=PASS、≥24h、restarts=0、stale 可解释 |
| **终评 · 新省电复测** | 省电不能只写 10.91s 短测 | 🟡 仅 10.91s 短测（CPU 26.78→15.41%，唤醒 552–616ms）；非 24h、无瓦数 | 更长时长/默认参数日志；要瓦数需功率计（无功率计不写瓦数） |
| **隐私匿名化（全材料）** | 所有投稿材料不得出现真人可识别图像/声音 | ✅ 已处理：`03`、`04a_alert_board`、`04b_phone_push`、`05`、`07c`、`04a_danger_board`、`05_danger_ack` 人声 pitch 1.12×；`04b_danger_push` 屏裁无手无头像/静音；`09_manual_patrol_merge` 屏裁+变调；旧草稿与旧 `final/` 快照音轨已变调；终稿已重渲 | 无需提供；后续补拍带真人声按同流程（变调/静音/裁切/遮手） |
| **终稿收口** | 去 `hybrid_draft` 名字并过 strict | ✅ `video/zaoling_showcase_20261230_final.mp4`：32 拍 / 175.875s / 1920×1080 / SHA `ecaf20c8dec11da28dfb8b4f13f8d3fda50f31b1da3e07b620cd8b9a5484e042`；`review_packet.py --strict` → **PASS · tests=2308 · pending=0 · fail=0**；旧 `hybrid_draft` 仅留历史快照 | 无需新素材；可选补 06、手动巡检、W2/W6/省电 |

## 本轮 leftover 处置记录（2026-12-30 22:50）

- `Weixin Videos2026-12-30_222659_518.mp4`（43.9s / 720×1280）→ **04b_danger_push.mp4**：40.0–43.85s 近景手机 danger 飞书消息，crop=720:1030:0:200 + 去抖/降噪/锐化 + 慢放 2.078× 到 8.0s；静音轨；无手、无个人头像、无手机号/token。
- `Weixin Videos2026-12-30_223344_636.mp4`（228.7s / 544×960）→ **09_manual_patrol_merge.mp4**（P1 候选，未接入）：180–190s 板端手动巡检结果，crop=544:520:0:0 + 去抖/降噪/锐化 + 人声变调；无手/无人。
- `316a90cb560730fce2225cfe5d185f91.mp4`：手机显示的是 **warn 水渍**，不是 danger 推送；与已有 04a_alert_board/04b_phone_push 重复，未用于 F5。
- `Weixin Videos2026-12-30_222647_692.mp4`：手机 danger 推送只在 0–2s 可读，随后切到板端且入镜手；时长不足，未用。
- 更早前 `Weixin Videos2026-12-30_214730_293.mp4` → **04a_danger_board.mp4 / 05_danger_ack.mp4**（已接 s05a/s05c）；板端日志证明 21:42:05 `voice_callout` + 21:42:47 语音确认，手机录像未拾取喊话电平。

## W2 续审结论（不变）

- 板端 `audit.jsonl` 1312 行，最新 2026-12-30 20:20:07；本地只读快照 1388 行 / 873 张照片；已扫 327 张 round 照片。
- 71 帧（空灶 12、沸腾 12、明火离人 12、人进出 12、弱光 12、水槽 11）结构校验 READY，但间隔/机位/蒸汽不满足严格采集；`predictions.status=NOT_RUN`。
- 严格 W2 只能固定松果 CAM 原机位重采 6×12=72 帧（连续 2–5s、640×480 JPEG 原图、manifest.csv）并跑预测；当前 71 帧可 wire 为候选池/真实厨房补证，不能 wire 成严格标签集。
