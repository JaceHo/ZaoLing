# 投稿就绪总表 · 2027-01-01（当前唯一状态真源）

> 目标：MiniCPM 火种计划 S2 · 智能硬件赛道；截止 **2027-01-15**，计划 **2027-01-10 前**提交。
> 结论：**已提交（2027-01-01 19:50 CST）**——终稿视频、项目说明、公开仓库、证据包、门禁已齐并提交问卷；回执截图 `~/cowork/scratch/pinecam-spark/submission_receipt_submitted_20270101.png`（表单显示 Submitted）。W6 24h soak 已按本人决定停止（约 10h20m，未满 24h，不宣称 PASS，初审不阻塞）；W2 严格采集已 READY 但暴露明火离人漏报，如实披露；P1 补充镜头不阻塞。
>
> **2027-01-01 v22 s09d 演示清理 + v21 开头两拍重设计（当前最新）**：用 VXO 审计整支蓝图并重设计前两拍：s01a 5.76s 真实厨房全幅海报钩子（右侧去手机支架实拍 + 左侧超大「多功能厨房 / Agent」+「巡检 · 烹饪 · 语音，三技能助理」+「真实厨房实拍」「电磁炉也能用」），口播「多功能厨房 Agent，巡检、烹饪、语音。三技能助理。」（5.64s）；s01b 5.9s「三样本事，各管一件事」+ 三张真板证据卡（巡检安全屏 / 琥珀核桃仁 / 语音记忆界面；看安全 / 管一餐 / 随时问；卡片细目与口播去重），口播「巡检看安全，烹饪管一餐；语音随时问，问完就回原模式。」（5.69s）；片尾 s12a/s12b 不变，其余 29 拍时间相对 v21c 后移 1.18s（相对 v21d 后移 0.78s）；成片 31 拍 / 179.163s / 4299 帧 / 1080p / 39,717,814B / SHA-256 `9db0d106…` / -14.6 LUFS / -1.9 dBTP；VXO 显式主蓝图 `L_VXO=0.0899`（L_top 0.0653 / L_bottom 0.1138；v20=0.1006）/ healthy / gate PASS / coverage 0.9955。
>
> **2027-01-01 v20 口号刷新（历史基线 v20，已被 v21 取代）**：片头 s01a 4.6s，左标题「多功能厨房 Agent / 巡检 · 烹饪 · 语音助理」+ 副句「安全巡检 · 烹饪教学 · 语音问答」，口播「多功能厨房 Agent，巡检、烹饪、语音助理。」（4.39s，收尾约 0.6s）；片尾 s12a 3.2s，品牌名 +「您的家庭厨房智能助理」，口播「灶灵，您的家庭厨房智能助理。」（3.00s），小字「一块松果 CAM · 电磁炉也能用 · 语音问完自动回原模式」；s01b 4.8s、s12b 4.5s CTA 不变；全片 31 拍 / 176.903s / 4245 帧 / 1920×1080 / 38,307,423B / SHA-256 `1442f0a5edf8feb3209dde61a5fbdf5c1f74621dfbf841fa160a393a25c55a24` / VXO `L_VXO=0.1006`（L_top 0.0868 / L_bottom 0.1145）/ gate PASS / healthy / coverage 0.9955；TTS run `zaoling-microbeats-edge-zf-xiaoxiao-slogan-v20`。

> **2027-01-01 v14 s09a 去掉多余「小灵」语音（历史基线 v14，已被 v15 取代）**：s09a 真板原声里用户问「小灵你好，今天该吃什么了」后，小灵回答开头多重复了一次「小灵」；已从素材 `10_voice_meal_memory.mp4` 的 2.9–4.22s（raw d7cb 约 42.0–43.2s）切掉重复唤醒词，保留用户「小灵你好」与干净回答「今天刚做好…可以去热吃哦」（2.92s 起播），尾部静音保持 7.5s 槽位；总时长 178.403s、其余 31 拍与音频隐私规则未改；成片 178.403s / 38,417,633B / SHA-256 `18073313d9b839a7d256aa9c819a7e5860e332d4a5f31bf2d4cec91fc0ff21b6`；VXO `L_VXO=0.0863` / `gate=PASS` / `coverage=0.9955` / `E1-measured`；记录 `data/showcase_xiaoling_trim_v14_20270101.json`。

