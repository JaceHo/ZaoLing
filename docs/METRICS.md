# 灶灵 ZaoLing · 硬数字与口径清账（唯一真源）

> 由 `scripts/metrics_report.py` 自动生成；生成时间 2027-01-01 09:55:02。
> 对外材料（README / PITCH / 提交材料）不再手写散落计数，统一引用本页并由 `scripts/claims_lint.py` 守门。

## 1. 代码与测试

| 指标 | 数值 | 复算命令 / 说明 |
|---|---|---|
| 分支 / 提交 | `main` @ `0035f37` | `git rev-parse --short HEAD` |
| 全量 pytest 收集用例 | 2312 例 | `python3 -m pytest --collect-only -q`（以本机实测为准） |
| claims 口径守门 | `python3 scripts/claims_lint.py` | 禁词 + 必含口径 + 数字对齐 `data/metrics.json` |

## 2. 菜谱库与覆盖率（本地确定性检索）

| 指标 | 数值 | 复算命令 / 说明 |
|---|---|---|
| 菜谱总数 | **163 道** | `kitchen/recipes.json` 真值库（不靠大模型编步骤） |
| 菜谱库体积（仓库文件） | 151.8 KiB（155403 bytes） | `stat -f%z kitchen/recipes.json` |
| 常见食材池覆盖 | **82/82**（ratio=1.0，pass=True，underused=0） | `python3 scripts/coverage_report.py` |
| 演示高频食材 20 样 | **20/20** 均有 ≥2 道菜 | `python3 scripts/coverage_report.py` |

## 3. 板端运行实测（松果 CAM / maixcam2-943c）

| 指标 | 数值 | 口径说明 |
|---|---|---|
| 板端 App 进程 RSS | 110244 kB（约 107.7 MiB；HWM 111684 kB） | 完整 App（相机/视觉/UI/语音等）进程驻留，**不是**纯后台服务；不与竞品“管理后台 ≤30MB”直接对比（来源 `data/board_runtime.json`） |
| 板端菜谱库文件 | 85462 bytes（83.5 KiB） | `/maixapp/zaoling/kitchen/recipes.json` |
| 本地菜谱检索耗时 | 平均 26.57 ms · p50 23.83 ms · p95 43.7 ms（90 次） | 板端 `cooking.recommend` 确定性检索，不含 VLM/网络 |

## 4. 预筛节省率（真实板端 bench）

| 场景 | total | VLM analyzed | prefilter skipped | 节省率 | 来源 |
|---|---|---|---|---|---|
| bench | 12 | 5 | 7 | **58.3%** | `data/board_prefilter_bench.json` |
| stove_view | 12 | 3 | 9 | **75.0%** | `data/kitchen_real_prefilter_stove_view.json` |

> 预筛按 16×16 灰度帧差复用旧判定；省的是 VLM 调用次数，不是准确率承诺。

## 5. 板端 VLM（MAP）时延

| 指标 | 数值 | 说明 |
|---|---|---|
| MiniCPM-V-4.7-1B（板端 MAP） | p50 **1.29s** · max **1.62s** · 3/3 成功 | 含网络请求；来源 `data/map_latency.json` |

## 6. 闲时省电 / 快速唤醒（板端实测）

| 指标 | 数值 | 说明 |
|---|---|---|
| 唤醒首帧预览 | 触摸 156 ms · 语音 267 ms | 休眠中触摸/语音唤醒到预览刷新；来源 `data/board_power_test.json` |
| 降亮 / 熄屏背光 | 25.0 / 0.0（初始 49.47） | 熄屏时停止 UI 重绘与相机高频预览，语音监听保持 |
| 2026-12-28 新相机省电复测（sleep_fps=1） | 首帧唤醒 触摸 **552ms** / 语音 **616ms**；预览 fps active **3.36** → dim **1.19** → sleep **0.25**；CPU busy **26.78%** → sleep **15.41%** | 来源 `data/board_power_retest_20261228.json`；10.91s 短样本（2 轮 dim→sleep→触摸/语音唤醒）；CPU 是软件采样，不是瓦数 |
| 2026-12-30 默认 30/90s 省电复测 | 首帧唤醒 触摸 **563ms** / 语音 **621ms**；预览 fps active **3.75** → dim **1.93** → sleep **0.27**；CPU busy **34.83%** → dim **27.45%** → sleep **17.58%** | 来源 `data/board_power_retest_default30_90_20261230.json`；212.87s / 2 轮 / timed_out=false；默认 idle_dim_sec=30 / idle_sleep_sec=90；**非 24h、无瓦数** |

## 6.5 W2/W6 真板补测（2026-12-31 W2 严格采集；2027-01-01 W6 24h soak 已停未满）

