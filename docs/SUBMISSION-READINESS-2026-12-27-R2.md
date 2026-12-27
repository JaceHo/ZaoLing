# 灶灵 ZaoLing · 投稿淘汰阶段复审与全量总表（2026-12-27 R2 · 真素材回填版）

> 对象：`/Users/jace/code/zaoling`（品牌 **灶灵 ZaoLing**；公开仓库 `JaceHo/ZaoLing`；默认分支 `main`）。
> 本文件是早间版 `docs/SUBMISSION-READINESS-2026-12-27.md` 的 **R2 更新**：本轮把 `~/Desktop` 上 2026-12-27 晚新产出的真板/厨房/手机原片与截图，用确定性脚本改写成真实素材镜头、派生图与原声预剪，并重跑全部质量门禁。
> 原则：**写得出证据的才写通过；草稿、未测、未通过如实标注；不拿 DRAFT 冒充终稿**。早间版与 12-23 版作为历史记录保留。

## 0. 结论先行

1. **本轮真实素材已接入（不是“0 个真拍文件”了）**
   - `video/shots/01.mp4`（12.0s，1920×1080，24fps）：真实厨房全景 6s + 灶台上方松果 CAM 真板实拍 6s（`d7cb75f7…mp4` 原片剪辑）。
   - `video/shots/07.mp4`（25.0s）：管理台真实镜像截图 3 拍（核对食材 21:44 / 推荐 3-4 玉米炒虾仁 21:59 / 第 7-8 步 unknown 22:07）+ 真板完成态「琥珀核桃仁，做好了，趁热吃」实拍 6.5s。
   - `video/shots/09.mp4`（5.0s）：真实灶台 B-roll + 品牌收束（`Weixin Videos…mp4`）。
   - 7 张真实派生图：`assets/demo/console_pool_20261227.png`、`console_recommend_20261227.png`、`console_step_unknown_20261227.png`、`phone_capture_20261227.png`、`phone_capture_inbox_20261227.png`、`phone_remote_20261227.png`、`phone_remote_ready_20261227.png`。
   - **原声真实素材预剪（DRAFT）**：`video/zaoling_real_footage_preview_draft_20261227.mp4`，**66.217s** / 1920×1080 / 24fps / 7,804,528 bytes；保留 d7cb / Weixin 现场原声，字幕为听写整理（SenseVoice 复核），标注 DRAFT。
   - **170s 动画候选重渲 v3**：`video/zaoling_demo_animatic_draft.mp4`，**170.046s** / 7,161,505 bytes；01/07/09 已替换为真实素材，其余段仍是分镜卡/真实截图 + 合成配音；`video/storyboard_contact_sheet.png` 改为按最终 MP4 中点抽帧。
   - 新增脚本：`scripts/ingest_desktop_media.py`、`scripts/build_real_footage_preview.py`；新增清单：`data/desktop_media_ingest_20261227.json`；新增记录：`docs/DESKTOP-MEDIA-INGEST-2026-12-27.md`；新增证据测试：`tests/test_desktop_media_evidence.py`。
   - 素材取舍：`d7cb…mp4`、`Weixin Videos…mp4`、4 张手机截图、3 张管理台截图采用；`e58a…mp4` 失焦整段不剪入；22:26/22:27 两张聊天窗口截图排除；**原始 Desktop 文件不入公开仓**。
2. **全量门禁（本轮实测）**
   - `pytest -q tests`：**2198 passed, 71 skipped, 0 failed（206.29s）**（含修复后最终提交树；工作区另有本地未跟踪并发测试文件，不计入本次提交）。
   - `claims_lint.py`：**PASS（19 files, 0 violations）**。
   - `metrics_report.py`：recipes=163 · coverage=82/82 · collected tests=2269（`pytest --collect-only -q tests`，含工作区本地并发测试文件）。
   - 说明：并发会话的巡检提交（`42167a5`/`2a827ac`，已随 `90f487c` 推送到公开仓）曾使 3 项全量回归失败（`test_visual_risk_verify_fires_on_risk_change`、`test_m5_log_write_failure_does_not_abort_patrol`、`test_k2_person_present_true_wins_over_normal_false`）；本轮已在 `kitchen/patrol.py` 修复：干烧/空烧高置信封顶 warn、无人看管/未关类明火不按正常烹饪上下文降级、人在场时 person 目标无隐患不反手降级安全，修后全量 2198 passed / 71 skipped / 0 failed。
   - `coverage_report.py`：ratio=1.0 · underused=0 · demo 20/20。
   - `review_packet.py`：**PASS** · tests=2269 · chain ok(9) · **pending=1**（仍只有真板实拍成片 F5）· fail=0。
