# 投稿材料与提交清单（2027-01-01 当前版）

> 赛事：MiniCPM 火种计划 S2 · 智能硬件赛道（截止 **2027-01-15**；目标 2027-01-10 前提交）。
> 作品：**灶灵 ZaoLing —— 多功能厨房 Agent，巡检、烹饪、语音助理；您的家庭厨房智能助理**（巡检・灶台哨兵 / 烹饪・灶台私厨 / 语音・自由问答）。
> 当前状态：**本地 P0 材料已齐、终稿已封版、公开仓库已推送；投稿问卷尚未提交**（个人姓名/联系方式、授权书与官方传播选项必须本人填写）。当前总表见 [`SUBMISSION-READINESS-2027-01-01.md`](SUBMISSION-READINESS-2027-01-01.md)。
>
> **2027-01-01 v22 s09d 演示清理 + v21 开头两拍重设计（当前最新）**：用 VXO 审计整支蓝图并重设计前两拍：s01a 5.76s 真实厨房全幅海报钩子（右侧去手机支架实拍 + 左侧超大「多功能厨房 / Agent」+「巡检 · 烹饪 · 语音，三技能助理」+「真实厨房实拍」「电磁炉也能用」），口播「多功能厨房 Agent，巡检、烹饪、语音。三技能助理。」（5.64s）；s01b 5.9s「三样本事，各管一件事」+ 三张真板证据卡（巡检安全屏 / 琥珀核桃仁 / 语音记忆界面；看安全 / 管一餐 / 随时问；卡片细目与口播去重），口播「巡检看安全，烹饪管一餐；语音随时问，问完就回原模式。」（5.69s）；片尾 s12a/s12b 不变，其余 29 拍时间相对 v21c 后移 1.18s（相对 v21d 后移 0.78s）；成片 31 拍 / 179.163s / 4299 帧 / 1080p / 39,717,814B / SHA-256 `9db0d106…` / -14.6 LUFS / -1.9 dBTP；VXO 显式主蓝图 `L_VXO=0.0899`（L_top 0.0653 / L_bottom 0.1138；v20=0.1006）/ healthy / gate PASS / coverage 0.9955。
>
> **2027-01-01 v20 口号刷新（历史基线 v20，已被 v21 取代）**：片头 s01a 4.6s，左标题「多功能厨房 Agent / 巡检 · 烹饪 · 语音助理」+ 副句「安全巡检 · 烹饪教学 · 语音问答」，口播「多功能厨房 Agent，巡检、烹饪、语音助理。」（4.39s，收尾约 0.6s）；片尾 s12a 3.2s，品牌名 +「您的家庭厨房智能助理」，口播「灶灵，您的家庭厨房智能助理。」（3.00s），小字「一块松果 CAM · 电磁炉也能用 · 语音问完自动回原模式」；s01b 4.8s、s12b 4.5s CTA 不变；全片 31 拍 / 176.903s / 4245 帧 / 1920×1080 / 38,307,423B / SHA-256 `1442f0a5edf8feb3209dde61a5fbdf5c1f74621dfbf841fa160a393a25c55a24` / VXO `L_VXO=0.1006`（L_top 0.0868 / L_bottom 0.1145）/ gate PASS / healthy / coverage 0.9955；TTS run `zaoling-microbeats-edge-zf-xiaoxiao-slogan-v20`。
>
> **2027-01-01 audio privacy fix v7（历史基线，声音隐私口径沿用至 v16）**：按用户 00:50 截图定位，真正混入的其他家人聊天声在 s05a 口播源 `10_danger_voice.m4a` 约 2.10–2.72s（raw 222659 约 4.95–5.52s，约 260–294Hz 高基频声，位于「离开厨房模式」与「灶台还热的话」之间）；v7 在 s05a 把 2.10–2.72s 替换为 `05_danger_ack.mp4` 5.20–5.82s 干净环境底噪（0.62s），保留 0–2.10s 与 2.72–3.10s 用户讲解（匿名化 ~1.21×），s05b 不变。v6 误判的 s03a 环境底保持干净底噪 12.0–14.3s（不回滚），s05c「确认在场」两次用户语音仍全部移除（仅保留 danger 红屏→绿框画面 + 干净环境声 5.2–6.7s + 7.0–11.8s）。当前终稿 14 拍真实交互人声（s05a 已去家人声）+ 1 拍真板画面/环境声（s05c）+ 16 拍 Edge-TTS，仅用户语音匿名化 ~1.21×、小灵/板端原声 1.0×，最终混音无家人聊天声、无重复确认人声；记录 `data/audio_privacy_fix_v7_20270101.json`。

## 1. 必交材料（对着官方初审三条）