| 指标 | 数值 | 说明 / 边界 |
|---|---|---|
| 历史巡检审计（W2） | 1616 条记录 / 1276 轮 / 160.1h；unknown 轮次率 **20.38%**；目标 unknown 率 14.14% | 来源 `data/board_dynamic_eval.json`（2026-12-28 刷新）；场景含厨房/办公桌混合（{"灶": 123, "厨房": 754, "桌面": 613, "线缆": 9, "办公": 21, "锅": 167}）；**仍不是真实厨房 6 场景标签化动态评测** |
| 历史预筛节省（W2） | 56 会话 / 10449 次目标 / 省 **38.7%** | `max_reuse_cap_seen=True`（旧历史会话多无 cap） |
| 历史相邻帧差（W2） | 902 对；动态占比 **24.9%**（阈值 6.0，p95=43.78） | 只输出聚合，不搬运照片；不代表真实厨房动态率 |
| 真实厨房 W2 严格采集（2026-12-31） | status **READY** · 72 帧 / 6 场景 × 12；risk_accuracy **0.7083** · unknown_rate **0.0** | 来源 `data/board_dynamic_eval_real_kitchen_strict_20261231.json`；明火离人 12 帧中 3 danger / 2 warn / 7 safe（漏报），板端俯拍沸腾段无可见白汽；**不写成通过** |
| 看门狗 kill -9 自恢复（W6） | **3.523s**（≤10s pass=True） | 来源 `data/board_watchdog_restart_test.json`；`write /tmp/run_app.txt + restart launcher` |
| soak pre-fix（发现问题） | verdict **FAIL** · 15 样本 · console 失败 14 | 看板每次重哈希全部历史照片导致线程堆积/OOM；见 `data/board_soak_pre_console_fix.json` |
| soak post-fix 基线（2026-12-23） | verdict **SMOKE** · 26 样本 · 294.14s · console 失败 0 | 来源 `data/board_soak.json`；294s 短测标 SMOKE，不冒充 24h |
| soak post-fix 最新（2026-12-27，clean 部署） | verdict **WARN** · 13 样本 · 361.95s · restarts None · console 失败 0 | 来源 `data/board_soak_postfix_20261227.json`；WARN 仅 `stale_audit_samples=3`（熄屏休眠设计）；**不是 24h 通过** |
| 24h soak 历史快照（2026-12-23） | verdict **PASS** · 11 样本 · 321.23s · console 失败 0 | 来源 `data/board_soak_24h_inprogress.json`；历史 5 分钟阶段快照，不是 post-fix 24h 终态 |
| post-fix 24h soak（2026-12-28 启动，23:13 快照） | verdict **FAIL** · 3639 样本 · 37184.48s · reasons `['app_restarts=1', 'stale_audit_samples=2885', 'console_failures=4', 'mem_avail_min_mb=5.1<50.0']` | 来源 `data/board_soak_24h_postfix_20261228_snapshot_2313_fail.json`；22:20–22:26 部署打断 + `find_pids` 自匹配 soak PID + stale 180s 口径不匹配新休眠 cadence，**本轮 FAIL 作废重跑，不写成通过** |
| 24h soak v2（2027-01-01 07:40:36 启动，18:00:58 停） | status **STOPPED（未满 24h）** · duration ~37208s（10h20m） · samples 3641 · app restarts 0 · console failures 0 · stale 0 | 来源板端 `/maixapp/zaoling/data/board_soak_24h_20270101_v2.json`；未满 24h，**不宣称 PASS**（板端汇总的 verdict=PASS 为脚本只拦 <300s 的误判）；旧 12-31 轮作废证据 `data/board_soak_24h_20261231_incident_2254.json` |

## 7. 声光电屏反馈规范

- 规范 cue 数：**9** 类（`wake, recognized, warn, unknown, danger, ack, mode_away, mode_home, timer_due`），详见 `docs/FEEDBACK-SPEC.md`；
- 同一 cue 统一映射：屏幕边框颜色/时长 + 补光灯脉冲 + 提示音 + 语音提示，并在对应 `audit_log` 记录 `meta.feedback`。

## 8. 管理台（可演示）

- 单文件 HTML + Python 标准库 HTTP：`python3 scripts/console.py --lan --port 8770`；
- Tab：今日看板 / 场景预设 / 菜谱与食材 / 通知与硬件 / 模拟灶灵；说明见 `docs/CONSOLE.md`。

## 9. 口径纪律

- **不写未实测数字**：旧文案里散落的历史测试收集数已清理，统一引用本页（`data/metrics.json` 为机器可读真源）；
- **营养数据**只做日常粗估（±30%），非医疗诊断/处方；
- **隐私口径**：板端视觉语义理解走 MAP，出网仅限推理帧与结构化事件，非连续录像；
- **语义口径**：away = 离开厨房/无人值守，不写成“离家”；旧语音口令「我出门了」仅作兼容输入保留。
