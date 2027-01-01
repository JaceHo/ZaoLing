<p align="center">
  <img src="assets/brand/zaoling-icon-animated.gif" width="112" height="112" alt="灶灵 ZaoLing 动态图标（与板载 launcher 同一个 Lottie 动画）"/>
</p>

<h1 align="center">灶灵 ZaoLing</h1>

<p align="center"><strong>多功能厨房 Agent，巡检、烹饪、语音助理。灶灵，您的家庭厨房智能助理。</strong></p>
<p align="center">松果 CAM 上的多功能厨房 Agent · 巡检 / 烹饪 / 语音助理 · MiniCPM 火种计划 S2 · 智能硬件赛道</p>
<p align="center"><sub>Multi-purpose kitchen agent: patrol, cooking, and voice assistant. ZaoLing, your smart home-kitchen assistant — safety patrol, cooking guidance, and voice Q&A.</sub></p>

> **灶灵是松果 CAM 上的多功能厨房 Agent：巡检、烹饪、语音助理——安全巡检，烹饪教学，语音问答；语音问答后会自动回到进入前的模式，电磁炉也能用。**
> 一块 640×480 触屏的松果 CAM，把「看 → 判 → 做 → 留痕」跑成真机闭环：
> **MiniCPM-V 看画面 → 在家/离开双状态时序状态机做决策 → 语音 / 屏幕 / 推送执行 → SHA-256 哈希链留痕。**
> 看不清或断网不猜：报 `unknown` 转人工，绝不假报 `safe`。

<p align="center">
  <a href="assets/demo/board_side_safe_raw_20270101.jpg"><img src="assets/demo/board_side_safe_raw_20270101.jpg" width="46%" alt="真实现场侧拍：灶灵松果 CAM 实物板显示「安全·今天家里一切正常」，灶台、水槽、人在场三项均为 OK"/></a>
  &nbsp;
  <a href="assets/demo/board_cook_walnut_raw_20270101.jpg"><img src="assets/demo/board_cook_walnut_raw_20270101.jpg" width="46%" alt="真实现场实拍：灶台私厨已确认 17 种食材并推荐「琥珀核桃仁」，食材齐·可直接做，可点开始教学"/></a>
</p>
<p align="center"><sub>左 · 2026-12-30 原始手机录像抽帧（侧面实拍真板，巡检安全态：安全·今天家里一切正常 + 三项 [OK]）；右 · 2026-12-29 原始手机录像抽帧（灶台私厨真实场景：已确认 17 种食材 → 推荐 4 道，琥珀核桃仁 食材齐·可直接做）。两图均为原片实拍画面 4:3 裁切 + 2× 放大，无生成内容；点击看原图，更多真机界面与溯源见 <code>assets/demo/</code> 与 <a href="docs/README-IMAGE-AUDIT-2026-12-31.md"><code>docs/README-IMAGE-AUDIT-2026-12-31.md</code></a>。</sub></p>

## 快速入口