> **2027-01-01 v13 s02b 文案按用户口径（历史基线 v13，已被 v14 取代）**：旁白改为「手机拍照补食材；远程运维省电刷新，能随时关闭，五分钟没操作也能自动关闭。」（7.488s，仍在 7.6s 槽位内，总时长 178.403s 不变），画面同步改为「可随时关闭 · 5 分钟没操作也能自动关闭」；其余 31 拍与音频隐私未改；成片 178.403s / 38,409,567B / SHA-256 `fb5cf972c0fadcc49cf9d4829f4498c38e485791fbfa2682990970b759c937c0`；VXO `L_VXO=0.0863` / `gate=PASS` / `coverage=0.9955` / `E1-measured`；记录 `data/showcase_auto_close_wording_v13_20270101.json`。

> **2027-01-01 v12 s02b 自动关闭文案修正（历史基线 v12，已被 v13 取代）**：s02b 旁白把有歧义的「五分钟不用自动关」修正为「五分钟没操作自动关闭」（重录 7.272s，原 7.6s 槽位不变，总时长仍 178.403s），画面同步改为「5 分钟无操作自动关闭 · 可随时手关」；其余 31 拍、画面素材、音频隐私与真声段未改；成片 178.403s / 38,413,369B / SHA-256 `c5ed07f397333a9781b5bf7a08859239a1c7d7499b225fd97e187f43cc6f7b98`；VXO `L_VXO=0.0863` / `gate=PASS` / `coverage=0.9955` / `E1-measured`；记录 `data/showcase_auto_close_wording_v12_20270101.json`。

> **2027-01-01 v11 3 技能分工与全片去重复标签（历史基线 v11，已被 v12 取代）**：s01b 标题改为「3 个技能，各管一件事」、旁白重录为「三个技能，各管一件事。」（2.54s，替换含糊的「巡检、烹饪、语音，都会。」），三张卡保留明确分工（巡检=安全 / 烹饪=一餐 / 语音=对话）；全片去掉左上与右上章节 pill 重复的 kicker pill（s01b 的「3 技能」、s09a 的「语音 · 饮食记忆」等全部去重），s01b 底部 footer 改为素材溯源、不再重复三连句；成片 178.403s / 38,394,562B / SHA-256 `f93dfb9c2fbb95c4bcace004ec54377bf30917caf60c06939d9c3b8129375048`；VXO `L_VXO=0.0863` / `gate=PASS` / `coverage=0.9955` / `E1-measured`；记录 `data/showcase_skills_clarity_v11_20270101.json`。

> **2027-01-01 v10 voice label cleanup（历史基线 v10，已被 v11 取代）**：s09a 饮食记忆拍去掉与右上章节 pill 重复的左上「语音 · 饮食记忆」kicker，并去掉与底部 provenance 重复的「真板原声：用户问吃什么，小灵按饮食记忆回答」副标题；右上 `23/32 · 语音 · 饮食记忆` 与底部完整原声/匿名化说明保留；仅 s09a 文字层变化，成片 178.403s / 38,714,623B / SHA-256 `266bea9915cd53a836b95eeaf4e6259a3a1f3d116c5c16cd178f7543946e9d9a`；记录 `data/showcase_voice_dup_fix_v10_20270101.json`。

> **2027-01-01 v9 ops clarity（历史基线 v9，已被 v10 取代）**：s02b 总览页改为「管理台 · 补食材 / 远程运维」：capture 明示=手机补食材（拍冰箱/橱柜→记进食材本），control 明示=管理台「远程控制」Tab + 手机 /control 同套运维通道；补上省电刷新（关闭仅 5 秒最小心跳，0 截屏 / 0 轮询）、无操作 5 分钟自动关闭、可随时手动关、仅私网可用、点画面即点板端、远程不能确认在场；远程控制图改用管理台远程控制 Tab + 手机 /control 合成说明图 `assets/demo/live_remote_dual_20270101.png`；s01b 3 技能卡改为 巡检=安全（自动巡检/手机补拍）/ 烹饪=一餐（食材池/分步教学）/ 语音=对话（小灵唤醒/带上下文），去掉三张卡重复「同一个 Agent」；厨房主视觉 `assets/demo/kitchen_hero_nostand_20270101.png` 由原帧 AI 修图移除台面手机支架（原 `kitchen_hero_20261227.png` 保留作溯源）；s02b 旁白重录为「手机拍照补食材；远程运维省电刷新，五分钟不用自动关，也能随时手关。」（6.768s），其余 16 条 TTS 与 15 拍真实交互人声内容未改（整体响度归一使语音增益 2.3→2.2 dB）；终稿 178.403s / 38,718,297B / SHA-256 `75d4eb9e…`；记录 `data/showcase_ops_clarity_v9_20270101.json`、`data/kitchen_hero_nostand_20270101.json`。