3. **唯一能直接踩死初赛的硬闸没有变：F5 真板实拍成片**
   - 已有 3 段真实素材（01/07/09）+ 66s 原声预剪，但 **P0 仍缺**：`02.mp4`（巡检同帧三目标动态）、`04a_danger_board.mp4`（danger 红屏/喊话）、`04b_phone_push.mp4`（真实手机推送脱敏）、`05.mp4`（设备旁「我在这里」确认降级）；`01.mp4` 的「我出门了」away 触发镜头也仍可补拍覆盖。
   - 两份视频文件名都带 `draft`，**不能命名终稿、不能当 F5 完成**；`review_packet.py` 的 `pending=1` 保持不变。
4. **终评拉分项仍未测**
   - W2：真实厨房 6 场景 × ≥10 帧标签化动态评测 + 真实 unknown 率（4–8h，0 现金；当前只有历史 822 轮/45.3h 办公桌为主的数据，不能冒充厨房动态率）。
   - W6：post-fix 24h soak 未跑满（只有 clean 362s 短测 0 重启/0 console 失败；WARN 唯一原因 `stale_audit_samples=3` 是省电熄屏休眠设计，不是挂死；旧 24h FAIL 如实保留）。
   - 内置麦声学打断 2026-12-27 复测未通过（口径不改）；手机远程确认 = 规划中（`/control` 页面 ≠ 手机远程确认）。

## 1. 淘汰阶段复审表（形式审查 → 初审 F1–F6 → 终评 W1–W6 → 获奖/传播）

