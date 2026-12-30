# 闲时休眠 / 省电 / 快速唤醒（POWER-SLEEP）

> 2026-12-22 真机实测：松果CAM `maixcam2-943c`（MaixCAM2，640×480 触屏）
> 原始数据：`data/board_power_test.json`；一键复测脚本：`scripts/board_power_bench.py`
> 代码：`kitchen/power.py`（纯状态机）、`kitchen/board_ui.py`（背光/渲染/主循环）、
> `kitchen/board.py`（`RealtimeCamera.set_power_eco`）、`scripts/board_run.py`（参数/env）

## 0. 这是不是一个竞赛胜点？

**是，但定位要准确：它是「产品化成熟度 + 硬件参与深度 + 安全不妥协」的加分项，不是单点技术首创。**

- 对复赛/终评的价值：评委看真实厨房常驻时，会问「屏幕一直亮、相机一直 4fps、放厨房真的能用吗？」。闲时休眠把 demo 从「一直亮的演示机」推进到「可以 24h 放厨房的产品」。
- 它同时证明硬件真参与：不是只调云 API，而是真的控制 **屏幕背光（Display.set_backlight）**、**辅助灯（maix.light.Light）**、**相机预览帧率（RealtimeCamera eco）**、**CPU/渲染负载**，并保留 **本地 ASR 语音唤醒 + 安全巡检**。
- 它不是「为了省电把安全关掉」：做菜计时/实时问答/TTS/相机识别等**正在进行的交互**不休眠；巡检告警、风险跃变、失败、触摸、语音口令、计时到点都会立即唤醒并上屏。持续同一风险（例如画面里一直有电线）只在首次告警时响铃/上屏，之后巡检继续后台盯着，不再每 20s 把屏幕锁死在 active；用户空闲后仍可按 idle 计时熄屏。
- 不会加分的场景：如果评委只按「本地模型权重/算法创新」打分，省电本身不加分；所以演示/答辩里应把它作为「三层本地+云架构与产品成熟度」的一页证据，而不是主线替代品。

## 1. 状态机（active → dim → sleep）

| 状态 | 触发（距离上次活动的空闲时间） | 屏幕 | 相机预览 | 音频/语音 | 巡检/安全 |
|---|---|---|---|---|---|
| `active` | 任意活动/告警/阻塞条件 | 标称背光（真机进入前实测 49.47） | 正常（launcher 0.25s ≈4fps） | ASR 常驻（默认） | 正常后台巡检 |
| `dim` | 默认 30s 无操作（`--idle-dim-sec`） | 背光降到 25 左右，画面仍可扫读 | 进入 eco（~1fps） | 保持 | 继续 |
| `sleep` | 默认 90s 无操作（`--idle-sleep-sec`） | 背光 0、跳过整屏 `render()`、辅助灯关闭 | 主线程重开相机到 **1fps 低帧待机**（`KITCHEN_CAMERA_SLEEP_FPS=1`，降亮时 8fps→熄屏 1fps→唤醒恢复 8fps；低光休眠跳过 live preview 刷新） | 默认保留 ASR 做语音唤醒（VAD 门控，静音/稳态噪声不跑 ASR）；可选 `--idle-sleep-audio` 暂停监听（仅触摸唤醒） | 继续巡检；静止画面按 60→90→…→300s 退避，熄屏 VLM 复判窗口 180s；仅结构变化/新告警唤醒 |

### 安全不变量（代码可核对）