> **2027-01-01 v8 visual（历史基线）**：s08a/s08b/s08c 营养 UI 卡不再用无实时帧占位的旧真板快照，改为当前 KitchenUI 离屏渲染 `data/board_nutrition_ui_live_20270101.png`（640×480；实时台面格填入 W2 真板相机帧 `video/w2_frames/w2_feiteng_zhengqi_06.jpg`，非空占位；营养数字为预置 1 顿示例数据，标签「板端 UI 渲染 · 营养示例数据」，非真板截图）；仅 s08 画面变化，音频内容与 v7 一致（解码 PCM MD5 `64c149a5c8b58fd86fe5531550b29411`）；v8 终稿 178.403s / 37,923,835B / SHA-256 `41fec12f…`（已被 v9 替代）；记录 `data/board_nutrition_ui_live_20270101.json`、`data/showcase_nutrition_live_ui_v8_20270101.json`。

> **2027-01-01 audio privacy fix v7（audio 现状，沿用至 v11；优先于以下历史正文）**：按用户 00:50 截图定位，真正混入的其他家人聊天声在 s05a 口播源 `10_danger_voice.m4a` 约 2.10–2.72s（raw 222659 约 4.95–5.52s，约 260–294Hz 高基频声，位于「离开厨房模式」与「灶台还热的话」之间）；v7 在 s05a 把 2.10–2.72s 替换为 `05_danger_ack.mp4` 5.20–5.82s 干净环境底噪（0.62s），保留 0–2.10s 与 2.72–3.10s 用户讲解（匿名化 ~1.21×），s05b 不变。v6 误判的 s03a 环境底保持干净底噪 12.0–14.3s（不回滚），s05c「确认在场」两次用户语音仍全部移除（仅保留 danger 红屏→绿框画面 + 干净环境声 5.2–6.7s + 7.0–11.8s）。当前终稿 14 拍真实交互人声（s05a 已去家人声）+ 1 拍真板画面/环境声（s05c）+ 17 拍 Edge-TTS，仅用户语音匿名化 ~1.21×、小灵/板端原声 1.0×，最终混音无家人聊天声、无重复确认人声；记录 `data/audio_privacy_fix_v7_20270101.json`。

## 1. 必交项与状态（P0）

| 项 | 当前状态 | 证据 / 链接 | 备注 |
|---|---|---|---|
| 演示视频（≤3min） | ✅ 已封版 | `video/zaoling_showcase_20261230_final.mp4`（v22：179.163s / 31 拍 / 1080p / 39,717,814B / SHA-256 `9db0d10640a9841a78b716d74569fff5e0ea5ad7e691470a709c2941a8d553bd`；开头两拍：5.76s 真实厨房全幅钩子「多功能厨房 Agent，巡检、烹饪、语音。三技能助理。」+ 5.9s「三样本事，各管一件事」三张真板证据卡「巡检看安全，烹饪管一餐；语音随时问，问完就回原模式。」；片尾「灶灵，您的家庭厨房智能助理。」） | audio v7：16 条 Edge-TTS + 14 拍真实交互人声 + 1 拍真板画面/环境声（s05c），零 TTS 桥接，0 拍 MOTION MIMIC；仅用户语音匿名化 ~1.21×，小灵/板端回答保留原声 1.0×；-14.6 LUFS / -1.9 dBTP；`review_packet.py --strict` PASS |
| 项目说明 | ✅ 当前口径已统一 | `README.md`、`docs/JUDGE-QUICKSTART.md`、`docs/PITCH.md`、`docs/PROJECT.md`、`docs/EVAL.md`、`docs/METRICS.md` | 旧版历史快照（R3 / GAPS）只在文末作为历史保留，不再作为当前入口 |
| 开源仓库（提示词+Skill+配置+日志样本） | ✅ 已公开；main 已同步 | <https://github.com/JaceHo/ZaoLing> | `main` 分支含本轮清理后的文档、`scripts/submission_link_check.py`、`data/w2_steam_compromise_20261231.json` |
| 事件日志与证据链 | ✅ | `kitchen/events.py`；`scripts/golden_path_demo.py`（chain ok, 9 事件）；`docs/REVIEW-PACKET.md` | 动作 ← 判定；断网 unknown → manual_confirm |
| 真机评测与硬数字 | ✅ | `docs/METRICS.md`、`docs/EVAL.md`、`data/map_latency.json`、`data/board_dynamic_eval_real_kitchen_strict_20261231.json`、`data/board_power_retest_default30_90_20261230.json` | 见 §3 诚实边界 |
| 接线/连接/交互说明 | ✅ 本轮新增 | `docs/HARDWARE-WIRING-AND-INTERACTIONS.md` | 电源/支架/相机/触屏/灯/麦/扬声器/网络/手机/远程/云/LAN/推送/证据链全表 + 60 秒自检 |
| 链接与材料连接健康 | ✅ 由脚本复核 | `scripts/submission_link_check.py --online` | 本页改动后重跑；本地 broken=0，公开 URL 200 |
| 投稿问卷 | ✅ 已提交（2027-01-01 19:50 CST） | `docs/SUBMISSION-FORM-ANSWERS-20261231.md`；问卷 <https://modelbest.feishu.cn/share/base/form/shrcnmHMTNWMrPKwNVX6mgv4F2b>；回执 `~/cowork/scratch/pinecam-spark/submission_receipt_submitted_20270101.png` | 表单显示 Submitted；姓名/联系方式、官方传播「同意」、授权书「已阅读并同意」由本人确认提交；终稿视频与 W2 截图已上传 |

