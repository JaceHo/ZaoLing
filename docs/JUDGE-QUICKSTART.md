# 评委复现一页纸（JUDGE QUICKSTART）

> 一条主线：**一个 Agent，3 个技能，帮你打理厨房**——同一块松果 CAM 上巡检（自动/手动多图）、烹饪（食材池→163 道本地菜谱→分步/任务栈/家庭营养记忆）与语音（上下文自由问答）共用相机与状态机；机制 = 双模式时序状态机 + 决策时序（先盘点后推荐）+ 动作验证/证据链 + 本地 MiniCPM/预筛降本。所有数字可现场复跑，未测项在 `docs/EVAL.md` 明示。
> 成片状态：`video/zaoling_showcase_hybrid_draft_20261228.mp4`（175.9s / 32 拍 / SHA `07cb3b40…`；s03a–c 已换入 2026-12-29 真板巡检屏实拍 `02.mp4`，三项 [OK] 全无隐患；Edge-TTS `zf_xiaoxiao` + 原创分层 BGM；2026-12-30 对 32 拍 / 175.9s 新主成片（SHA `07cb3b40…`，37,126,975B）重跑 VXO `ingest + loss`（`vxo-loss/1.2`）：`L_VXO=0.0782`、`L_top=0.0540`、`L_bottom=0.1024`、`grade=healthy`、`gate=PASS`、`coverage=0.9955`、`E1-measured`；旧 30 拍 / 160.5s 读数 `0.0757` 对应旧 hash `e27204ab…`（`vxo-loss/1.1`），仅作历史记录；评审包 `final/zaoling-showcase-vxo-audit-20261228/final.mp4` 已同步为 175.9s 新主成片（SHA `07cb3b40…`））；4 拍 `MOTION MIMIC` 画面内标注（s09a–d）；2026-12-29 新接入 s05a–c 真板实拍 `04a_alert_board / 04b_phone_push / 05`（警告（中）水渍→真飞书推送→设备旁确认在场 90s 内有效，非 danger）、s05d 真板语音模式 `03.mp4`（小灵唤醒 + 记忆汇报）与 s07b/s07c 真板任务挂起/恢复 `07c_suspend_resume.mp4`（先停一下/回来继续；16.0s 拆 2×8.0s），**F5 真板动态终稿仍 pending=1（真危险红屏 `04a_danger_board.mp4` 仍缺）**；总表见 `docs/SUBMISSION-READINESS-2026-12-28-R3.md`。

## 1. 硬件/模型分工（先看这一张）

- 板端本地：相机/640×480 触屏/麦/扬声器、SenseVoice ASR、YOLO11 Pose 人在场旁证、状态机、帧差预筛、事件哈希链；
- 视觉语义：qa 默认官方 MAP `MiniCPM-V-4.7-1B`；可切换 **LAN 本地 MiniCPM-V 4.7-1B**（dev 默认同款，`docs/LOCAL-MODEL.md`）；
- 实时问答：MAP `MiniCPM-o 5.5 Realtime`（qa 默认；板端）或本地 `MiniCPM-o 4.5 GGUF`（dev）；
- 断网：unknown 转人工 + 本地提示音/缓存 + 状态机继续计时（不假报 safe）；
- 闲时省电：默认 30s 降亮 / 90s 熄屏，安全巡检与语音唤醒保持；触摸/语音/告警秒级恢复（`docs/POWER-SLEEP.md`）。2026-12-22 基准：背光 49.47→24.21→0、唤醒预览 156/267ms、CPU 32.94%→20.03%；**2026-12-28 新逻辑真板短测（sleep_fps=1，10.91s）：sleep 预览刷新 0.25fps、CPU 15.41%、唤醒首帧 552/616ms（较旧慢 0.3–0.4s）；post-fix 24h soak 23:13 判 FAIL 且因部署打断/采样器口径缺陷作废重跑，不宣称长稳通过**。
- 远程控制：管理台 `/control` 按需查看/控制/截屏/日志；开启约 0.4–0.5s 上报、关闭 5s 最小心跳；远程点「确认在场」被安全边界拦截并写审计（`docs/REMOTE-CONTROL-EVIDENCE-2026-12-28.md`）；手机远程确认仍规划中。