1. `_power_block_reason()`（`kitchen/board_ui.py`）：只拦正在进行的交互（Omni/语音/菜谱忙碌、做菜会话、相机识别、TTS 队列/播放、退出交接）；环境风险/未确认告警不再永久阻止休眠。告警与风险跃变通过 `_user_activity()` 唤醒并重置空闲计时。
2. **休眠中巡检静默完成**：不唤醒屏幕、不渲染，只更新内存里的报告；本轮出现**新告警**（`patrol_alert_gate` 边沿门放行）或风险级别跃变才 `_user_activity()` 唤醒；同一持续风险不会每轮重复响铃/TTS/推送。
3. **第一下触摸只负责点亮**：暗屏/休眠时触摸上升沿先唤醒并 `continue`，避免盲触误触「确认退出/切模式」等按钮；唤醒后的下一次触摸正常操作。
4. **语音口令直接唤醒并处理**：主循环检测到 `voice_queue` 非空 → 先恢复背光与 eco 预览，再处理模式切换/做菜口令。
5. **退出兜底**：主循环退出时若仍在 dim/sleep，会先 `wake_screen()` 恢复背光并恢复音频监听，避免把黑屏留给 launcher。
6. **背光标称值保护**：进入 UI 时读取 `Display.get_backlight()` 作为恢复值；若上次异常退出留下 0，回退 100 防止唤醒仍黑屏。
7. **辅助灯恢复**：休眠前若 `maix.light.Light` 原本点亮，休眠时 `off()`，唤醒时 `on()`；原本关闭则不动（真机默认 `is_on=False, freq=10000`）。
8. **常驻服务边界**：`zaoling-console.service` 统一站（8770，管理台 + `/capture` 手机补拍）仍保持监听（手机补图是唤醒/补拍入口；旧 8765 独立服务已并入该站）；Omni 仅按需启动、休眠前必须退出（`_power_block_reason` 阻止休眠）；TTS 播报中/队列非空不休眠，休眠中无音频播放；关闭 ASR 可选 `--idle-sleep-audio`，此时触摸仍可唤醒。

## 2. 参数（CLI / 环境变量）

`scripts/board_run.py`（launcher 的 `board_app/main.py` 会加载 `map.env`，因此 env 也生效）：

| 参数 | 环境变量 | 默认 | 说明 |
|---|---|---|---|
| `--idle-dim-sec` | `KITCHEN_IDLE_DIM_SEC` | `30` | 降亮阈值秒；`--idle-sleep-sec 0` 时一并关闭 |
| `--idle-sleep-sec` | `KITCHEN_IDLE_SLEEP_SEC` | `90` | 熄屏休眠阈值秒；`0` 关闭整个闲时省电 |
| `--idle-sleep-audio` | `KITCHEN_IDLE_SLEEP_AUDIO=1` | 关 | 休眠时同时暂停常驻 ASR；默认保持 ASR 以便语音唤醒 |
| `--static-patrol-max-sec` | `KITCHEN_STATIC_PATROL_MAX_SEC` | `300` | 静止画面巡检间隔退避上限（从基准每 1 分钟 +30s，封顶 300s）；结构变化立即恢复基准 |
| `--sleep-vlm-max-age-sec` | `KITCHEN_SLEEP_VLM_MAX_AGE_SEC` | `180` | 熄屏（sleep）时预筛允许复用旧判定的最长秒数；`dim=120`、`active` 保持 60s |
| — | `KITCHEN_CAMERA_SLEEP_FPS` | `1` | 熄屏待机相机帧率；`0` 关闭重开（回到旧行为）；唤醒自动恢复 `8fps` |

> 设计取舍：厨房安全助手「快速唤醒」优先于极限省电，因此默认休眠保留 SenseVoice 监听与巡检；如现场需要更深省电，可开启 `--idle-sleep-audio`，此时触摸唤醒仍可用，语音唤醒不生效。

## 3. 真机实测（2026-12-22，`data/board_power_test.json`）

条件：停掉 launcher（其独占 VO），真实 `Display/Touchscreen/RealtimeCamera`；巡检用固定 safe 假分析隔离模型耗时；两轮完整 `dim→sleep→wake`（第一轮触摸唤醒，第二轮语音队列“巡检”唤醒）。
脚本：`scripts/board_power_bench.py --out /tmp/board_power_test.json`。

| 指标 | 实测 | 说明 |
|---|---|---|
| 背光（硬件回读） | `active 49.47 → dim 24.21 → sleep 0.0 → wake 49.47` | 真实 `Display.get_backlight()` 回读，两轮一致 |
| 唤醒后预览帧恢复延迟 | 触摸 **156ms** / 语音 **267ms** | 从触发唤醒到 `RealtimeCamera` 发布下一帧（真机 640×480 流） |
| 背光/UI 唤醒埋点 `wake_ms` | **0ms**（取整） | `wake_screen()` 调 `set_backlight` + `render()` 的同步耗时；亚毫秒级 |
| 预览帧率（相机 `seq` 估算） | active 约 **4.66fps**（样本 2.82/5.57/5.60） | eco 后约 **1.06fps**（发布间隔 0.25s→1.0s，读帧 sleep 0.02s→0.12s） |
| CPU 忙占比（`/proc/stat` 周期采样） | active 均值 **32.94%** → sleep 均值 **20.03%** | 同一脚本同一相机/轮询负载下；样本短（3 个 active 窗口 / 8 个 sleep 窗口），不是瓦数 |
| 唤醒路径 | 触摸 `power_wake reason=touch`、语音 `power_wake reason=voice` + `voice_mode_switch` | 两轮 `cycles=2`、`timed_out=false`、总耗时约 7.8s |
| 辅助灯 | 硬件存在（`maix.light.Light`，pin B25，初始关）；休眠关/唤醒恢复由单测覆盖 | 真机这只灯默认关闭，实测未点亮 |