## 2. 门禁状态

| 门禁 | 结果 | 说明 |
|---|---|---|
| `scripts/claims_lint.py` | ✅ PASS | 19 个对外文件 / 0 违规（隐私精确口径、禁绝对化、数字一致） |
| `scripts/review_packet.py --strict` | ✅ PASS | tests=2320 / pending=0 / fail=0；F1–F6 与 W1–W6 全绿 |
| `scripts/metrics_report.py` | ✅ 已刷新 | 硬数字真源写入 `data/metrics.json` + `docs/METRICS.md` |
| `pytest tests -q` | ✅ PASS | **2241 passed / 71 skipped**（2027-01-01 实跑）；旧预览草稿 manifest hash 已按音频变调后的当前文件同步；`relation_index` 性能用例单跑通过 |
| `scripts/submission_link_check.py --online` | ✅（提交前重跑） | 本地 Markdown 链接 + GitHub/raw/视频/问卷 URL |
| VXO（技术/结构留档） | ✅ gate=PASS | 对 v22 终稿以显式主蓝图重跑 ingest+loss：`L_VXO=0.0899`（v20=0.1006）、`L_top=0.0653`、`L_bottom=0.1138`、`coverage=0.9955`、gate=PASS/healthy、E1-measured；idea_strength 0.941 / promise_clarity 0.955 / hook_strength 0.883 / pacing_retention 0.845；为讲清「三技能助理」并留出 0.58s 停顿，首拍 5.76s 触发 VXO `hook_too_long` 提醒（无 overlay_too_long / resource_fit 告警），gate=PASS / healthy；`final/`、`attic/` 审计包仅本地保留 |

## 3. 诚实边界（不得在问卷/答辩里越过）

