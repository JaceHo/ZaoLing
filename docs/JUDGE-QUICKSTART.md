# 评委一页纸 · JUDGE QUICKSTART（2027-01-01 当前版）

> **一句话**：**多功能厨房 Agent，巡检、烹饪、语音助理。安全巡检，烹饪教学，语音问答。灶灵，您的家庭厨房智能助理。** 松果 CAM 上的厨房 Agent——**安全巡检（巡检・灶台哨兵）/ 烹饪教学（烹饪・灶台私厨）/ 语音问答（语音・自由问答，问完自动回到进入前的模式）**；电磁炉也适用，不绑定燃气灶；MiniCPM 看画面与问答，确定性状态机做决策，语音/屏幕/推送执行，SHA-256 哈希链留痕。看不清或断网报 `unknown` 转人工，不假报 `safe`。
>
> **当前可交材料**：终稿视频 `video/zaoling_showcase_20261230_final.mp4`（178.383s / 31 拍 / 1920×1080 / 39,534,430B / SHA-256 `6600c444…`；-14.6 LUFS / -2.1 dBTP；v21 s01a 4.98s 利益钩子 + s01b 5.9s 真板三卡）；`review_packet.py --strict` PASS；公开仓库 <https://github.com/JaceHo/ZaoLing>。片尾 s12a/s12b 为居中品牌片尾：居中 App 动态图标（入场辉光 + 呼吸）+ 唯一 CTA 卡 `github.com/JaceHo/ZaoLing`；s12b 口播为“开源仓库在 GitHub：JaceHo 斜杠 ZaoLing，搜灶灵也能找到。”。**投稿问卷尚未提交**，个人姓名/联系方式与授权/传播选项须本人填写（见 `docs/SUBMISSION.md`）。

## 1. 3 分钟评审路径

1. **0:00–2:58 看终稿**：`video/zaoling_showcase_20261230_final.mp4`（32 个 micro-beat：巡检 → 烹饪 → 语音 → 证据链 → 收束）。
2. **30 秒看硬数字**：`docs/METRICS.md`（唯一真源，脚本生成）与 `docs/EVAL.md`（条件 + 诚实边界）。
3. **30 秒看连接与交互**：`docs/HARDWARE-WIRING-AND-INTERACTIONS.md`（真实接线/网络/音频/手机/远程控制与边界）。
4. **30 秒跑一条命令**：`python3 scripts/review_packet.py --strict`（或见下方 5 分钟复现）。
5. **提交包与剩余待办**：`docs/SUBMISSION-READINESS-2027-01-01.md`、`docs/SUBMISSION-FORM-ANSWERS-20261231.md`。

## 2. 当前口径：哪些是真板实拍，哪些是边界卡

| 段落 | 素材口径 |
|---|---|
| s03a–c 巡检自动三目标 | 真板巡检实拍 `video/shots/02.mp4`（三项 `[OK]`，真实数据）；s03a 真板原声：用户「自动巡检」→ 小灵「好，马上开始巡检」（用户语音已匿名化、小灵回答保留原声） |
| s05a–c danger 闭环 | 真板 danger 红屏 `04a_danger_board.mp4` → 真手机飞书推送 `04b_danger_push.mp4` → 设备旁确认画面/绿框 `05_danger_ack.mp4`；**s05c 用户「确认在场」两次语音均已从成片移除，仅保留 danger 红屏 → 绿框画面 + 干净环境声（本拍无小灵语音回答）**；s05a 手机录像未拾取板端喊话（由字幕/状态卡交代） |
| s05d 语音模式 | 真板 `03.mp4` 16.5–23.9s：小灵回答保留原声 + 用户致谢（已匿名化）；**该窗口不含更早的小灵唤醒与提问**（由画面/状态卡表达）；最近话题上下文来自板端状态 |
| s07b/s07c 任务挂起/恢复 | 真板 `07c_suspend_resume.mp4` 16.0s 拆 2×8.0s（真人「先停一下 / 回来继续」原声；句间 jump-cut 剪辑，画面/字幕标注） |
| 真实交互原声（audio v7） | 14 拍真实人声 + 1 拍真板画面/环境声：s03a 自动巡检（环境底换干净 12.0–14.3s）、s04a 手动巡检→手机补拍、s04b 手机巡检告警、s05a/b 15 秒危险升级讲解（s05a 2.10–2.72s 家人聊天声已切除并替换为 05_danger_ack 干净底噪，s05b 不变）、s05c 仅 danger 红屏→绿框画面/环境声（用户确认语音已移除）、s05d 小灵语音回答+致谢、s06b 推荐菜、s07a 暂停计时、s07b/s07c 任务挂起/恢复、s09a 饮食记忆问答、s09b 切回巡检模式、s09c 连续换菜+开始教学、s10a 管理台恢复/哈希校验。**仅用户语音匿名化**（累计 ~1.21× 音高/共振峰，时长不变）；**小灵/板端回答保留原声 1.0×**；16 拍 Edge-TTS 旁白，所有真声拍零 TTS 桥接、无叠音；s10a 音画同源非同帧同步 |
| s09a–d 语音/边界 | **0 拍 `MOTION MIMIC`**：s09a 7.5s 饮食记忆问答（raw d7cb 原声 + 同源 61.0–68.5s 真板屏 B-roll 显示「饭团刚做好…趁热吃」）、s09b 3.65s 巡检模式切换（raw 223344）、s09c 5.7s 连续换菜并开始教学（raw 234535）、s09d 3.8s 真实板端语音界面截图 + 边界卡；**顺序多轮 + QA USB 近端打断已验证；内置麦声学打断 2026-12-27 复测未通过** |
| 其余 | 真板截图/管理台/手机页面/实拍与流程卡；未做真板动态的图卡在片中如实标注；补充素材见 `video/shots/README.md` |