> 诚实边界：**没有 USB 功率计/电流表，不写“省 X 瓦”**；CPU 忙占比是软件采样，不代表整机功耗；真机 bench 的巡检判定用 safe 假分析，真实 MAP/本地 VLM 耗时下休眠同样在 safe 后生效，但未做 1 小时长稳与真实厨房噪声下语音唤醒/误唤醒率统计。

## 4. 复现

```bash
# 1) 部署（仓库 → /maixapp/zaoling）
PINECAM_SSH=root@camai ./scripts/deploy_qa.sh --apply

# 2) 停 launcher（独占显示/VO），跑真机省电 bench，再恢复 launcher
ssh camai 'systemctl stop launcher.service'
ssh camai 'cd /maixapp/zaoling && python3 scripts/board_power_bench.py --out /tmp/board_power_test.json'
scp camai:/tmp/board_power_test.json data/board_power_test.json
ssh camai 'systemctl start launcher.service'

# 3) dev 单测
pytest tests/test_power_sleep.py -q
```

日常板端运行默认启用 30s 降亮 / 90s 熄屏；关闭：`KITCHEN_IDLE_SLEEP_SEC=0`；演示想快速看到效果：`--idle-dim-sec 3 --idle-sleep-sec 6`。

## 5. 埋点（`ui_events.jsonl`）

- `power_dim{idle_s, backlight, eco}`
- `power_sleep{idle_s, backlight, eco, audio_paused, asr_wake}`
- `power_wake{reason, from_state, wake_ms, backlight}`，`reason ∈ touch|voice|patrol_alert|patrol_risk|patrol_failed|cook_timer|blocked|loop_exit`
- `patrol_cadence{tier, interval, static_age_s, ...}`：静止退避时 `tier` 为 `sleep_static` / `dim_static`
- `patrol_low_light_enter` / `patrol_low_light_wake`：巡检页低光休眠进入/唤醒；`patrol_bg_low_light_skip`：后台巡检（烹饪/复盘/语音页）遇暗帧只跳过本轮，不冻结实时台面
- `patrol_low_light_manual_skip`：手动巡检请求遇暗帧跳过（不把噪点当结论）
- `patrol_vlm_window{max_reuse_sec, base_reuse_sec, power}`：按 active/dim/sleep 动态设置 VLM 复判窗口（60/120/180s）
- `ambient_motion_wake{raw_diff, ...}`：仅结构变化触发；纯亮度变化不再误唤醒
- `ambient_motion_wake` 采样与巡检质量门统一使用 `signature_diff_illumination`（二次全局亮度映射残差；平坦/全黑/全白回退原始帧差）

## 6. 后续可补强（不冒充已做）

- 2026-12-24 负载优化（详见 `docs/BOARD-LOAD-OPT-2026-12-24.md`）：持续隐患跨轮边沿告警（600s 才重复一次）、允许持续风险空闲熄屏、相机读帧 8fps→~3fps / eco ~1fps、常驻 ASR 静音/稳态噪声 VAD 门控、审计增量刷新与周期 `gc.collect()`。
- 加 USB 功率计测整机瓦数/电流（active/dim/sleep 各 10 分钟）。
- 真实厨房 24h 长稳：统计误报告警导致无法休眠的时长占比、语音唤醒成功率/误唤醒率。
- `--idle-sleep-audio` 的唤醒延迟与 ASR 重新监听耗时（当前只测了链路暂停/恢复，未做真机声学唤醒盲测）。
- 把「闲时省电」写进 3 分钟演示脚本：哨兵待机 → 屏幕渐暗/熄灭 → 掌上触摸 0.2s 内亮屏（或语音口令唤醒）→ 巡检告警强制点亮。


## 7. 相机常开能效（2026-12-28）