| 阶段 | 检查项 | 状态 | 证据 / 数字 | 淘汰风险 | 下一步 / 截止 |
|---|---|---|---|---|---|
| 形式审查 | 仓库公开、许可证 | ✅ PASS | `JaceHo/ZaoLing` 公开；MIT；`main` 含本轮提交（推送后匿名 raw 校验结果见最终交付说明） | 低 | 提交前再留一次匿名 raw 200 截图 |
| 形式审查 | 视频 ≤3 分钟 | ⚠️ 草稿满足、终稿缺 | `video/zaoling_demo_animatic_draft.mp4` v3 170.046s；原声预剪 `video/zaoling_real_footage_preview_draft_20261227.mp4` 66.217s；均标 DRAFT | **高：草稿误交会被杀** | 收 P0 镜头（02/04a/04b/05）→ 重渲导出终稿；建议 2027-01-10 前提交（截止 2027-01-15） |
| 形式审查 | 敏感信息 / 口径一致 | ✅ PASS | 无密钥入库；Desktop 原片不入仓；聊天截图排除；管理台裁剪去掉浏览器/Dock/通知；`claims_lint.py` 19 文件 0 违规 | 低 | 每次改文案重跑 `claims_lint.py` |
| 初审 | F1 动作←判定 | ✅ PASS | `kitchen/action_verify.py` 动作验证链接入 `acknowledge_alert` 与任务挂起/恢复；`meta.verify` + SHA-256 哈希链 hash；`golden_path_demo.py` 回放 score→tier→动作；`review_packet` chain ok(9) | 低 | 视频第一幕必须拍「判定→动作」；答辩给 `verify` 证据 |
| 初审 | F2 硬件真参与 | ✅ PASS | `hostkind=board` 证据；`video/shots/01.mp4` 真板硬件、`07.mp4` 真板完成态实拍；真板 5 组内置麦探针 + 部署验证 | 低 | 终稿保留板端实拍画面 |
| 初审 | F3 场景具体可验证 | ✅ PASS | 灶台哨兵 + 灶台私厨双闭环；任务挂起/恢复会话栈；动作验证；原声预剪含真实「问菜→补图→核对→推荐→分步」链路（b1–b6b） | 低 | 视频按黄金链路收束；预剪只证明做饭链路，不含安全告警 |
| 初审 | F4 过程可复现 | ✅ PASS | README 一键；`metrics_report.py` recipes=163 / tests=2269；`coverage_report.py` ratio=1.0 / demo 20/20；`ingest_desktop_media.py` + `build_real_footage_preview.py` + `make_demo_animatic.py` 可复算；manifest 带 sha256/裁剪框/隐私说明 | 低 | 提交前重跑四件套并重新生成 metrics/review |
| 初审 | F5 流程规格 / 成片 | ⚠️ **PARTIAL（硬缺口，已从 0 真拍到 3 段真实素材）** | 已接入 `01/07/09.mp4`（真板实拍+管理台真实截图+真实灶台 B-roll）+ 66.2s 原声预剪 DRAFT；仍缺 `02.mp4`、`04a_danger_board.mp4`、`04b_phone_push.mp4`、`05.mp4`；`review_packet pending=1` | **高：F5 仍可被一票否决** | 你补 4 段 P0 镜头 → 重渲终稿（约 0.5h 机器时间）→ 跑 `review_packet.py --strict` |
| 初审 | F6 真实性与合规 | ✅ PASS | 两份视频每个画面标 DRAFT / 真实素材来源；内置麦未通过 JSON 落盘且口径统一；失焦片不剪入；聊天截图排除；AEC 假打断证据保留；手机远程确认标规划中；Blurry/chat raw 不入仓 | 中 | 终稿保留诚实边界，不把草稿当终稿 |
| 终评 | W1 机制主张 | ✅ 强 | 三层护栏 + 任务挂起/恢复会话栈（LIFO≤4，`task_stack.json` 原子写）+ 动作→验证→哈希链留痕；真实预剪 b5「先核对再推荐」、b3 完成态 | 易被说成普通厨房摄像头 | 首屏固定：「一块板，两个专家」+「离画框 ≠ 离开厨房」；第二幕拍「先等等 / 回来继续」 |
| 终评 | W2 数字与失败路径 | 🟡 中强（真实厨房动态缺） | 板端 MAP p50 1.29s / max 1.62s（3/3）；预筛 58.3–75.0%；历史 822 轮/45.3h unknown 3.53%、预筛 94.3%、动态 5.1%（办公桌为主）；断网→unknown；内置麦 5 组失败 JSON；新增 `07.mp4` 第 7-8 步 unknown 真实管理台截图可作失败路径例证，但不等于评测数字 | 历史场景不是厨房；5.1% 不能当厨房动态率 | **最高性价比升级**：4–8h、0 现金——真实厨房 6 场景×≥10 帧标签化评测（开火/关火/蒸汽/人进出/遮挡/断网），出可复算 JSON + 真实 unknown 率 |
| 终评 | W3 模型相关性 | ✅ 强 | MiniCPM-V 4.7-1B + MiniCPM-o 5.5 Realtime + VoxCPM2 + SenseVoice + YOLO11 Pose 旁证；`docs/MODEL-CONTRIBUTION.md` 逐轮记录；163 道本地菜谱确定性检索；架构一页图已插 08 后半段 | 菜谱检索被误读「不用模型」；内置麦不通过 | 视频明确「模型做看/听/问，确定性工程做菜谱与兜底」；把 AEC 失败当诚实工程证据讲 |
| 终评 | W4 传播价值 | 🟡 中（有真实素材提升） | 170.046s 动画候选 v3（01/07/09 真素材）+ 66.217s 原声真实素材预剪 + 7 张真实管理台/手机图；仍缺真人/真板实拍危险镜头 | 缺真人/真板实拍，传播力仍偏弱 | 补 P0 镜头 + 开头 5 秒真实厨房钩子；另剪 45–60s 故事版（1–2h） |
| 终评 | W5 文档-代码-演示一致 | ✅ 强 | `claims_lint` 19 文件 0 违规；`review_packet` PASS；`REVIEW-PACKET.md`/`METRICS.md` 已按 2269 收集数更新；新增 `DESKTOP-MEDIA-INGEST-2026-12-27.md` 记录来源/裁剪/隐私/SOTA；SHOTLIST 自动检测 01/07/09；巡检干烧/人在场口径有回归测试锁定 | 成片剪辑后忘重跑门禁 | 成片后更新 READINESS/METRICS/REVIEW-PACKET 并跑 `review_packet.py --strict` |
| 终评 | W6 完整度/成熟度 | 🟡 中强（24h 未跑） | 看门狗 kill -9 3.523s；OOM 修复；clean 362s soak 0 重启/0 console 失败；RSS 94.8–118.9MB、MemAvailable 最低 94.2MB；WARN 仅 `stale_audit_samples=3`（熄屏省电设计）；旧 24h FAIL 如实保留；内置麦未通过；手机远程确认未做 | post-fix 24h 未满；内置麦未通过；手机远程确认未做 | 第二优先：过夜挂 24h（0 现金）；今晚可先跑 8h 观察趋势，再补满 24h；用真实日志回答「会不会挂」 |
| 获奖/传播 | 故事化叙事 | 🟡 有上升空间 | 机制 + 真板实拍 01/07/09 + 原声预剪 + 诚实边界齐全；危险/确认/语音镜头仍靠分镜卡 | 目前仍在功能清单层 | 剪「离开厨房→预警→回来继续做饭」45–60s 故事版；答辩讲 OOM→修复→复测、AEC 失败不吹 |

