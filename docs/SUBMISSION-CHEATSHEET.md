# 提交速查一页纸（2027-01-01 当前版）

> 硬数字统一以 [`docs/METRICS.md`](METRICS.md) 为准（`scripts/metrics_report.py` 自动生成）；完整清单见 [`docs/SUBMISSION.md`](SUBMISSION.md)，当前状态总表见 [`docs/SUBMISSION-READINESS-2027-01-01.md`](SUBMISSION-READINESS-2027-01-01.md)。

## 项目名称
**灶灵 ZaoLing —— 一个 Agent，3 个技能，帮你打理厨房：巡检看安全，烹饪管一餐，语音随时问**

## 一句话
同一块松果 CAM 上，一个 Agent 用 3 个技能打理厨房：巡检（自动 + 手机多图补拍）盯无人值守风险，烹饪（三源食材池 + 163 道本地菜谱）教做菜，语音带当前厨房上下文自由问答；判定 → 动作 → 验证 → 带图事件写入 SHA-256 哈希链，可回看可复核；看不清或断网报 `unknown` 转人工，不假报 `safe`。

## 官方四方向命中
① 智能家居/家庭中枢 = 巡检模式正命中；③ 教学/学习助手 = 烹饪模式骨架同构（识别 → 分步 → 问答，语音模式带上下文追问）；② 工作台/巡检、④ 门店/现场接待 = 扩展位预留或未覆盖，不冒充已做（`docs/PITCH.md` §4）。

## 模型贡献（动作 ← 判定）
- **MiniCPM-V 4.7-1B**：巡检单帧多目标判定（灶热 / 器具 / 人在场）→ 结构化 JSON；可切 LAN 本地 MiniCPM-V（`docs/LOCAL-MODEL.md`）。
- **MiniCPM-o**：语音模式实时问答与上下文组织；**VoxCPM2**：告警/教学/语音播报（TTS 缓存 + 本地提示音兜底）。
- 模型判定进入确定性状态机与动作验证链，直接驱动屏幕告警、语音、飞书推送、计时与确认降级；每次 `Event` 含 `source|verdict|confidence|score|actions|evidence|SHA-256 链`（`kitchen/events.py`）。
- 菜谱不走模型自由生成：163 道本地确定性菜谱库检索，避免步骤编造与语言漂移。

## 三组硬证据
- **真实厨房/真板**：板上 MAP 视觉 3/3 成功，p50 **1.29s** / max **1.62s**（含网络，`data/map_latency.json`）；真实厨房静态机位预筛省 VLM 调用 **12→5（58.3%）** 与 **12→3（75.0%）**；断网 MAP → `risk=unknown` + `screen_alert + manual_confirm`，不假报 safe（`data/board_offline_failure.json`）。
- **评测与边界**：真实厨房 W2 6 场景 72 帧严格采集 READY（`data/board_dynamic_eval_real_kitchen_strict_20261231.json`）；板端 qa VLM `risk_accuracy=0.7083`、`unknown_rate=0`；明火离人 12 帧中 **3 danger / 2 warn / 7 safe 漏报**，不写成通过；板端俯拍沸腾段无可见白汽、人进出 07/10 帧头部马赛克、弱光噪点明显（`docs/EVAL.md`）。省电默认 30/90 参数复测 **212.87s / 2 轮**，预览 fps 3.75→1.93→0.27、CPU 34.83→27.45→17.58%、首帧唤醒 563/621ms；无功率计，不报瓦数。W6 v2 24h soak **RUNNING**（2027-01-01 07:40:36 → 2027-01-02 07:40:36 CST），终态前不写 PASS。
- **终稿与证据**：`video/zaoling_showcase_20261230_final.mp4`（175.875s / 32 拍 / 1920×1080 / 35,375,007B / SHA-256 `419dd2710d8a6781825b5df4ee5947abde4e52c037a45a9fd6cfdefc7b2325b1`）；`review_packet.py --strict` PASS（tests=2312 / pending=0 / fail=0）；`claims_lint.py` PASS（19 files / 0 violations）；s05a–c 为真板 danger 红屏 → 真手机飞书推送 → 设备旁语音确认/绿框实拍；s05d 真板语音模式；s07b/s07c 真板任务挂起/恢复；s03a/s03a/s05c/s05d/s07b/s07c 为真实交互原声（s03a：用户「自动巡检」→ 小灵「好，马上开始巡检」；仅用户语音匿名化 ~1.21× 音高/共振峰变调；小灵/板端回答保留原声 1.0×，不变调），其余 29 拍含 Edge-TTS 旁白/桥接 + 原创 BGM；s09a–d 4 拍 `MOTION MIMIC` 共 17.5s（9.9%）画面内标注；VXO `L_VXO=0.0782 / gate=PASS / coverage=0.9955`（仅技术/结构留档）；s12a/s12b 含与板载 launcher 同源的 App 动态图标，s12b 口播为“搜索灶灵 / 看屏幕网址”，屏幕保留完整 URL。

## 撞车结论（历史扫描）
2026-12-18 对 B站/小红书/GitHub/公开网页扫描「厨房/灶台监控」0 命中；Discord `#showcase` 为盲区待人工复核（`docs/COLLISION-SCAN-2026-12-18.md`）。差异点：同一块板一个 Agent 三技能、双模式时序状态机、unknown 不猜、动作验证与哈希链证据。

## 提交前最终闸门

```bash
cd ~/code/zaoling
python3 scripts/claims_lint.py
python3 scripts/metrics_report.py
python3 scripts/review_packet.py --strict          # 现有证据/时延，离线门禁
python3 scripts/review_packet.py --live --strict   # 重测 MAP 时延（需网络与密钥）
python3 scripts/submission_link_check.py --online
/opt/homebrew/bin/python3.12 -m pytest -q tests
```

## 隐私口径（精确版）
判定与状态机本地闭环；视觉推理帧按配置走官方 MAP 或局域网本地 MiniCPM-V；**非连续录像、只在判定时刻抓单帧**；出网内容仅限推理帧 + 结构化事件（类型/时间/SHA-256 哈希），不存原始视频流。**近端输入路径支持随时打断；内置麦声学打断未通过（2026-12-27 复测）**。手机远程确认仍在规划中，当前确认/解除告警只在设备旁完成。

## GitHub 与提交链接
- 公开仓库：<https://github.com/JaceHo/ZaoLing>（默认分支 `main`；MIT `LICENSE`）
- 终稿视频：<https://github.com/JaceHo/ZaoLing/blob/main/video/zaoling_showcase_20261230_final.mp4>
- 评委入口：<https://github.com/JaceHo/ZaoLing/blob/main/docs/JUDGE-QUICKSTART.md>
- 证据包：<https://github.com/JaceHo/ZaoLing/blob/main/docs/REVIEW-PACKET.md>
- 问卷：<https://modelbest.feishu.cn/share/base/form/shrcnmHMTNWMrPKwNVX6mgv4F2b>（姓名/联系方式/授权与传播选项本人填写）
