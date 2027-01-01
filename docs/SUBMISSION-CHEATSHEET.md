# 提交速查一页纸（2027-01-01 当前版）

> 硬数字统一以 [`docs/METRICS.md`](METRICS.md) 为准（`scripts/metrics_report.py` 自动生成）；完整清单见 [`docs/SUBMISSION.md`](SUBMISSION.md)，当前状态总表见 [`docs/SUBMISSION-READINESS-2027-01-01.md`](SUBMISSION-READINESS-2027-01-01.md)。

## 项目名称
**灶灵 ZaoLing —— 多功能厨房 Agent，巡检、烹饪、语音助理；您的家庭厨房智能助理**

## 一句话
多功能厨房 Agent，巡检、烹饪、语音助理：安全巡检（自动 + 手机多图补拍）盯台面安全，烹饪教学（三源食材池 + 163 道本地菜谱）教做菜，语音问答带当前厨房上下文自由问答、问完自动回到进入前的模式；电磁炉也能用。判定 → 动作 → 验证 → 带图事件写入 SHA-256 哈希链，可回看可复核；看不清或断网报 `unknown` 转人工，不假报 `safe`。

## 官方四方向命中
① 智能家居/家庭中枢 = 巡检模式正命中；③ 教学/学习助手 = 烹饪模式骨架同构（识别 → 分步 → 问答，语音模式带上下文追问）；② 工作台/巡检、④ 门店/现场接待 = 扩展位预留或未覆盖，不冒充已做（`docs/PITCH.md` §4）。

## 模型贡献（动作 ← 判定）
- **MiniCPM-V 4.7-1B**：巡检单帧多目标判定（灶热 / 器具 / 人在场）→ 结构化 JSON；可切 LAN 本地 MiniCPM-V（`docs/LOCAL-MODEL.md`）。
- **MiniCPM-o**：语音模式实时问答与上下文组织；**VoxCPM2**：告警/教学/语音播报（TTS 缓存 + 本地提示音兜底）。
- 模型判定进入确定性状态机与动作验证链，直接驱动屏幕告警、语音、飞书推送、计时与确认降级；每次 `Event` 含 `source|verdict|confidence|score|actions|evidence|SHA-256 链`（`kitchen/events.py`）。
- 菜谱不走模型自由生成：163 道本地确定性菜谱库检索，避免步骤编造与语言漂移。

## 三组硬证据
- **真实厨房/真板**：板上 MAP 视觉 3/3 成功，p50 **1.29s** / max **1.62s**（含网络，`data/map_latency.json`）；真实厨房静态机位预筛省 VLM 调用 **12→5（58.3%）** 与 **12→3（75.0%）**；断网 MAP → `risk=unknown` + `screen_alert + manual_confirm`，不假报 safe（`data/board_offline_failure.json`）。
- **评测与边界**：真实厨房 W2 6 场景 72 帧严格采集 READY（`data/board_dynamic_eval_real_kitchen_strict_20261231.json`）；板端 qa VLM `risk_accuracy=0.7083`、`unknown_rate=0`；明火离人 12 帧中 **3 danger / 2 warn / 7 safe 漏报**，不写成通过；板端俯拍沸腾段无可见白汽、人进出 07/10 帧头部马赛克、弱光噪点明显（`docs/EVAL.md`）。省电默认 30/90 参数复测 **212.87s / 2 轮**，预览 fps 3.75→1.93→0.27、CPU 34.83→27.45→17.58%、首帧唤醒 563/621ms；无功率计，不报瓦数。W6 24h soak **已停**（2027-01-01 18:00:58 CST，仅连续约 10h20m / 3641 样本 / 0 重启 / 0 管理台失败 / 0 stale，未满 24h，不宣称 PASS，初审不阻塞）。
- **终稿与证据**：`video/zaoling_showcase_20261230_final.mp4`（179.163s / 31 拍 / 1920×1080 / 39,717,814B / SHA-256 `9db0d10640a9841a78b716d74569fff5e0ea5ad7e691470a709c2941a8d553bd`；v21 s01a 5.76s 利益钩子 + s01b 5.9s 真板三卡；VXO `L_VXO=0.0899 / gate=PASS / healthy`）；`review_packet.py --strict` PASS；audio v7：14 拍真实交互人声（s03a/s04a/s04b/s05a/s05b/s05d/s06b/s07a/s07b/s07c/s09a/s09b/s09c/s10a）+ 1 拍真板画面/环境声（s05c）+ 16 拍 Edge-TTS 旁白，零 TTS 桥接/无叠音；仅用户语音匿名化 ~1.21×，小灵/板端回答保留原声 1.0×；**0 拍 MOTION MIMIC**（s09a–c 真板原声裁切，s09d 真板语音界面截图 + 自动返回原模式说明）；VXO `L_VXO=0.0899 / gate=PASS / coverage=0.9955`（技术/结构留档）；s12a/s12b 为居中品牌片尾，含板载同源 App 动态图标 + 唯一 CTA 口播 JaceHo 斜杠 ZaoLing / 搜灶灵也能找到；审计包 `final/`、`attic/` 仅本地保留（已从 GitHub 移除）。

## 撞车结论（历史扫描）
2026-12-18 对 B站/小红书/GitHub/公开网页扫描「厨房/灶台监控」0 命中；Discord `#showcase` 为盲区待人工复核（`docs/COLLISION-SCAN-2026-12-18.md`）。差异点：多功能厨房 Agent，巡检、烹饪、语音助理（安全巡检 / 烹饪教学 / 语音问答），双模式时序状态机、unknown 不猜、动作验证与哈希链证据。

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
判定与状态机本地闭环；视觉推理帧按配置走官方 MAP 或局域网本地 MiniCPM-V；**非连续录像、只在判定时刻抓单帧**；出网内容仅限推理帧 + 结构化事件（类型/时间/SHA-256 哈希），不存原始视频流。**近端输入路径支持随时打断（QA USB 输入路径 3 轮通过）**。手机远程确认仍在规划中，当前确认/解除告警只在设备旁完成。

## GitHub 与提交链接
- 公开仓库：<https://github.com/JaceHo/ZaoLing>（默认分支 `main`；MIT `LICENSE`）
- 终稿视频：<https://github.com/JaceHo/ZaoLing/blob/main/video/zaoling_showcase_20261230_final.mp4>
- 评委入口：<https://github.com/JaceHo/ZaoLing/blob/main/docs/JUDGE-QUICKSTART.md>
- 证据包：<https://github.com/JaceHo/ZaoLing/blob/main/docs/REVIEW-PACKET.md>
- 问卷：<https://modelbest.feishu.cn/share/base/form/shrcnmHMTNWMrPKwNVX6mgv4F2b>（姓名/联系方式/授权与传播选项本人填写）