**淘汰阶段一句话结论**：形式、F1/F2/F3/F4/F6 已有硬证据；本轮 3 段真实素材 + 原声预剪 + 动画 v3 把 F5 从「0 真拍」推进到「有真实素材的 PARTIAL」，但 F5 仍是唯一可直接踩死的硬闸（缺 02/04a/04b/05）；W2 真实厨房动态与 W6 24h 长稳是终评拉分项，不是形式淘汰项。

## 2. 全量总表（aspects / status / todos / time-cost / 升级与获奖点）

| 方面 | 状态 | 待办 | 时间 / 成本 | 升级 / 获奖点 |
|---|---|---|---|---|
| 公开 GitHub 仓库 | ✅ 本轮已提交并推 `main`（提交号见 `git log -1`）；推送后匿名 raw 200 复核 | 提交前保留一次可访问截图 | 已完成，0 现金 | F4 过程可复现；评委能直接 clone |
| 质量门禁（claims/metrics/review/pytest） | ✅ claims PASS 19/0；metrics 163 / 82-82 / 2269；coverage ratio 1.0 / demo 20/20；review PASS pending=1；pytest 2198 passed / 71 skipped / 0 failed | 成片后重跑并 `--strict` | 每次 3–5min，0 现金 | W5 文档-代码-数字一致；工程可信度 |
| Desktop 真素材摄入脚本 | ✅ `scripts/ingest_desktop_media.py` → 01/07/09 三段 + 7 派生图 + manifest（sha256/裁剪框/隐私说明/SOTA） | 新镜头到来后重跑；保持 DRAFT 命名 | 已跑通，0 现金 | 把「真素材回填」变成可复算流程，而不是手剪黑盒 |
| 真实素材镜头 `01/07/09.mp4` | ✅ 已接入：01 厨房全景+真板硬件 12s；07 管理台核对/推荐/unknown + 真板完成态 25s；09 真实灶台 B-roll+outro 5s | 01 可补「我出门了」away 触发；07 可补板端全程实拍；09 可选更温暖镜头 | 已完成；补拍 0.5–1h | F5 PARTIAL 提升 + W4 真实感；评委能直接看到真板与真实管理台 |
| 原声真实素材预剪 | ✅ 66.217s DRAFT：b1 回家 / b2 开问 / b3 完成态 / b4 手机补图 / b5 核对→推荐 / b6a 教学 / b6b 分步；保留现场原声 + 听写字幕 | 可作 45–60s 故事版底稿；需补危险/确认/语音镜头后才可当终稿 | 机器 0.5h；0 现金 | W4 传播兜底：原声比 TTS 更有现场感；答辩可放 66s 预剪 |
| 动画候选重渲 v3 | ✅ 170.046s；01/07/09 自动替换真实素材；08 后半仍自动插架构一页图；接触表按最终 MP4 中点抽帧 | 等 P0 镜头替换 02/04a/04b/05 后重渲导出终稿 | 每次 3–5min 机器时间，0 现金 | W4/W5：分镜结构完整，随时可升级为终稿 |
| 任务挂起 / 恢复会话栈 | ✅ 内核 + 板端部署；LIFO≤4、`task_stack.json` 原子写、菜谱页徽标；裸「暂停」与计时冲突已修 | 真板真人语音走一遍「先等等 / 回来继续 / 刚才做到第几步」并录屏（`07c_suspend_resume.mp4`） | 0.5–1h，0 现金 | 对 PineType 的差异化：长任务可中断、可恢复、可查询，不丢上下文 |
| 动作验证链 | ✅ `VerifiedActionRunner` + `verify_state`；ack/state_ok/failed/unverified；写 `meta.verify` + 审计 hash；接入 ack 与挂起/恢复 | 视频中给「动作→验证→留痕 hash」特写镜头（`08_a.mp4`） | 录镜头 0.5h，0 现金 | W1 机制主张 + W5 留痕一致：不只说“做了”，还说“怎么证明做了” |
| 内置麦声学打断 | ✅ 已复测，结论 **未通过**；`data/board_barge_builtin_retest_2026-12-27.json` 5 组失败 JSON；口径统一「近端输入路径支持随时打断；内置麦声学打断未通过（2026-12-27 复测）」 | 不再作为通过项宣传；真板镜头只拍 QA USB 近端打断；DSP 返工可选 | 录镜头 0.5h；DSP 返工 1–2d（可选） | 诚实边界 = F6 加分；答辩可用「发现 AEC 抑制不足→不吹→保留失败数据」 |
| 真板实拍成片（F5） | ⚠️ PARTIAL 硬缺口：3 段真实素材已入 v3 + 66s 预剪；`review_packet pending=1` | 等 `02.mp4`、`04a_danger_board.mp4`、`04b_phone_push.mp4`、`05.mp4`（P0）→ 重渲终稿；可选补 `01` away 触发 | 你拍 1–2h；我重渲 0.5h；0 现金 | 唯一直接过初审的硬门；先补 4 段即可先出可交片 |
| 真实厨房动态评测（W2） | 🟡 未测：历史 822 轮/45.3h 以办公桌为主；unknown 3.53% 不能当厨房动态率；新增 `07.mp4` unknown 截图为真实失败路径例证（非评测数字） | 6 场景 × ≥10 帧标签化：开火/关火/蒸汽/人进出/遮挡/断网；落盘可复算 JSON + 真实 unknown 率 | 4–8h，0 现金 | W2 最高性价比：直接回答“真实厨房到底认不认得出” |
| post-fix 24h 长稳（W6） | 🟡 未跑：clean 362s soak 0 重启 / 0 console 失败 / RSS≤118.9MB / mem≥94.2MB；Verdict WARN 仅 `stale_audit_samples=3`（熄屏休眠设计）；旧 12–23 24h FAIL 保留 | 板端跑 `board_soak.py --duration 86400` 过夜/全天；先 8h 预跑再续满 24h；跑完拉回 JSON | 24h 挂机（先 8h 预跑），0 现金 | W6 第二优先：用真实日志回答“会不会挂”，顺带讲清「发现 OOM→修复→复测」 |
| 手机远程确认 | ⚠️ 规划中（未做） | 不投入本轮；文档继续标规划中；`/control` 页面只说明远程控制，不能写成已实现确认 | 0（本轮不做） | 保持 F6 合规，不虚报 |
| 视频/照片证据材料 | ✅ 真板截图、管理台/手机新派生图 7 张、soak/看门狗 JSON、内置麦 5 组 JSON、历史 FAIL 证据、manifest | 补 P0 真拍镜头 + W2 动态评测 JSON + 24h JSON | 见上 | 评委能复核；失败证据也是可信度资产 |
| 架构一页图 / 08 段 | ✅ `assets/demo/architecture_one_pager.png` 由 `docs/MODEL-CONTRIBUTION.md` + `docs/LOCAL-MODEL.md` 自动生成并插入 08 后半 10s（无需用户提供） | 08_a 真拍证据镜头可替换前 8s，保留架构 10s | 已完成，0 现金 | W3 模型相关性可视化：三层混合架构一屏可读 |
| 获奖/传播故事 | 🟡 有素材缺成片 | 剪 45–60s 故事版（先用原声预剪 b1–b6b）+ 170s 完整版；答辩备「OOM 修复」「AEC 失败不吹」两页 | 1–2h 剪辑，0 现金 | 从“能过初审”抬到“拿主奖/社区传播” |