| 想先看什么 | 入口 |
|---|---|
| 179 秒真机演示 | [video/zaoling_showcase_20261230_final.mp4](video/zaoling_showcase_20261230_final.mp4)（31 拍 · 1080p · 0 拍 MOTION MIMIC） |
| 评委 3 分钟上手 | [docs/JUDGE-QUICKSTART.md](docs/JUDGE-QUICKSTART.md) — 评审路径、真板只读验收、证据索引 |
| 5 分钟本地复现 | [5 分钟快速复现](#5-分钟快速复现) — 黄金路径、口径守门、全量测试 |
| 数字与边界真源 | [docs/METRICS.md](docs/METRICS.md) · [docs/EVAL.md](docs/EVAL.md) · [docs/PITCH.md](docs/PITCH.md) |
| 当前投稿状态 | [docs/SUBMISSION-READINESS-2027-01-01.md](docs/SUBMISSION-READINESS-2027-01-01.md)（唯一状态真源） |
| 版本变更 | [CHANGELOG.md](CHANGELOG.md)（v21 当前终稿） |

| 项 | 内容 |
|---|---|
| 赛事 | MiniCPM 火种计划 S2 · 智能硬件赛道（2026.12.11–2027.01.15；计划 2027-01-10 前提交） |
| 硬件 | 松果 CAM AI 开发板（摄像头 / 640×480 触屏 / 麦克风 / 扬声器 / 按键） |
| 当前状态 | 真板已部署验收（`maixcam2-943c`，`qa` profile）；**终稿视频 v22 已封版**（179.163s / 31 拍 / 39,717,814B / SHA-256 `9db0d106…`）；**W6 24h soak 已按本人决定停（约 10h20m，未满 24h，不宣称 PASS）**；**投稿问卷待本人提交** |
| 仓库与许可 | 公开仓库 [JaceHo/ZaoLing](https://github.com/JaceHo/ZaoLing) · MIT（[`LICENSE`](LICENSE)） |
| 硬数字唯一真源 | [`docs/METRICS.md`](docs/METRICS.md)（`scripts/metrics_report.py` 自动生成；本页不手写散落计数） |

## 它是什么

灶灵把一块 **松果 CAM** 变成厨房里的现场 Agent：不靠连续录像，也不把判断丢给一个黑盒回答，而是让 **模型负责理解、程序负责规则、硬件负责现场**：

- **安全巡检 · 灶台哨兵**：语音/定时触发 → 同一帧看灶热、灶具、人在场 → 在/离开双状态时序状态机 → `safe → warn → danger` 分级动作（屏幕、语音喊话、手机推送、可扩展联动）→ 事件写 SHA-256 哈希链。
- **烹饪教学 · 灶台私厨**：台面拍一下 + 手机/板载补拍冰箱 → 食材池确认 → 本地菜谱库推荐 → 分步语音/步骤卡/计时；支持换一道、替代食材提示、任务挂起/恢复；确认开饭才记饮食。
- **语音问答 · 自由问答**：小灵唤醒，自动带入当前页面、菜品、步骤、食材、计时、巡检结果、家庭口味与最近记录；主屏保留实时画面；约 25s 空闲自动回进入前的模式。
- **管理台与手机端**：`capture` = **手机拍照补食材**（拍冰箱/橱柜/台面 → 记入食材本）；`control` = **远程运维**（管理台「远程控制」Tab 与手机 `/control` 同一套通道），支持省电刷新（关闭仅 5 秒最小心跳，0 截屏 / 0 轮询）、**能随时关闭、5 分钟没操作也能自动关闭**；仅私网可用，点画面即点板端，远程不能确认在场。

**细节设计：** 切页不脱岗（烹饪、复盘、语音期间后台巡检继续，复用主线程实时台面帧）；闲时省电（默认 30s 降亮 / 90s 熄屏，熄屏相机重开到 1fps，静止画面自适应退避至 300s、VLM 复判窗口拉长到 180s，触摸/语音/告警/计时秒级恢复）；可解释、可删除（`model_contrib` 记录每轮视觉/预筛/本地 CV/音频接口的贡献；四类记忆本地存储、哈希链可验、可清空；不保存原始音频/连续视频）。

## 30 秒看懂：对齐官方初审与终评口径

| 官方口径 | 灶灵给出的答案 | 可复算证据 |
|---|---|---|
| 硬件真参与 | 松果 CAM 摄像头、触屏、麦克风、扬声器全部在真机主链路里；板端部署 + 真机巡检/做菜/省电/自恢复实测 | `data/board_evidence.json`（`hostkind=board`）、[docs/EVAL.md](docs/EVAL.md)、`scripts/board_preflight.py` |
| 模型贡献明确 | **MiniCPM-V 4.7-1B** 逐帧判定 → 结构化 JSON → 状态机后续动作；**MiniCPM-o** 语音模式实时问答；**VoxCPM2** 播报；支持 **LAN 本地 MiniCPM-V 4.7-1B**；`model_contrib` 逐轮记录 | `kitchen/vision.py`、`kitchen/state.py`、[docs/MODEL-CONTRIBUTION.md](docs/MODEL-CONTRIBUTION.md)、`data/lan_local_vlm_board.json` |
| 场景具体、结果可验证 | 两个黄金闭环：**灶台哨兵**（人不在 + 灶热 → warn → danger → 喊话/推送）+ **灶台私厨**（盘点 → 确认 → 推荐 → 分步/计时） | `scripts/golden_path_demo.py`、`scripts/board_run.py`、[docs/EVAL.md](docs/EVAL.md) |
| 过程可查、材料可复现 | 公开仓库 / 测试与数字真源 / 口径守卫 / 评审证据包 / 原始失败证据保留 | [docs/METRICS.md](docs/METRICS.md)、`scripts/claims_lint.py`、[docs/REVIEW-PACKET.md](docs/REVIEW-PACKET.md) |
| 终评 · 成熟度与质量 | 板端 MAP p50 1.29s / max 1.62s；预筛省 58.3–75.0%；看门狗 3.523s 自恢复；真实厨房 W2 72 帧严格采集 READY（accuracy 0.7083，漏报如实披露）；默认 30/90 省电复测 212.87s；W6 长稳仅按约 10h20m 连续运行披露（未满 24h，不宣称 PASS）；断网 → unknown | [docs/EVAL.md](docs/EVAL.md)、[docs/METRICS.md](docs/METRICS.md)、`data/board_watchdog_restart_test.json`、`data/board_power_retest_default30_90_20261230.json` |
| 终评 · 传播与创新 | 一句钩子「多功能厨房 Agent，巡检、烹饪、语音助理；灶灵，您的家庭厨房智能助理」；机制「离画框 ≠ 离开厨房」；「先盘点后推荐」；「unknown 不猜」；哈希链证据 | [docs/PITCH.md](docs/PITCH.md)、[docs/DEMO-SCRIPT.md](docs/DEMO-SCRIPT.md)、`video/` |

## 真机实测（摘要）

| 指标 | 数值 | 口径与边界 |
|---|---|---|
| 板端 MAP MiniCPM-V-4.7-1B | **3/3 成功，p50 1.29s，max 1.62s** | 含网络请求；`data/map_latency.json` |
| 预筛省 VLM 调用（真实厨房静态） | **12→5（58.3%）** · **12→3（75.0%）** | 16×16 帧差复用旧判定；`data/board_prefilter_bench.json` / `data/kitchen_real_prefilter_stove_view.json` |
| 真实厨房 W2 严格采集（2026-12-31） | **6 场景 × 12 帧 = 72 帧 READY；板端 qa VLM risk_accuracy=0.7083 · unknown_rate=0** | 明火离人 12 帧中 3 danger / 2 warn / 7 safe（漏报）；板端俯拍沸腾段无可见白汽（用户确认妥协）；**不写成通过**；`data/board_dynamic_eval_real_kitchen_strict_20261231.json` |
| 看门狗 `kill -9` 自恢复 | **3.523s 恢复（≤10s）** | 写 `/tmp/run_app.txt` + 重启 launcher；`data/board_watchdog_restart_test.json` |
| 默认 30/90s 省电复测（2026-12-30） | **212.87s / 2 轮**；预览 fps 3.75→1.93→0.27；CPU 34.83→27.45→17.58%；首帧唤醒 563/621ms | 无功率传感器，不写瓦数；`data/board_power_retest_default30_90_20261230.json` |
| 本地菜谱检索 | **本地菜谱 163 道；82/82 食材池；板端检索平均 26.57ms / p95 43.7ms** | 确定性检索，不含 VLM/网络；[docs/METRICS.md](docs/METRICS.md) |
| 长稳 soak（W6） | **已按本人决定停止，未满 24h**（连续 10h20m：0 重启 / 0 管理台失败 / 0 stale） | 不宣称 24h PASS，初审不阻塞；如终评要 24h 长稳需重新完整跑满；状态见 [docs/SUBMISSION-READINESS-2027-01-01.md](docs/SUBMISSION-READINESS-2027-01-01.md) |
| 全量质量门禁 | `pytest tests/ -q` · `claims_lint.py` · `coverage_report.py` · `review_packet.py` | 收集/通过数与复算命令统一指向 [docs/METRICS.md](docs/METRICS.md) 与 [docs/REVIEW-PACKET.md](docs/REVIEW-PACKET.md) |

## 架构：模型负责理解，程序负责规则，硬件负责现场

```
松果 CAM 640×480（摄像头 / 触屏 / 麦 / 扬声器 / 按键）
  采集
   ├─ 16×16 帧差预筛：静止帧复用旧判定；max_reuse_sec=60 到期强制重判
   ├─ 本地 SenseVoice ASR + YOLO11 Pose 人在场旁证
   └─ MiniCPM-V 4.7-1B（MAP 或 LAN 本地）→ 结构化 JSON（灶热 / 器具 / 人在场）
  理解与表达
   ├─ 语音模式：自由问答（MiniCPM-o 实时问答，主屏右栏助手，连续追问）
   ├─ VoxCPM2 播报（TTS 持久缓存 + 本地提示音兜底）
   └─ 本地菜谱库 163 道 + 营养粗估（确定性检索；模型只做表达，不编步骤）
  决策与留痕（确定性）
   ├─ 双模式时序状态机：away / home × 灶热 × 人在场 + 30s / 60s 宽限
   ├─ 全局告警条 / 语音 / 推送 / 可扩展联动；事件 SHA-256 哈希链 JSONL
   └─ 四类记忆本地闭环：factual / working / episodic / procedural（无向量库）
  呈现与交互
   └─ 640×480 触屏 UI · 8770 管理台 + /capture 手机补拍 · 飞书/Server酱/WxPusher
```

三条职责红线（也是所有演示与文档遵守的边界）：

1. **生成归模型，规则归程序**：自然语言理解、画面判断交给 MiniCPM；时间宽限、状态机、份量核算、哈希链、隐私删除由确定性代码负责。
2. **模型可以很近，但不替人签字**：告警确认、营养记账、手机远程确认都保留人确认；`unknown` 不猜、不强行补一个结果。
3. **先本地、可降级**：视觉可走 LAN 本地 MiniCPM-V；断网时状态机继续计时，屏幕/提示音本地告警，事件 `unknown` 转人工；不伪造 `safe`。

## 两个黄金场景

### 1) 灶台哨兵：离开厨房 + 灶热 + 无人

| 信号 / 条件 | 状态与动作 |
|---|---|
| `person_present` 在画面中可见 | **safe**（最高优先级：视觉是实时信号，模式是陈旧标签） |
| `away + 灶热 + 无人` | `warn`，留 **30s** 折返宽限；超窗升 `danger` → 语音喊话 + 屏幕 + 手机推送 |
| `home + 灶热 + 无人` | `warn`，留 **60s** 未归宽限；超窗升 `danger` |
| VLM 失败 / 解析失败 / 断网 | **`unknown` 转人工**，屏幕与提示音本地兜底；绝不假报 `safe` |
| 「我在这里」/ 设备旁触屏确认 | 确认窗口内降级 `safe`（人在环路；手机远程确认规划中） |

> `away` = 离开厨房 / 无人值守；旧语音口令「我出门了」仅作输入兼容保留。设计背景：NFPA 2017–2021 年均，烹饪火灾占住宅火灾 49%、死亡 18%，其中约 48% 与无人看管相关。

### 2) 灶台私厨：先盘点，后推荐，再开火

```
拍一下（固定机位台面帧 + 手机/板载补拍冰箱多帧合并）
  → 食材池确认（可语音增删）
  → 本地菜谱库检索推荐 2 道（推荐先于拿菜，不马后炮）
  → 分步语音 + 640×480 步骤卡 + 计时；可打断：下一步 / 重复 / 换一道 / 换一道类似的
  → 做完确认「开饭 / 记一下这顿」→ 粗估营养 → 缺口推荐下一顿
```

- 推荐态说「换一道类似的 / 换个差不多的 / 还有类似的吗」：普通 dict 关系索引按食材/标签重叠轮换（最多 5 轮；做菜中不静默换菜；写审计链）。
- 说「没有西红柿怎么办 / 西红柿可以用什么代替」：只给同食材组共现替代提示（「本地菜谱搭配建议，不是营养等价」），不改食材池、不改步骤文字。

## 它和普通菜谱 App / 通用语音助手有什么不同

| 常见形态 | 灶灵的做法 |
|---|---|
| 通用语音助手：回答完就结束 | MiniCPM 判定 → 状态机 → 语音/屏/推送动作 → 哈希链审计；每轮 `model_contrib` 可查 |
| 菜谱 App：单次推荐 | 台面感知 → 食材池确认 → 推荐 → 分步/计时 → 饮食记忆 → 缺口推荐；做菜中切页安全巡检不脱岗 |
| 普通摄像头：连续录像 / 只记录 | **非连续录像**：只在判定时刻抓单帧；本地状态机决定动作；`unknown` 不猜；原始视频不入公开仓 |
| 通用 Agent 记忆：上向量库 | 四类记忆用紧凑对象/规则/哈希链；常做菜 14 天半衰期、动作记忆只存聚合计数、按页面裁剪可行动作，无需向量数据库 |

## Agent Harness 与四类记忆（dev 已验证）

既有确定性模块外只有一层薄 `KitchenAgentHarness`：`SessionContext` 汇总页面/模式/风险/当前菜与步骤/食材池/档案/今日粗估/偏好/经验摘要；动作注册表统一 `start_cook / cook_next / log_meal / gap_recommend / acknowledge_alert / verify_visual / remember_experience`，每轮 `observe → decide → act → verify → remember`。

- **factual**：忌口偏好与家庭档案；**working**：SessionContext / CookSession；**episodic**：`diet_log.jsonl` + append-only `experience_log.jsonl`（SHA-256 链、0600、可清空）；**procedural**：`recipes.json`。
- **按需视觉验证**：只在步骤切换、用户说完成、巡检风险变化时触发后台单飞 VLM；失败/缺帧诚实返回 skipped/error，不伪造确认。
- **经验记忆**：常做菜按 14 天半衰期加权（偏好变化 90 天窗口 + 30 天半衰期），只截断派生视图、不改 append-only 哈希链；Action Memory 从审计与 UI 事件派生聚合计数，只存聚合、不存原文/音频/照片。
- **关系索引**：`kitchen/relation_index.py` 普通 dict（食材→菜、标签→菜、共现计数），158 道规模启动构建 <50ms、单次查询 <5ms（评测见 `scripts/relation_eval.py`；当前菜谱库为 163 道）。细节见 [`docs/HARNESS-MEMORY.md`](docs/HARNESS-MEMORY.md)。

## 演示视频（178 秒）

▶ **[打开终稿视频 `video/zaoling_showcase_20261230_final.mp4`](video/zaoling_showcase_20261230_final.mp4)**

- **规格**：179.163s / 31 拍 / 1920×1080 @ 24fps / 39,717,814B / SHA-256 `9db0d10640a9841a78b716d74569fff5e0ea5ad7e691470a709c2941a8d553bd`
- **真实素材**：0 拍 MOTION MIMIC；14 拍真实交互人声 + 1 拍真板画面/环境声 + 16 拍 Edge-TTS 旁白；仅用户语音匿名化（累计 ~1.21×），小灵/板端回答保留原声（1.0×，不做音高/共振峰变调）
- **内容**：三个本事（安全巡检 / 烹饪教学 / 语音问答）→ 管理台/补食材/远程运维 → 巡检（安全巡检）→ 烹饪（烹饪教学）→ 语音（语音问答，问完自动回进入前模式）→ 证据链 → 架构 → 品牌片尾
- **当前版本**：v22（s09d 演示清理：只呈现「语音问答完，自动回原模式」单一正向信息卡 + v21 开头两拍重设计：s01a 5.76s 真实厨房全幅海报钩子，口播「多功能厨房 Agent，巡检、烹饪、语音。三技能助理。」5.64s；s01b 5.9s「三样本事，各管一件事」+ 三张真板证据卡，口播「巡检看安全，烹饪管一餐；语音随时问，问完就回原模式。」5.69s；片尾 slogan「灶灵，您的家庭厨房智能助理」3.00s、s12b 4.5s 唯一 CTA 不变；全片 31 拍 / 179.163s）；VXO `L_VXO=0.0899`（healthy / gate PASS / 显式主蓝图）

## 5 分钟快速复现

要求：Python 3.12；macOS 一键脚本，Linux 可按下面手工命令运行（真板为松果 CAM，SSH 别名 `camai`）。

```bash
git clone https://github.com/JaceHo/ZaoLing.git
cd ZaoLing
./scripts/dev_setup.sh --full        # macOS 一键：本地模型 + 环境检查 + 全量测试 + 两条演示
```

等价手工（缺 pytest/Pillow/PyYAML 时用 `./scripts/dev_setup.sh` 或 Python 3.12 解释器）：

```bash
python3 scripts/claims_lint.py        # 对外口径守卫
python3 scripts/golden_path_demo.py  # 黄金路径：判定→动作→断网 unknown→哈希链
python3 scripts/journey_demo.py      # 用户旅程演示
python3 scripts/review_packet.py     # 评审证据包 docs/REVIEW-PACKET.md（--strict 终闸）
pytest tests/ -q          # 全量测试；数字以 docs/METRICS.md 与现场输出为准
```

**真机 qa 一轮冒烟**（板在线时）：

```bash
ssh camai 'cd /maixapp/zaoling && KITCHEN_ENV=qa \
  python3 scripts/board_run.py --env-file /root/.config/zaoling/map.env \
  --rounds 1 --targets stove,sink,person --no-push'
```

**LAN 本地 MiniCPM-V（不依赖 MAP 云）**：

```bash
python3 scripts/lan_local_vlm.py serve --port 18081
ssh camai 'cd /maixapp/zaoling && KITCHEN_ENV=qa \
  MAP_API_BASE=http://<mac-lan-ip>:18081/v1 MAP_MODEL=MiniCPM-V-4_7-1B-Q4_K_M.gguf \
  python3 scripts/board_run.py --rounds 1 --targets stove,person --no-push'
```

**板端一键部署**（后端 + 前屏 App + systemd 统一站 8770，管理台与手机补拍同端口）：

```bash
./scripts/deploy_zaoling.sh --apply
# 管理台：http://<板端局域网IP>:8770/  · 手机补拍：http://<板端局域网IP>:8770/capture
```

## 文档与代码地图

| 想了解 | 入口 |
|---|---|
| 评委快速路径 | [docs/JUDGE-QUICKSTART.md](docs/JUDGE-QUICKSTART.md) · [docs/SUBMISSION-READINESS-2027-01-01.md](docs/SUBMISSION-READINESS-2027-01-01.md) · [docs/SUBMISSION.md](docs/SUBMISSION.md) · [docs/SUBMISSION-CHEATSHEET.md](docs/SUBMISSION-CHEATSHEET.md) |
| 设计、叙事与实测 | [docs/PITCH.md](docs/PITCH.md) · [docs/PROJECT.md](docs/PROJECT.md) · [docs/EVAL.md](docs/EVAL.md) · [docs/METRICS.md](docs/METRICS.md) · [docs/REVIEW-PACKET.md](docs/REVIEW-PACKET.md) |
| 模型与硬件 | [docs/MODEL-CONTRIBUTION.md](docs/MODEL-CONTRIBUTION.md) · [docs/LOCAL-MODEL.md](docs/LOCAL-MODEL.md) · [docs/HARDWARE-WIRING-AND-INTERACTIONS.md](docs/HARDWARE-WIRING-AND-INTERACTIONS.md) |
| 产品与交互 | [docs/THREE-MODES.md](docs/THREE-MODES.md) · [docs/HARNESS-MEMORY.md](docs/HARNESS-MEMORY.md) · [docs/NUTRITION-MEMORY.md](docs/NUTRITION-MEMORY.md) · [docs/POWER-SLEEP.md](docs/POWER-SLEEP.md) · [docs/FEEDBACK-SPEC.md](docs/FEEDBACK-SPEC.md) · [docs/CONSOLE.md](docs/CONSOLE.md) |
| 视频与素材溯源 | [docs/DEMO-SCRIPT.md](docs/DEMO-SCRIPT.md) · [docs/SHOWCASE-VIDEO-2026-12-28.md](docs/SHOWCASE-VIDEO-2026-12-28.md) · [docs/VXO-AUDIT-SHOWCASE-2026-12-28.md](docs/VXO-AUDIT-SHOWCASE-2026-12-28.md) · [docs/README-IMAGE-AUDIT-2026-12-31.md](docs/README-IMAGE-AUDIT-2026-12-31.md) |
| 审计与许可 | [docs/README-SOTA-AUDIT-2027-01-01.md](docs/README-SOTA-AUDIT-2027-01-01.md) · [docs/LIVE-MEDIA-INGEST-2026-12-28.md](docs/LIVE-MEDIA-INGEST-2026-12-28.md) · [docs/REMOTE-CONTROL-EVIDENCE-2026-12-28.md](docs/REMOTE-CONTROL-EVIDENCE-2026-12-28.md) · [docs/RECIPE-LICENSES.md](docs/RECIPE-LICENSES.md) · [CHANGELOG.md](CHANGELOG.md) |
| `kitchen/` | 核心实现：`kitchen/vision.py`、`kitchen/patrol.py`、`kitchen/state.py`、`kitchen/prefilter.py`、`kitchen/briefing.py`、`kitchen/camera.py`、`kitchen/board_ui.py`、`kitchen/omni_realtime.py`、`kitchen/cooking.py`、`kitchen/nutrition.py`、`kitchen/diet_memory.py`、`kitchen/agent_harness.py`、`kitchen/experience_memory.py`、`kitchen/relation_index.py`、`kitchen/events.py`、`kitchen/console.py` |
| `board_app/` | 松果 CAM 板端入口与 launcher（`board_app/main.py` 等） |
| `scripts/` | 复现与证据：`scripts/fetch_recipes.py`、`board_run.py`、`board_preflight.py`、`board_dynamic_eval.py`、`board_watchdog.py`、`board_soak.py`、`collect_remote_control_evidence.py`、`build_showcase_film_microbeats.py`、`metrics_report.py`、`coverage_report.py`、`claims_lint.py`、`review_packet.py`、`relation_eval.py`、`deploy_zaoling.sh` |
| `assets/demo/` · `data/` · `video/` | 真板/管理台/手机页面素材与真机证据 JSON；原始审计图不进公开仓；`video/zaoling_showcase_20261230_final.mp4` 为 179.163s 终稿 |

## 已知限制（诚实清单）

- **W2 真实厨房严格采集**：6 场景 × 12 帧 = 72 帧 READY（`data/board_dynamic_eval_real_kitchen_strict_20261231.json`），板端 qa VLM `risk_accuracy=0.7083`、`unknown_rate=0`；明火离人 12 帧中 3 danger / 2 warn / 7 safe 漏报，且板端俯拍沸腾段未见明显白汽（用户确认妥协）、人进出 07/10 帧头部马赛克、弱光噪点明显——作为带限制的严格证据披露，**不写成已通过**。
- **W6 24h soak**：v2 轮 2027-01-01 07:40:36 CST 启动，2027-01-01 18:00:58 CST 按本人决定停止，实际连续 **10h20m / 3641 样本**（`app.distinct_pids` 单一、restarts=0、console_failures=0、stale=0、trace_stale=0、MemAvailable min 73.5MB）。**未满 24h，不宣称 24h PASS，不阻塞初审**；板端汇总脚本因只拦 <300s 而误标 `verdict=PASS`，不能作为 24h 证据引用；旧 12-31 轮作废证据保留。
- **语音打断口径**：**近端输入路径支持随时打断（QA USB 输入路径 3 轮通过）**；语音问答结束自动回到进入前的巡检 / 烹饪模式。
- **省电口径**：默认 30/90s 复测 212.87s / 2 轮（非 24h；无功率传感器，不报瓦数）；12-28 新相机逻辑 10.91s 短测仅作参考；24h 长稳采样随该轮提前停止，不写 24h 掉电结论；需 24h 长稳或瓦数时分别重跑满轮/外接 USB 功率计。
- **能力边界**：单块板只有厨房一个机位，窗/门扩展位需后续板卡；`away` 目前靠语音/触屏切换，门磁/地理围栏是建议扩展；手机端当前仅补拍/只读回看，**手机远程确认规划中**，当前仅设备旁语音/触屏确认；本地 MiniCPM-V 单样本延迟约 8.5s/帧，偶发结构化漂移记录在 [docs/EVAL.md](docs/EVAL.md)。
- **菜谱与营养**：本地菜谱 163 道；常见食材池 82/82 覆盖，演示高频 20 样均有 ≥2 道（`python3 scripts/coverage_report.py` 可复算）；营养数值只做日常粗估（±30%），非医疗建议；安全线只做辅助留痕，**不能替代燃气报警器与法定检查**。

## 隐私口径与许可

> **隐私精确口径以 [docs/PITCH.md](docs/PITCH.md) §0.1 为准**：判定与状态机本地闭环；视觉推理帧按配置走 MAP API 或局域网本地 MiniCPM-V；**非连续录像、只在判定时刻抓单帧**；出网内容仅限推理帧 + 结构化事件（类型/时间/SHA-256 哈希）；不存原始视频流；断网仍能本地告警。对外表述由 `python3 scripts/claims_lint.py` 守门。

- **代码与文档**：MIT（见 [`LICENSE`](LICENSE)）；第三方模型遵守各自协议（MiniCPM 系列、VoxCPM2、SenseVoice、YOLO11 等，商用前自查）。
- **菜谱来源**：HowToCook Unlicense + ZaoLing clean-room 原创，明细见 [docs/RECIPE-LICENSES.md](docs/RECIPE-LICENSES.md)；音频/照片证据只在本地板端，公开仓仅保留聚合统计与真机截图。
- **设计参考**：Stovyn 的「You left with the stove on」独立场景、NFPA 住宅烹饪火灾统计；OpenBMB 火种计划 S2 官方评审口径与 S1 公开获奖实践（家庭视觉助手降本、ESP32 塔台雷达等）。

## 参与贡献

欢迎 Issue / PR：报告问题时请附复现命令与预期/实际结果；不要在公开 Issue 上传真人音频、原始连续视频或家庭照片。提交前请跑：

```bash
python3 scripts/claims_lint.py
pytest tests/ -q
```