## 2. 5 分钟复现（Mac dev，无需板）

```bash
cd ~/code/zaoling
source ~/.config/zaoling/map.env 2>/dev/null || true
python3 scripts/claims_lint.py
python3 scripts/golden_path_demo.py
pytest tests/test_prefilter.py tests/test_omni_realtime.py tests/test_arch_upgrade_2026_12_21.py -q
./misc_service/dev.sh mimic check --services
```

期望：claims_lint PASS；golden path 事件链 `ok=true`、断网 unknown；全 mimic 三服务 PASS。

## 3. 真机 1 分钟验收（板在线时）

```bash
ssh camai 'cd /maixapp/zaoling && md5sum kitchen/board_ui.py kitchen/patrol.py kitchen/prefilter.py'
ssh camai 'cd /maixapp/zaoling && KITCHEN_ENV=qa \
  python3 scripts/board_run.py --env-file /root/.config/zaoling/map.env \
  --rounds 1 --targets stove,person --no-push --json-out /tmp/judge_report.json'
```

或直接看板端 launcher：`zaoling` 触屏 UI（巡检模式 / 烹饪模式 / 语音模式·自由问答）。

## 4. 证据文件索引

| 主张 | 证据文件/命令 |
|---|---|
| 硬件真参与 | `data/board_evidence.json`（hostkind=board）、`data/kitchen_real_map.json`（真实厨房灶台视角）、真机 UI 渲染截图、`scripts/board_preflight.py` |
| 板上 MAP 延迟 | `data/map_latency.json`：3/3，p50 1.29s，max 1.62s |
| 本地 MiniCPM 贡献 | `data/lan_local_vlm_board.json`、`data/board_p0_p1_evidence.json`、`docs/LOCAL-MODEL.md` |
| 预筛降本 | `data/board_prefilter_bench.json`：真实厨房静态 4轮×3 目标 → 12→5（58.3%）；`kitchen_real_prefilter_stove_view.json`：12→3（75.0%） |
| 断网失败路径 | `data/board_offline_failure.json`：真实厨房 URLError → risk=unknown + `screen_alert+manual_confirm` + local_yolo 补字段 + chain ok |
| 闲时省电 | `data/board_power_test.json`：背光 49.47→24.21→0→49.47，触摸/语音唤醒预览恢复 156/267ms，CPU 忙占比 32.94%→20.03%（无功率计，不写瓦数）；`tests/test_power_sleep.py` |
| 饮食记忆/营养粗估 | `docs/NUTRITION-MEMORY.md`、`docs/CRO-AUDIT-2026-12-22-NUTRITION-MEMORY.md`；`pytest tests/test_nutrition_memory.py tests/test_nutrition_ui_integration.py -q`（内核 140 passed/2 skipped + UI 集成 14 passed；粗估±30%，非医疗建议） |
| 全量测试 | `pytest tests/ -q`（用例收集/通过数以 `docs/METRICS.md` 与现场输出为准） |
| 口径守卫 | `scripts/claims_lint.py` + `docs/REVIEW-PACKET.md` |
| 演示脚本 | `docs/DEMO-SCRIPT.md`（3 技能 32 拍版；手机远程确认标为规划中）· `docs/SHOWCASE-VIDEO-2026-12-28.md`（逐拍时间线） |
| 远程控制证据 | `docs/REMOTE-CONTROL-EVIDENCE-2026-12-28.md`、`data/remote_control_evidence_20261228.json`、`assets/demo/remote_control_board_20261228.jpg`（真板 640×480；开启/控制/安全拦截/截屏/关闭 5s 心跳 + 4 条审计哈希） |
| 当前投稿总表 | `docs/SUBMISSION-READINESS-2026-12-28-R3.md`（F5 仍 pending；W2/W6 未完成项如实列出） |

## 5. 隐私精确口径（与 `docs/PITCH.md` §0.1 一致）

判定/状态机本地闭环；视觉推理帧按配置走 MAP API 或局域网本地 MiniCPM-V；**非连续录像、只在判定时刻抓单帧**；
出网仅限推理帧 + 结构化事件（类型/时间/SHA-256 哈希）；不存原始视频流。断网仍能本地告警。