1. **W2 真实厨房严格采集**：6 场景 × 12 帧 = 72 帧 READY；板端 qa VLM `risk_accuracy=0.7083`、`unknown_rate=0`；明火离人 12 帧中 **3 danger / 2 warn / 7 safe**（7 帧漏报）→ 不写成通过。板端俯拍沸腾段无明显白汽（用户确认妥协：用板端沸腾帧，手机侧拍白汽仅作补充、不进 72 帧 strict 集，记录 `data/w2_steam_compromise_20261231.json`）；人进出 07/10 帧头部马赛克；弱光噪点明显。
2. **W6 24h soak**：v2 轮 2027-01-01 07:40:36 CST 起，**18:00:58 CST 按本人决定停止**（service inactive），实际连续 **10h20m / 3641 样本**：single PID、restarts=0、console_failures=0、stale=0、trace_stale=0、MemAvailable min 73.5MB。**未满 24h，不写成 PASS，不阻塞初审**。注意板端 `board_soak_24h_20270101_v2.json` 的 `verdict=PASS` 是脚本只拦 duration<300 的误判，不可引用为 24h 证据；如终评要 24h 长稳需另起完整轮次跑满 ≥86400s。旧 12-31 轮作废证据保留在 `data/board_soak_24h_20261231_final_fail_partial.json` / `incident_2254.json`。
3. **省电**：12-22 基线 7.8s（背光 49.47→24.21→0，唤醒 156/267ms，CPU 32.94→20.03%）；12-30 默认 30/90s 复测 **212.87s / 2 轮**（预览 fps 3.75→1.93→0.27，CPU 34.83→27.45→17.58%，首帧唤醒 563/621ms）；12-28 新相机逻辑 10.91s 短测（非默认参数、非长稳）。**无功率传感器，不报瓦数**；外接 USB 功率计才能测瓦数。
4. **语音打断**：**近端输入路径支持随时打断（QA USB 输入路径 3 轮通过）**；`06_usb_barge.mp4` 为可选补充；s09a–c 为真实原声裁切、s09d 为真实板端语音界面截图 + 自动返回原模式说明，**0 拍 MOTION MIMIC**。
5. **视频剪辑披露**：s03a 用 `02.mp4` 0.75–7.75s 真实语音交互（用户「自动巡检」→ 小灵「好，马上开始巡检」；用户语音已匿名化、小灵原声保留；用户笑声 4.9–5.6s 省略，改用同片 12.0–14.3s 干净环境底补 2.3s（原 7.95–10.25s 含家人聊天声已弃用））；s05c 用户「确认在场」两次语音已从成片移除，仅保留 danger 红屏→绿框环境声；s05d 7.4s 窗口只含板端回答 + 用户致谢，不含更早唤醒/提问；s05a 手机录像未拾取板端喊话；s07b/s07c 为 16.0s 真板挂起/恢复拆 2×8.0s（句间 jump-cut）；仅用户语音匿名化为变调（小灵/板端回答保留原声 1.0×；非 TTS 替身、非数学不可识别）。
6. **能力边界**：单机位单板；窗/门扩展位仅预留；手机远程确认/门磁/地理围栏未上线；营养仅日常粗估（±30%），非医疗建议；安全助手不替代燃气报警器与法定检查。

## 4. P1 可选增强（不阻塞，当前不做/不冒充）

| 项 | 状态 | 处理 |
|---|---|---|
| `09_manual_patrol_merge.mp4`（手动巡检多图合并手机屏） | ✅ 已接入终稿 **s04b** | 无需再单列/上传；口径见 `docs/SUBMISSION-FORM-ANSWERS-20261231.md` 与 `data/showcase_film_20261228.json` s04b |
| `06_usb_barge.mp4`（QA USB 近端打断实拍） | ❌ 素材缺 | 可选补充，不阻塞：s09a–c 已用真实原声裁切，s09d 展示自动返回原模式 |
| `08_a.mp4`（管理台证据链动态） | 🟡 9.93s 静音 1080p，未进主片 | 同理作补充或留档；不进主片不影响 strict |
| 30/90 省电长时 + 瓦数 | 🟡 212.87s 已有；soak 仅连续约 10h20m 已停（未满 24h，不报 24h 掉电结论） | 不宣称 24h 长稳；瓦数需 USB 功率计，不编；如终评要 24h 长稳，另起完整 24h 轮次 |
| 手机远程确认 | 规划中 | 当前确认/解除告警只在设备旁；远程点击被安全边界拦截并写审计 |

## 5. 最终提交步骤（本人）

- [x] 填问卷：姓名、联系方式（微信/飞书/邮箱至少一项）、身份；选传播授权与支持方向；阅读并同意个人信息处理授权书。（2027-01-01 已提交）
- [x] 上传终稿 `video/zaoling_showcase_20261230_final.mp4`；可选附 `assets/demo/w2_strict_20261231_sheet.jpg`（`09_manual_patrol_merge.mp4` 已接入成片 s04b，无需再传）。
- [x] 提交作品链接：`https://github.com/JaceHo/ZaoLing`，第二栏可填 `https://github.com/JaceHo/ZaoLing/blob/main/docs/JUDGE-QUICKSTART.md`。
- [x] 提交后回执截图存 `~/cowork/scratch/pinecam-spark/`；看板 `t_bc46ac5e` 标 submitted。
- [x] soak 已停且未满 24h：按本页口径披露“约 10h20m 连续运行、0 重启/0 管理台失败/0 stale，不宣称 24h PASS”；如决定补 24h 长稳，需另起完整 24h 轮次跑满并回写 `EVAL.md`/`METRICS.md`/本页。

## 6. 历史文档（仅追溯）
`SUBMISSION-READINESS-2026-12-28-R3.md`、`SUBMISSION-GAPS-AUDIT-2026-12-30.md`、`SUBMISSION-READINESS-2026-12-27-R2.md` 等为历史快照，正文中的 `hybrid_draft` / 旧 SHA / `pending=1` 不再代表当前状态。