## 3. 材料 / 脚本 / 文档 / 代码库总览（打印版索引）

| 类别 | 关键文件 | 作用 / 状态 |
|---|---|---|
| 本次 R2 复审文档 | `docs/SUBMISSION-READINESS-2026-12-27-R2.md` | 本文件：淘汰阶段复审 + 全量总表 + 索引 + 需你提供清单 |
| 早间复审 / 历史快照 | `docs/SUBMISSION-READINESS-2026-12-27.md`、`docs/SUBMISSION-READINESS-2026-12-23.md` | 保留历史状态，不覆盖；R2 为最新 |
| 真实素材摄入记录 | `docs/DESKTOP-MEDIA-INGEST-2026-12-27.md`、`data/desktop_media_ingest_20261227.json` | 原始→派生映射、裁剪框、sha256、隐私排除、SOTA 选型、预剪分镜表、限制 |
| 素材缺口审计 | `docs/VIDEO-SHOT-PROVIDE-AUDIT-2026-12-27.md`、`video/SHOTLIST.md`、`video/shots/README.md` | 已更新 01/07/09 已供、P0 仍缺 02/04a/04b/05；SHOTLIST 自动检测覆盖 |
| 评审证据包 / 指标 | `docs/REVIEW-PACKET.md`、`docs/METRICS.md`、`data/metrics.json` | 自动生成真源；review PASS tests=2269 chain ok(9) pending=1；metrics recipes=163 coverage=82/82 |
| 核心对外文档 | `README.md`、`docs/PITCH.md`、`docs/EVAL.md`、`docs/ENVIRONMENTS.md`、`docs/USE-CASE-MATRIX.md`、`docs/THREE-MODES.md`、`docs/DEMO-SCRIPT.md`、`docs/HARNESS-MEMORY.md`、`docs/README-SOTA-AUDIT-2026-12-26.md` | 投稿/路演/演示/环境/三模式/Harness 与记忆口径全套 |
| 视频产物 | `video/zaoling_demo_animatic_draft.mp4`（v3 170.046s）、`video/zaoling_real_footage_preview_draft_20261227.mp4`（66.217s）、`video/shots/01.mp4`、`07.mp4`、`09.mp4`、`video/storyboard_contact_sheet.png`、`video/slides/01..09.png`、`08_architecture.png` | 两份均 DRAFT；接触表按最终 MP4 中点抽帧 |
| 真实派生图 | `assets/demo/architecture_one_pager.png` + `console_pool_20261227.png`、`console_recommend_20261227.png`、`console_step_unknown_20261227.png`、`phone_capture_20261227.png`、`phone_capture_inbox_20261227.png`、`phone_remote_20261227.png`、`phone_remote_ready_20261227.png` + 旧 6 张 | 管理台 3 张已裁掉浏览器/Dock/通知；手机 4 张无手机号/联系人；原始 Desktop 不入仓 |
| 本轮新增/修改脚本 | `scripts/ingest_desktop_media.py`、`scripts/build_real_footage_preview.py`、`scripts/make_demo_animatic.py`（自动检测覆盖 + 最终 MP4 抽帧接触表） | 可复算入口；`make_architecture_onepager.py` 保持不变可重生成架构图 |
| 质量门禁脚本 | `scripts/claims_lint.py`、`scripts/metrics_report.py`、`scripts/coverage_report.py`、`scripts/review_packet.py`、`scripts/golden_path_demo.py` | 本轮均实跑；注意需用带 PyYAML/Pillow 的 `/opt/homebrew/opt/python@3.12/bin/python3.12` |
| 真板/评测脚本 | `scripts/board_barge_probe.py`、`board_soak.py`、`board_dynamic_eval.py`、`board_watchdog.py`、`board_run.py`、`deploy_zaoling.sh`、`fetch_recipes.py` | 内置麦复测、长稳、动态评测、看门狗、部署、菜谱抓取 |
| 关键证据数据 | `data/desktop_media_ingest_20261227.json`、`data/board_barge_builtin_retest_2026-12-27.json`、`data/board_soak_postfix_20261227.json`、`data/board_dynamic_eval.json`、`data/board_watchdog_restart_test.json`、`data/board_soak_24h.json`（历史 FAIL） | 新摄入证据 + 真实失败/长稳证据；旧 FAIL 不删 |
| 代码库：本轮相关 | `kitchen/task_stack.py`、`kitchen/action_verify.py`、`tests/test_task_stack.py`、`tests/test_action_verify.py`、`tests/test_desktop_media_evidence.py` | 任务挂起恢复栈、动作验证链、Desktop 素材证据一致性（6 项） |
| 代码库：核心 | `kitchen/board_ui.py`、`kitchen/agent_harness.py`、`kitchen/experience_memory.py`、`kitchen/relation_index.py`、`kitchen/omni_realtime.py`、`kitchen/patrol.py`、`kitchen/vision.py`、`kitchen/state.py`、`kitchen/prefilter.py`、`kitchen/events.py`、`kitchen/console.py`、`kitchen/photo_inbox.py`、`kitchen/nutrition.py`、`kitchen/nutrition_data.py`、`kitchen/diet_memory.py`、`kitchen/diet_dialogue.py` | 640×480 板端 UI / Harness 记忆 / 实时语音 / 巡检 / 视觉 / 状态机 / 审计 / 管理台 / 营养记忆 |