厨房真正需要高帧率画面的时间很短，大部分时间是静止画面或只有光照变化；目标是**不靠牺牲安全来省电**，按 always-on 分级唤醒思路做：

| 层级 | 实现 | 行为 |
|---|---|---|
| 低功耗待机域 | 相机休眠重开 1fps（`RealtimeCamera.sleep_fps=1`） | 熄屏时传感器/ISP 从 8fps 降到 1fps，唤醒或告警再切回 8fps；主线程内完成释放+重开，避免跨线程冲突 |
| 光照鲁棒变化检测 | `signature_diff_illumination`（16×16 灰度二次多项式亮度拟合残差） | 开关灯/云影/曝光变化不触发 `ambient_motion_wake`，不重跑 VLM；人物/物体结构变化残差大仍正常触发；黑屏/遮挡/全白回退原始帧差，防把黑屏当同画面 |
| 静止退避 | `adaptive_static_interval` | 巡检间隔从 20s 基准起，静止每 1 分钟 +30s，封顶 300s；有结构变化立即恢复基准 |
| 按状态拉长 VLM 复判窗口 | `PrefilterState.max_reuse_sec` | active 60s / dim 120s / sleep 180s；静止同画面不反复烧云调用 |
| 熄屏/巡检页低光跳过预览 | `low_light_sleep` 时跳过巡检页 live preview 快通道与 `live_interval` 刷新；烹饪页保留实时台面与识别 | 夜间满屏噪点帧不再反复解码/渲染；后台巡检看到暗帧只写 `patrol_bg_low_light_skip` 并跳过本轮，不把全局 UI 置为低光休眠，避免烹饪页/语音页被冻结 |
| 主循环降频 | sleep 空闲轮询 `0.05s → 0.10s` | 进行中交互仍保持 0.05s 响应 |

### Online SOTA 对照（设计依据，不是宣称本机实现）

