# 投稿材料与初审对照（2026-12-28 更新）

> **⚠️ 2027-01-01 08:10 复审更新（优先于本文历史内容）**：当前终稿为 `video/zaoling_showcase_20261230_final.mp4`（175.794s / 32 拍 / 1920×1080 / 35,218,798B / SHA `8aa7c6d7…`；`review_packet.py --strict` PASS tests=2312 pending=0 fail=0）；2027-01-01 audio v2 重渲恢复 s05c/s05d/s07b/s07c 匿名化真实交互原声（累计 ~1.21× 音高/共振峰变调；其余 30 拍 Edge-TTS `zf_xiaoxiao` 旁白 + BGM；-14.2 LUFS / -1.3 dBTP）；s05a-c 已接真 danger 链。本文中关于 `hybrid_draft`、`07cb3b40…`、`ecaf20c8…`、F5/W2 pending 的表述均为历史记录；最新缺口以 `docs/SUBMISSION-GAPS-AUDIT-2026-12-30.md` 顶部 2027-01-01 复审表为准。VXO `final/` 副本和 `provenance.json` 已同步终稿 SHA `8aa7c6d7…`；其 manifest/storyboard/blueprint 仍含旧 warn 文本，仅作技术/结构留档，不作为投稿主材料，正式演示视频仍用 `video/zaoling_showcase_20261230_final.mp4`；音频匿名化记录见 `data/audio_anonymization_audiov2_20270101.json`。


## 入口与截止

- 作品提交问卷（飞书）：https://modelbest.feishu.cn/share/base/form/shrcnmHMTNWMrPKwNVX6mgv4F2b
- 截止 **2027.1.15**；截稿后仍可初审留板，不含奖项。初审 **2 个工作日**反馈。
- 当前状态：**尚未提交**（无问卷回执截图）；目标 2027-01-10 前完成终稿与提交。

## 材料清单

| 材料 | 要求 | 现状（以仓库最新为准） |
|---|---|---|
| 演示视频 | ≤3min，真实场景完整闭环 | **175.9s / 32 拍 micro-beat / 3 技能** 成片候选：`video/zaoling_showcase_hybrid_draft_20261228.mp4`（37,126,975B / SHA `07cb3b40…`；2026-12-29 重渲，s03a–c 已换入真板巡检屏实拍 `video/shots/02.mp4`，三项 [OK] 全无隐患；旁白 Edge-TTS `zf_xiaoxiao` + 原创分层 BGM；4 拍 `MOTION MIMIC` 共 17.5s（s09a–d）画面内标注；2026-12-30 对 32 拍 / 175.9s 新主成片（SHA `07cb3b40…`，37,126,975B）重跑 VXO `ingest + loss`（`vxo-loss/1.2`）：`L_VXO=0.0782`、`L_top=0.0540`、`L_bottom=0.1024`、`grade=healthy`、`gate=PASS`、`coverage=0.9955`、`E1-measured`；旧 30 拍 / 160.5s 读数 `0.0757` 对应旧 hash `e27204ab…`（`vxo-loss/1.1`），仅作历史记录；评审包 `final/zaoling-showcase-vxo-audit-20261228/final.mp4` 已同步为 175.9s 新主成片（SHA `07cb3b40…`））。2026-12-29 新增真板实拍 `04a_alert_board.mp4` / `04b_phone_push.mp4` / `05.mp4` 接入 s05a–c（警告（中）水渍 → 真飞书推送 → 设备旁确认在场 90s 内有效；非 danger）。2026-12-29 又新增真板语音模式实拍 `03.mp4` 接入 s05d（小灵唤醒 → 今天厨房怎么样 → 今天家里一切正常，不过灶台电线有点乱；最近话题 食材 16 样；用户先问再回答，不写成无条件主动播报），并新增真板任务挂起/恢复实拍 `07c_suspend_resume.mp4`（16.0s，去抖+视频/音频降噪）接入 s07b/s07c（真人「先停一下」→ 挂起徽标·第 1/5 步 → 真人「回来继续」→ 第 1/5 步·计时 10:00→9:41；拆 2×8.0s）。**F5 真板动态终稿仍 pending=1（真 danger 红屏/喊话 `04a_danger_board.mp4` 仍缺；04b/05 已补 warn 级真拍；03 与 07c 已接入）**；时间线/来源见 `docs/SHOWCASE-VIDEO-2026-12-28.md`，缺口与补拍见 `video/SHOTLIST.md`，镜头脚本见 `docs/DEMO-SCRIPT.md` |
| 项目说明 | 场景/用户/问题/闭环/创新点 | `docs/PROJECT.md`（3 技能厨房 Agent 口径）+ `docs/PITCH.md`；视频叙事见 `docs/CRO-SHOWCASE-VIDEO-2026-12-28.md` |
| 开源仓库 | 提示词+Skill+配置+日志样本 | **已公开**：<https://github.com/JaceHo/ZaoLing>（main；MIT `LICENSE`）；提交前复核公开 HEAD 与匿名 raw/视频 HTTP 200 |
| 事件日志 | 画面+判断+处置三件套 | `kitchen/events.py` 自动落盘（SHA-256 哈希链）；`scripts/golden_path_demo.py` chain ok(9)；2026-12-28 live 管理台记录页显示审计链 OK；远程控制本次真实写入 `remote_toggle/remote_mode/remote_blocked` 并有哈希（`docs/REMOTE-CONTROL-EVIDENCE-2026-12-28.md`） |
| 真机评测 | 识别链路实测数字 | `docs/EVAL.md` + `docs/METRICS.md`（自动生成真源）；板端 MAP p50 1.29s / max 1.62s；预筛 58.3–75.0%；12-28 刷新动态审计 1276 轮/160.1h（厨房/办公混合 unknown 20.38%；最近 24h 233 轮 unknown 10.73%）与新省电短测（sleep 0.25fps/CPU 15.41%/唤醒 552–616ms）；post-fix 362s clean soak；**真实厨房 6 场景标签化动态评测仍未完成；12-28 12:53 启动的 post-fix 24h soak 在 22:10–22:26 新感知部署窗被打断，23:13 聚合 verdict=FAIL（app_restarts=1 / stale_audit_samples=2885 / console_failures=4 / mem_avail_min_mb=5.1；原因含采样器自匹配与 stale 180s 口径缺陷），本轮作废重跑**；`board_soak.py` 采样器缺陷已修复（跳过自身/包装、stale 默认 420s、低光休眠不计 stale，19 单测通过），真板当前不可达待无部署窗重跑 24h，不写成已通过 |
| 远程控制证据 | 查看/控制/安全边界/截屏 | `docs/REMOTE-CONTROL-EVIDENCE-2026-12-28.md` + `data/remote_control_evidence_20261228.json` + `assets/demo/remote_control_board_20261228.jpg`（真实 640×480 截屏）；`docs/REMOTE-LOAD-BENCH.md` 保留三态 60s 负载与 30 分钟长稳未通过的历史 |
| 总复审 / 待办表 | 当前缺口与下一步 | `docs/SUBMISSION-READINESS-2026-12-28-R3.md`（2026-12-28 最新；旧 R2/R1 仅作历史快照） |