## 4. 还需要你拍 / 提供的素材（当前最小集）

| 优先级 | 文件名 / 内容 | 分镜 / 时长 | 验收口径 | 预计耗时 / 成本 |
|---|---|---|---|---|
| **P0** | `02.mp4` 真板巡检同帧三目标动态 | 02 · 25s | 1080p 下屏幕可读；灶台/水槽/人在场三目标判定卡真实出现；unknown 允许，不伪造 safe | 拍摄 0.5–1h / 0 现金 |
| **P0** | `04a_danger_board.mp4` 真板 danger 红屏/语音喊话 | 04 前段 · ≥15s | 真板+真实厨房；danger 红屏与喊话可辨；**不制造无人看管明火**，用关火余温/受控演示并如实说明 | 0.5–1h / 0 现金 |
| **P0** | `04b_phone_push.mp4` 真实手机飞书 danger 推送 | 04 后段 · ≥8s | 推送正文可读、时间与事件对得上；手机号/头像/群名/飞书 ID 打码；只拍单向推送，不出现「手机点我在这里确认」假入口 | 0.3–0.5h / 0 现金 |
| **P0** | `05.mp4` 设备旁说「我在这里」→ 降级 safe | 05 · ≥15s | 必须设备旁语音/触屏；屏幕从 danger/warn 降级 safe 可见；不口播手机远程确认 | 0.5–1h / 0 现金 |
| P0 可选覆盖 | `01.mp4` 补「我出门了」away 触发 | 01 · 12s | 板子本体 + 屏幕实时画面 + 厨房同框；away 触发可见 | 0.3–0.5h / 0 现金 |
| P1 | `03.mp4` 真板主动语音汇报 | 03 · 12s | 语音可辨；板端/管理台状态一致 | 0.3–0.5h / 0 现金 |
| P1 | `06_usb_barge.mp4` 语音顺序多轮 / QA USB 近端打断 | 06 · 20s | 屏幕出现「你问/灶灵回答」连续轮次；**只拍 QA USB 近端路径，不把内置麦声学打断拍成已通过** | 0.5–1h / 0 现金 |
| P1 | `07c_suspend_resume.mp4` 做菜中「先等等」挂起→「回来继续」恢复 | 07 后段 · ≥10s | 挂起徽标与恢复后的步骤/计时可见；不要用裸「暂停」（那是计时暂停） | 0.5–1h / 0 现金 |
| P1 | `08_a.mp4` 手机 `/capture` 或管理台事件/动作验证详情 | 08 前段 · ≥8s | 哈希链/复核结果可读；`meta.verify`/action_id 可见；后 10s 架构图自动保留 | 0.3–0.5h / 0 现金 |
| **W2 数据** | 真实厨房 6 场景 × ≥10 帧标签化帧集 | 4–8h / 0 现金 | ≥60 帧 640×480 + `manifest.csv`；6 场景（开火/关火/蒸汽/人进出/遮挡/断网）；不制造无人看管明火；跑 `board_dynamic_eval.py` 出可复算 JSON | 4–8h / 0 现金 |
| W6 挂机 | post-fix 24h soak（板端跑，无需你拍） | 24h（可先 8h 过夜） | `board_soak.py --duration 86400`；拉回 JSON；注意熄屏休眠 `stale_audit` 说明 | 挂机时间 / 0 现金 |