## 3. 5 分钟本地复现（Mac dev，无需板）

```bash
cd ~/code/zaoling
./scripts/dev_setup.sh --full                     # 环境 + 全量 pytest + 黄金路径 + 口径 + 本包
# 或分步：
python3 scripts/claims_lint.py                    # 口径/隐私/数字守卫
python3 scripts/golden_path_demo.py               # 判定→动作→断网 unknown→哈希链
python3 scripts/review_packet.py --strict         # 评审证据包（PENDING 必须清零）
python3 scripts/metrics_report.py                 # 刷新 docs/METRICS.md 唯一真源
```

- 关键源码：`kitchen/vision.py`（MiniCPM-V JSON）、`kitchen/state.py`（双模式时序状态机）、`kitchen/patrol.py`（巡检编排/预筛/旁证）、`kitchen/board_ui.py`（640×480 三模式 UI）、`scripts/build_showcase_film_microbeats.py`（31 拍成片管线）。
- 本地 MiniCPM-V 4.7-1B（LAN，不依赖官方 MAP）：`python3 scripts/lan_local_vlm.py serve --port 18081`；细节见 `docs/LOCAL-MODEL.md`。

## 4. 真板 1 分钟只读验收（注意：当前 24h soak 进行中）

> **2027-01-01 07:40:36 → 2027-01-02 07:40:36 CST 是 W6 v2 24h soak 窗口**：不部署、不拍摄、不重启 launcher、不跑会占相机的命令；只做只读检查。终态未出前不得写成 PASS（起始记录 `data/board_soak_24h_20270101_v2_start.json`）。

```bash
ssh camai 'systemctl is-active zaoling-soak24h-20270101-v2.service'   # 预期 active（只读）
ssh camai 'cd /maixapp/zaoling && md5sum kitchen/board_ui.py kitchen/patrol.py'
# soak 结束后（或另一块板）才跑：
ssh camai 'cd /maixapp/zaoling && KITCHEN_ENV=qa \
  python3 scripts/board_run.py --env-file /root/.config/zaoling/map.env \
  --rounds 1 --targets stove,person --no-push --json-out /tmp/judge_report.json'
```

日常验收直接看板端 launcher 里的 **灶灵 ZaoLing**：巡检（灶台哨兵）/ 烹饪（灶台私厨）/ 语音（自由问答）三模式；触屏 + 语音 + 补光灯 + 屏幕边框统一反馈（`docs/FEEDBACK-SPEC.md`）。

## 5. 证据索引（按主张）