- Synaptics Edge AI 2024：always-on 低功耗域只跑 VAD/画面变化检测，确认事件才唤醒高功耗阶段（[E1W09_Mital_Synaptics_2024.pdf](https://www.edge-ai-vision.com/wp-content/uploads/2024/07/E1W09_Mital_Synaptics_2024.pdf)）。
- IEEE 2025 always-on CIS：超低功耗 2.67mW@10fps 感测 + 片上 DNN，检测到目标再启高分辨率主处理器；采用风车边缘特征抗光照变化（[IEEE 11224711](https://ieeexplore-qa.ieee.org/document/11224711/footnotes)）。
- arXiv 2608.23192：事件相机 always-on 触发，RGB/YOLO 只在视觉触发后启动，222µW 基线 / 1% 活动率续航 3 个月（[PDF](https://arxiv.org/pdf/arXiv:2608.23192.pdf)）。
- 微光集电 MIS80W1 AOV：LP1 移动检测过滤光线变化/微小运动，LP2 AI 二次唤醒；支持 1fps 低帧率定时唤醒（[产品文档](http://www.imagedesign.com.cn/newproduct/186.html)）。
- 光照不变运动检测：用光照不变量/残差抑制全局光照误报（[IET Image Processing 2013](https://ietresearch.onlinelibrary.wiley.com/doi/full/10.1049/iet-ipr.2013.0169)）。
- BINUS 低功耗监控相机 sleep mode：开启休眠较不休眠约省 37.5% 能耗，唤醒约 1.414s（[论文](https://journal.binus.ac.id/index.php/commit/article/download/13748/5675)）；EZVIZ AOV 电池相机按预设间隔抓帧生成延时、检测活动再切正常速率（[EZVIZ HB8 Lite](https://www.ezviz.com/id/product/hb8-lite-kit/278531)）。

### 真机观测（2026-12-28，maixcam2-943c，无功率计）

部署后进程 PID 211403 日志已确认：进入 `power_sleep` → `patrol_vlm_window max_reuse_sec=180` → `patrol_cadence tier=sleep_static interval=90 static_age_s=91.7`；`power_wake from_state=sleep wake_ms=746 reason=patrol_alert`。同一 board CPU 忙占比采样：

| 指标 | 旧版 sleep 基线 | 新版 sleep（1fps 重开 + 静止退避） | 变化 |
|---|---|---|---|
| `ISP_RUN_0` 线程 | 79 ticks/5s ≈ 15.8% 单核 | 79 ticks/15s ≈ 5.3% 单核 | 约 -66% |
| 主要线程合计 | ≈ 37.6 ticks/s | ≈ 26.7 ticks/s | 约 -29% |

> 诚实边界：这是 CPU 线程 ticks/忙占比，不是整机瓦数；无 USB 功率计不写“省 X 瓦”。后续二次重启应用时触发过 Maix `AX_POOL` 池耗尽（历史/反复重启遗留）；根因与根治已在 [AX_POOL-LEAK-FIX-2026-12-28.md](AX_POOL-LEAK-FIX-2026-12-28.md) 记录并在真板完成 3 轮正常重启 + 2 轮 SIGKILL 验证，常驻池稳定 20/64。

### 新省电逻辑真板量化复测（2026-12-28 12:52:34，maixcam2-943c）

`scripts/board_power_bench.py` 已补 `--sleep-fps`（默认 1）与 `sleep_preview_fn=cam.set_power_sleep`，按 active/dim/sleep 状态聚合 UI 预览 FPS 与进程 CPU jiffies；在真板停 `launcher.service` 后短跑 2 轮 dim→sleep→触摸/语音唤醒并恢复 `launcher.service`。2026-12-30 又补了一次**默认参数 30/90s** 真板长测（`data/board_power_retest_default30_90_20261230.json`）：212.87s / 2 轮 / `timed_out=false` / 触摸+语音均唤醒，预览 3.75→1.93→0.27fps、CPU 34.83→27.45→17.58%、首帧唤醒 563/621ms；仍非 24h、无瓦数。原始数据：`data/board_power_retest_20261228.json`（旧 2026-12-22 基准保留在 `data/board_power_test.json`）。

| 指标 | 复测值 | 说明 |
|---|---|---|
| bench 配置 | `idle_dim_sec=1.2`、`idle_sleep_sec=2.2`、`camera_sleep_fps=1`、`sleep_interval=3.0s`、正常 `0.25s`、eco `0.5s` | 为短测压缩了 dim/sleep 进入时间；**不是默认 30s/90s 口径** |
| 运行结果 | `loop_elapsed_s=10.91`，`timed_out=false`，`cycles=2`，`touch_woke=true`，`voice_woke=true` | 短窗口 2 轮唤醒闭环 |
| 预览刷新 FPS 估计 | active **3.36** → dim **1.19** → sleep **0.25**（eco 0.41） | UI 主循环实测刷新；sleep 下相机按 1fps 重开、预览按 3s 轮询刷新，非 1fps 整屏重绘 |
| 进程 CPU 忙占比（jiffies 采样） | active **26.78%** → dim **26.04%** → sleep **15.41%**（eco 17.24%） | 软件采样，不是整机瓦数；无 USB 功率计 |
| 唤醒首帧预览 | 触摸 **552ms** / 语音 **616ms**；`wake_ms` 400 / 354ms | 较 2026-12-22 旧基线（156 / 267ms）变慢约 0.3–0.4s：这是熄屏相机 1fps 重开的真实代价；换得 sleep 预览刷新/CPU 更低 |
| 背光 | dim 25.0 / sleep 0.0 / wake 49.47 | 与旧基线一致 |

> 边界：10.91s 短测只验证新相机 1fps 重开、状态切换与触摸/语音唤醒闭环，**不是 24h 长稳**；12-28 12:53 启动的 24h post-fix soak 已在 23:13 判 FAIL 且因 22:10–22:26 新感知部署打断 + 采样器自匹配/stale 180s 口径缺陷作废，`board_soak.py` 采样器已修复（跳过自身/包装、stale 默认 420s、低光休眠不计 stale，19 单测通过），真板当前不可达，待可达后无部署窗重跑 24h（详见 `docs/EVAL.md`/`docs/SUBMISSION-READINESS-2026-12-28-R3.md`）；纯光照变化不误唤醒、长稳与 30s/90s 默认参数仍以长测和单测为准；拿到功率计数据前不写瓦数。

### 单测

```bash
/opt/homebrew/bin/python3.12 -m pytest -q tests/test_camera_energy_efficiency.py tests/test_prefilter.py tests/test_patrol_cadence.py tests/test_power_sleep.py tests/test_night_low_light_sleep.py tests/test_live_preview_smooth.py tests/test_patrol_transient_timeout_recovery.py tests/test_board_load_optimization.py tests/test_live_preview_camera.py tests/test_social_ux_preview.py tests/test_board_ui.py
```