> 说明：`e58a…mp4` 失焦、22:26/22:27 聊天截图已判定不采用；不用再补类似素材。架构一页图已自动生成，无需你提供。

## 5. SOTA 选型与 `Skill used`

- **Skill used: `sota`**（双轨选技能）+ **`video-promo`（本地已读全）** + 在线 **`ffmpeg-cli`** 参考。
- 本地 `video-promo`：音频优先、前 3 秒钩子、文字全部后期叠加、真实镜头/静帧、真相比夸张、降级不崩；它偏 6–60s promo 管道，不直接替代 170s 长片拼接，本轮取其原则并沿用既有确定性 Pillow/ffmpeg 管道。
- 在线 `npx skills`：`heygen-com/hyperframes`（React 渲染偏重，不适合）、`melvynx/video-agent-skills@short-editing`（Snyk Fail / Socket Warn，安全不通过被否）、`henkisdabro/wookstar-claude-plugins@ffmpeg-cli`（三项安全 Pass，仅参考 ffmpeg 滤镜/叠加/合成实践，未安装）。
- 最终结论：不引入新依赖，用现有 `ingest_desktop_media.py` + `build_real_footage_preview.py` + `make_demo_animatic.py` 完成真实素材摄入、原声预剪与 v3 重渲。

## 6. 可复算命令

```bash
cd /Users/jace/code/zaoling
/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/ingest_desktop_media.py
/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/build_real_footage_preview.py
/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/make_demo_animatic.py
/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/claims_lint.py
/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/metrics_report.py
/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/coverage_report.py
/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/review_packet.py
/opt/homebrew/bin/pytest -q tests/test_desktop_media_evidence.py
```

## 7. 对 PineType 的补强点（一句话）

PineType 强在「全双工插话 + USB HID 键鼠通用 Computer Use」；灶灵不转通用键鼠，用 **垂直厨房场景（真板实拍 + 真实管理台/手机页 + 原声做饭链路）+ 任务挂起/恢复会话栈 + 动作→验证→哈希链留痕 + 离线/失败路径诚实边界** 做差异化；当前短板仍是 P0 镜头成片、真实厨房动态数字与 24h 长稳，而不是功能数量。