| 材料 | 官方要求 | 当前可交文件 / 入口 | 状态 |
|---|---|---|---|
| 演示视频 | 真实场景完整闭环，≤3 分钟 | `video/zaoling_showcase_20261230_final.mp4`：31 拍 / 179.163s / 1920×1080 / 39,717,814B / SHA-256 `9db0d10640a9841a78b716d74569fff5e0ea5ad7e691470a709c2941a8d553bd`；v21 开头重设计（s01a 5.76s 真实厨房全幅利益钩子；s01b 5.9s 真板三卡），audio v7（14 拍真实交互人声 + 1 拍真板画面/环境声（s05c）+ 16 拍 Edge-TTS 旁白、零 TTS 桥接、0 拍 MOTION MIMIC；仅用户语音匿名化 ~1.21×，小灵/板端回答保留原声 1.0×；s09a–c 真板原声、s09d 真板语音界面截图 + 自动返回原模式说明；s12a/s12b 为居中品牌片尾，含板载同源 App 动态图标 + 唯一 CTA 口播 JaceHo 斜杠 ZaoLing / 搜灶灵也能找到） | ✅ 已封版；VXO `L_VXO=0.0899 / healthy / gate=PASS`；`review_packet.py --strict` PASS |
| 项目说明 | 场景/用户/问题/闭环/创新点，模型贡献明确 | 本页 + [`PITCH.md`](PITCH.md) + [`PROJECT.md`](PROJECT.md) + [`JUDGE-QUICKSTART.md`](JUDGE-QUICKSTART.md) | ✅ 当前口径已统一 |
| 开源仓库（提示词 + Skill + 配置 + 日志样本） | 过程可查、可复跑 | <https://github.com/JaceHo/ZaoLing>（MIT；main 分支；提示词/状态机/菜谱库/配置/测试/证据聚合） | ✅ 已公开并推送（本轮文档更新后再次 push） |
| 事件日志与证据链 | 画面 + 判断 + 处置可回看、可复核 | `kitchen/events.py` SHA-256 哈希链；`scripts/golden_path_demo.py` chain ok(9)；真板管理台记录页；`docs/REVIEW-PACKET.md` | ✅ PASS |
| 真机评测数字 | 可复算，不造假 | [`METRICS.md`](METRICS.md)（脚本生成唯一真源）+ [`EVAL.md`](EVAL.md)（条件 + 边界） | ✅ 见下方口径 |
| 接线/连接/交互说明 | 评委可复现硬件现场 | [`HARDWARE-WIRING-AND-INTERACTIONS.md`](HARDWARE-WIRING-AND-INTERACTIONS.md) | ✅ 本轮新增 |
| 投稿问卷答案 | 本人信息与授权必须本人填 | [`SUBMISSION-FORM-ANSWERS-20261231.md`](SUBMISSION-FORM-ANSWERS-20261231.md) + 问卷 <https://modelbest.feishu.cn/share/base/form/shrcnmHMTNWMrPKwNVX6mgv4F2b> | ⏳ 待本人填写并提交 |

## 2. 官方口径 → 灶灵答案

1. **硬件参与 · 模型贡献明确**：同一块松果 CAM 的摄像头/640×480 触屏/麦克风/扬声器/补光灯都在真机主链路；MiniCPM-V 4.7-1B 做巡检帧判定，MiniCPM-o 做语音实时问答，VoxCPM2 做播报；判定进入确定性状态机与动作验证链，直接驱动屏幕/语音/推送/计时；可用 LAN 本地 MiniCPM-V（`docs/LOCAL-MODEL.md`）。**近端输入路径支持随时打断（QA USB 输入路径 3 轮通过）**。
2. **场景具体 · 结果可验证**：灶台哨兵（在家/离开厨房 × 灶热 × 人在场 + 宽限 → 分级动作 → 确认降级），灶台私厨（三源食材池 → 确认 → 163 道本地菜谱 → 分步/计时/挂起恢复），语音问答（带当前厨房上下文，问完自动回到进入前的模式）；`safe / warn / danger / unknown` 有明确阈值与证据，看不清或断网报 `unknown` 转人工，不假报 `safe`。
3. **过程可查 · 材料可复现**：公开仓库 + 全量 pytest + `claims_lint.py` + `metrics_report.py` + `coverage_report.py` + `review_packet.py --strict` + `submission_link_check.py`；失败/作废证据与限制保留在 `EVAL.md` / `SUBMISSION-READINESS-2027-01-01.md`。
4. **终评四维**：模型相关性（V + o + VoxCPM2 直接驱动动作）；成熟度（真板三模式部署、省电 30/90 复测、W2 真实厨房 72 帧、W6 v2 24h 进行中）；传播价值（「多功能厨房 Agent，巡检、烹饪、语音助理」+ 31 拍终稿）；创新性（双模式时序状态机、先盘点后推荐、unknown 不猜、哈希链证据）。