| 主张 | 可核验文件 / 命令 |
|---|---|
| 硬件真参与、三模式共用一个 Agent | `data/board_evidence.json`（`hostkind=board`）、`data/board_p0_p1_evidence.json`、`assets/demo/live_board_screen_20261228.jpg`、`docs/HARDWARE-WIRING-AND-INTERACTIONS.md` |
| 模型贡献明确（V + o + VoxCPM2） | `kitchen/vision.py`、`kitchen/omni_realtime.py`、`docs/MODEL-CONTRIBUTION.md`、`docs/LOCAL-MODEL.md`、`data/lan_local_vlm_board.json` |
| 面板端到端与延迟 | `data/map_latency.json`（3/3，p50 1.29s，max 1.62s）、`data/board_offline_failure.json`（断网 → unknown + 人工确认 + 哈希链 ok） |
| 预筛省调用 | `data/board_prefilter_bench.json`（12→5，58.3%）、`data/kitchen_real_prefilter_stove_view.json`（12→3，75.0%） |
| 真实厨房 W2 严格采集 | `data/board_dynamic_eval_real_kitchen_strict_20261231.json`（72 帧 READY；板端 qa VLM `risk_accuracy=0.7083`、`unknown_rate=0`；**明火离人 12 帧中 3 danger / 2 warn / 7 safe 漏报** → 不写成已通过）；照片只留在本地 `video/w2_frames/`，公开仓仅放聚合结果与 contact sheet |
| 省电与唤醒 | `data/board_power_test.json`（12-22 基准）、`data/board_power_retest_default30_90_20261230.json`（默认 30/90s：212.87s / 2 轮；预览 fps 3.75→1.93→0.27；CPU 34.83→27.45→17.58%；首帧唤醒 563/621ms；**无功率传感器，不造瓦数**） |
| W6 24h soak | **RUNNING**：`zaoling-soak24h-20270101-v2.service`，2027-01-01 07:40:36 CST 起，预计 2027-01-02 07:40:36 CST 结束；只认终态 `verdict=PASS`、duration ≥ 86400、restarts=0、console_failures=0、stale_samples=0、trace_stale_samples=0；旧 12-31 轮作废证据保留在 `data/board_soak_24h_20261231_final_fail_partial.json` |
| 全量质量门禁 | `docs/METRICS.md`、`docs/REVIEW-PACKET.md`、`scripts/claims_lint.py`、`scripts/review_packet.py --strict`、`scripts/submission_link_check.py`（链接健康检查） |
| 演示视频 | `video/zaoling_showcase_20261230_final.mp4`、`docs/SHOWCASE-VIDEO-2026-12-28.md`、`data/showcase_film_20261228.json`（VXO `L_VXO=0.0823 / gate=PASS / healthy`，技术/结构留档；审计包仅本地保留） |
| 远程控制/连接与交互 | `docs/REMOTE-CONTROL-EVIDENCE-2026-12-28.md`、`data/remote_control_evidence_20261228.json`、`docs/CONSOLE.md`、`docs/HARDWARE-WIRING-AND-INTERACTIONS.md` |
| 当前投稿总表 | `docs/SUBMISSION-READINESS-2027-01-01.md`（必交项、链接健康、剩余 P1、本人填写项） |

## 6. 隐私精确口径（与 `docs/PITCH.md` §0.1 一致）

判定与状态机本地闭环；视觉推理帧按配置走 MAP API 或局域网本地 MiniCPM-V；**非连续录像，只在判定时刻抓单帧**；出网内容仅限推理帧 + 结构化事件（类型/时间/SHA-256 哈希），不存原始视频流；断网仍能本地告警。**近端输入路径支持随时打断；内置麦声学打断未通过（2026-12-27 复测）**。手机远程确认仍在规划中，当前确认/解除告警只在设备旁完成。

## 7. 诚实边界（不藏）

- 真实厨房 W2 72 帧显示明火离人仍有漏报（7/12 判 safe）；板端俯拍沸腾蒸汽段看不到明显白汽；人进出 07/10 帧为保护隐私做了头部马赛克；弱光噪点明显。
- 语音声学打断：**近端输入路径支持随时打断；内置麦声学打断未通过（2026-12-27 复测）**；`06_usb_barge.mp4` 仍缺；视频 s09a–c 已用真实原声裁切接入，s09d 用真实板端语音界面截图 + 红色边界卡，**0 拍 MOTION MIMIC**（不宣称内置麦打断）。
- 24h soak v2 仍在运行，终态前不写 PASS；无功率传感器，瓦数需外接 USB 功率计；省电 212.87s 是默认参数下的两轮复测，不是 24h 终态。
- 单机位单板：窗/门扩展位仅预留；手机远程确认/门磁/地理围栏未上线。
- 安全辅助只做留痕提醒，不替代燃气报警器与法定检查；营养数值仅日常粗估（±30%），非医疗建议。