## 初审三条 → 证据映射（一个 Agent，3 个技能）

1. **硬件参与 · 模型贡献明确** → 松果 CAM 摄像头/触屏/麦克风/扬声器在真机主链路；板端部署真板验证；每次动作对应一条 V/o 判定或确定性状态机记录（巡检 + 烹饪 + 语音三技能共用一个 Agent，不是三个独立 App）。证据：`data/board_evidence.json`（`hostkind=board`）、`docs/METRICS.md`、`docs/MODEL-CONTRIBUTION.md`。
2. **场景具体 · 结果可验证** → 灶台哨兵（离开厨房 + 灶热 + 无人 → 宽限 → danger 三端动作，unknown 不假报 safe）+ 灶台私厨（三源食材池 → 163 道本地菜谱推荐 → 分步/计时/任务挂起恢复）+ 语音自由问答；事件逐条对得上 `events.jsonl` 哈希链，视频/文档同口径。当前缺口：02 号同帧三目标真板动态已补并接入 s03；warn 级真板告警/真实手机推送/设备旁确认（04a_alert_board / 04b_phone_push / 05）已补并接入 s05a–c；真板语音模式 `03.mp4` 已接入 s05d；仅剩 true danger 红屏/喊话 `04a_danger_board.mp4` 这一项 P0 镜头。
3. **过程可查 · 材料可复现** → 仓库含提示词/Skill/菜谱库/配置/单测 `tests/`；`scripts/claims_lint.py`、`metrics_report.py`、`coverage_report.py`、`review_packet.py` 一键复核；`docs/REVIEW-PACKET.md` 保留 F5 pending，不删项不造数。

## 提交前自检命令

```bash
cd ~/code/zaoling
/opt/homebrew/opt/python@3.12/bin/python3.12 -m pytest -q tests   # 全量测试（以实跑为准）
python3 scripts/claims_lint.py                                    # 0 违规才过
python3 scripts/metrics_report.py                                 # 刷新 docs/METRICS.md + data/metrics.json
python3 scripts/coverage_report.py                                # 163 道 / 82-82 / 20-20
python3 scripts/review_packet.py                                  # F5 pending=1 如实保留
python3 scripts/review_packet.py --strict                         # 补完真板动态终稿后必须 PASS
```

## 提交后动作

- 回执截图存 `~/cowork/scratch/pinecam-spark/`；
- 看板卡 `t_bc46ac5e` 更新为 submitted（附回执）；
- 通知老板：2 个工作日内反馈初审；若过初审 → 申请留板，同步案例传播。