## 3. 当前数字与诚实边界（统一引用 `docs/METRICS.md`）

- 板上 MAP 视觉：**3/3 成功，p50 1.29s，max 1.62s**（含网络）；预筛省 VLM 调用 **58.3% / 75.0%**；断网 → `unknown` + `manual_confirm`。
- 真实厨房 W2 严格采集：6 场景 × 12 帧 = **72 帧 READY**（`data/board_dynamic_eval_real_kitchen_strict_20261231.json`）；板端 qa VLM `risk_accuracy=0.7083`、`unknown_rate=0`；**明火离人 12 帧中 3 danger / 2 warn / 7 safe 漏报**，不写成已通过；板端俯拍沸腾蒸汽段看不到明显白汽（用户已接受改用手机侧拍白汽素材作补充，见 `data/w2_steam_compromise_20261231.json`）；人进出 07/10 帧头部马赛克；弱光噪点明显。
- 省电/唤醒：默认 30s 降亮 / 90s 熄屏，真板复测 **212.87s / 2 轮**；预览 fps 3.75→1.93→0.27；CPU busy 34.83%→27.45%→17.58%；首帧唤醒 563/621ms；**无功率传感器，不报瓦数**。
- W6 24h soak：**已按本人决定停止**（2027-01-01 18:00:58 CST 停，连续约 10h20m / 3641 样本：0 重启 / 0 管理台失败 / 0 stale；未满 24h，不宣称 PASS，初审不阻塞；板端汇总误标 PASS 因脚本未设 24h 门槛，不引用为 24h 证据）。旧 12-31 轮作废证据保留。
- 视频：**0 拍 `MOTION MIMIC`**（s09a–c 真板原声裁切接入 + s09d 真实板端语音界面截图 + 自动返回原模式说明）；14 拍真实交互人声（s03a/s04a/s04b/s05a/s05b/s05d/s06b/s07a/s07b/s07c/s09a/s09b/s09c/s10a）+ 1 拍真板画面/环境声（s05c），16 拍 Edge-TTS 旁白，所有真声拍零 TTS 桥接/无叠音；仅用户语音匿名化 ~1.21×，小灵/板端回答保留原声 1.0×；s05c 用户「确认在场」两次语音已从成片移除，仅保留 danger 红屏→绿框环境声（无小灵语音回答）；s05d 窗口含小灵原声回答 + 用户致谢（已匿名化）；s05a 手机录像未拾取板端喊话。
- 单机位单板；手机远程确认、门磁/地理围栏仍规划中；营养只做日常粗估（±30%），非医疗建议；安全辅助不替代燃气报警器与法定检查。

## 4. 提交前自检命令

```bash
cd ~/code/zaoling
python3 scripts/claims_lint.py                  # 口径/隐私/数字守卫，0 违规
python3 scripts/metrics_report.py               # 刷新 docs/METRICS.md + data/metrics.json
python3 scripts/coverage_report.py              # 163 道 / 82/82 / 20/20
python3 scripts/review_packet.py --strict       # 必须 PASS（pending=0 / fail=0）
python3 scripts/submission_link_check.py --online  # 本地链接 + 关键公开 URL 健康
/opt/homebrew/bin/python3.12 -m pytest -q tests # 全量测试（2027-01-01: 2241 passed / 71 skipped）
```

## 5. 提交动作（已完成 · 2027-01-01 19:50 CST）

> 问卷已提交成功（Feishu 表单显示 `Submitted`）；回执截图 `~/cowork/scratch/pinecam-spark/submission_receipt_submitted_20270101.png`；看板 `t_bc46ac5e` 标 submitted。以下步骤留存备查。

1. 在问卷里填写姓名、联系方式（微信/飞书/邮箱至少一项）与身份；勾选是否同意官方传播、支持需求与个人信息授权书。
2. 上传 `video/zaoling_showcase_20261230_final.mp4`（必传）；可选附 `assets/demo/w2_strict_20261231_sheet.jpg`（W2 严格采集截图；`video/shots/09_manual_patrol_merge.mp4` 已接入终稿 s04b，无需再单传）。
3. 核对公开链接：`https://github.com/JaceHo/ZaoLing`、终稿视频 GitHub 链接、`docs/REVIEW-PACKET.md` 均可访问。
4. 提交后把回执截图存到 `~/cowork/scratch/pinecam-spark/`，看板 `t_bc46ac5e` 标 submitted；2 个工作日内反馈初审。

## 6. 历史文档

`SUBMISSION-READINESS-2026-12-28-R3.md`、`SUBMISSION-GAPS-AUDIT-2026-12-30.md` 等为历史快照，仅作追溯；当前状态一律以 [`SUBMISSION-READINESS-2027-01-01.md`](SUBMISSION-READINESS-2027-01-01.md) 与本页为准。
