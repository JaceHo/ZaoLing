<p align="center">
  <img src="assets/brand/zaoling-icon-animated.gif" width="112" height="112" alt="灶灵 ZaoLing 动态图标（与板载 launcher 同一个 Lottie 动画）"/>
</p>

<h1 align="center">灶灵 ZaoLing · 一块板，三种模式</h1>

**松果 CAM 上的三模式厨房智能体：巡检・灶台哨兵 / 烹饪・灶台私厨 / 语音・自由问答** · MiniCPM 火种计划 S2 · 智能硬件赛道

> **离开厨房替你盯灶台，回到厨房教你开小灶，随时开口还能带上下文自由问。**
> 一块 640×480 触屏的松果 CAM，把「看 → 判 → 做 → 留痕」跑成真机闭环：
> **MiniCPM-V 看画面 → 在家/离开双状态时序状态机做决策 → 语音 / 屏幕 / 推送执行 → SHA-256 哈希链留痕。**
> 看不清或断网不猜：报 `unknown` 转人工，绝不假报 `safe`。

<p align="center">
  <a href="assets/demo/board_side_safe_raw_20270101.jpg"><img src="assets/demo/board_side_safe_raw_20270101.jpg" width="46%" alt="真实现场侧拍：灶灵松果 CAM 实物板显示「安全·今天家里一切正常」，灶台、水槽、人在场三项均为 OK"/></a>
  &nbsp;
  <a href="assets/demo/board_cook_walnut_raw_20270101.jpg"><img src="assets/demo/board_cook_walnut_raw_20270101.jpg" width="46%" alt="真实现场实拍：灶台私厨已确认 17 种食材并推荐「琥珀核桃仁」，食材齐·可直接做，可点开始教学"/></a>
</p>
<p align="center"><sub>左 · 2026-12-30 原始手机录像抽帧（侧面实拍真板，巡检安全态：安全·今天家里一切正常 + 三项 [OK]）；右 · 2026-12-29 原始手机录像抽帧（灶台私厨真实场景：已确认 17 种食材 → 推荐 4 道，琥珀核桃仁 食材齐·可直接做）。两图均为原片实拍画面 4:3 裁切 + 2× 放大，无生成内容；点击看原图，更多真机界面与溯源见 <code>assets/demo/</code> 与 <a href="docs/README-IMAGE-AUDIT-2026-12-31.md"><code>docs/README-IMAGE-AUDIT-2026-12-31.md</code></a>。</sub></p>

| 项 | 内容 |
|---|---|
| 赛事 | MiniCPM 火种计划 S2 · 智能硬件赛道（2026.12.11–2027.01.15） |
| 硬件 | 松果 CAM AI 开发板（摄像头 / 640×480 触屏 / 麦克风 / 扬声器 / 按键） |
| 当前状态 | **真板已部署验收**（`maixcam2-943c`，`qa` profile；launcher、8770 管理台/手机补拍、Omni、语音在线）；**终稿 2027-01-01 audio v7（14 拍真实交互人声 + 1 拍真板画面/环境声（s05c）；0 拍 MOTION MIMIC）已封版**；**W6 v2 24h soak 运行中**（至 2027-01-02 07:40 CST 出终态）；**投稿问卷尚未提交**（须本人填姓名/联系方式与授权选项） |
| 仓库与许可 | 公开仓库 [JaceHo/ZaoLing](https://github.com/JaceHo/ZaoLing) · MIT（`LICENSE`） |
| 硬数字唯一真源 | [`docs/METRICS.md`](docs/METRICS.md)（`scripts/metrics_report.py` 自动生成；本页不手写散落计数） |
| 先看这几份 | [`docs/JUDGE-QUICKSTART.md`](docs/JUDGE-QUICKSTART.md) · [`docs/EVAL.md`](docs/EVAL.md) · [`docs/PITCH.md`](docs/PITCH.md) · [`docs/METRICS.md`](docs/METRICS.md) · [`docs/HARDWARE-WIRING-AND-INTERACTIONS.md`](docs/HARDWARE-WIRING-AND-INTERACTIONS.md) · 当前状态总表 [`docs/SUBMISSION-READINESS-2027-01-01.md`](docs/SUBMISSION-READINESS-2027-01-01.md) |

## 30 秒看懂：对齐官方初审与终评口径

| 官方口径 | 灶灵给出的答案 | 可复算证据 |
|---|---|---|
| 硬件真参与 | 松果 CAM 摄像头、触屏、麦克风、扬声器全部在真机主链路里；板端部署 + 真机巡检/做菜/省电/自恢复实测 | `data/board_evidence.json`（`hostkind=board`）、`docs/EVAL.md`、`scripts/board_preflight.py` |
| 模型贡献明确 | **MiniCPM-V 4.7-1B** 逐帧判定 → 结构化 JSON → 状态机后续动作；**MiniCPM-o** 语音模式实时问答（连续追问，声学打断复测未通过（2026-12-27））；**VoxCPM2** 播报；支持 **LAN 本地 MiniCPM-V 4.7-1B**；`model_contrib` 逐轮记录 | `kitchen/vision.py`、`kitchen/state.py`、`docs/MODEL-CONTRIBUTION.md`、`data/lan_local_vlm_board.json` |
| 场景具体、结果可验证 | 两个黄金闭环：**灶台哨兵**（人不在 + 灶热 → warn → danger → 喊话/推送）+ **灶台私厨**（盘点 → 确认 → 推荐 → 分步/计时） | `scripts/golden_path_demo.py`、`scripts/board_run.py`、`docs/EVAL.md` |
| 过程可查、材料可复现 | 公开仓库 / 测试与数字真源 / 口径守卫 / 评审证据包 / 原始失败证据保留 | `docs/METRICS.md`、`scripts/claims_lint.py`、`docs/REVIEW-PACKET.md` |
| 终评 · 成熟度与质量 | 板端 MAP p50 1.29s / max 1.62s；预筛省 58.3–75.0%；看门狗 3.523s 自恢复；真实厨房 W2 72 帧严格采集 READY（accuracy 0.7083，漏报如实披露）；默认 30/90 省电复测 212.87s；W6 v2 24h soak 运行中（2027-01-02 07:40 CST 终态，不预写 PASS）；断网 → unknown | `docs/EVAL.md`、`docs/METRICS.md`、`data/board_watchdog_restart_test.json`、`data/board_power_retest_default30_90_20261230.json` |
| 终评 · 传播与创新 | 一句钩子「一块板，三种模式」；机制「离画框 ≠ 离开厨房」；「先盘点后推荐」；「unknown 不猜」；哈希链证据 | `docs/PITCH.md`、`docs/DEMO-SCRIPT.md`、`video/` |

> **2027-01-01 v14 s09a 去掉多余「小灵」语音（当前最新）**：s09a 真板原声里用户问「小灵你好，今天该吃什么了」后，小灵回答开头多重复了一次「小灵」；已从素材 `10_voice_meal_memory.mp4` 的 2.9–4.22s（raw d7cb 约 42.0–43.2s）切掉重复唤醒词，保留用户「小灵你好」与干净回答「今天刚做好…可以去热吃哦」（2.92s 起播），尾部静音保持 7.5s 槽位；总时长 178.403s、其余 31 拍与音频隐私规则未改；成片 178.403s / 38,417,633B / SHA-256 `18073313d9b839a7d256aa9c819a7e5860e332d4a5f31bf2d4cec91fc0ff21b6`；VXO `L_VXO=0.0863` / `gate=PASS` / `coverage=0.9955` / `E1-measured`；记录 `data/showcase_xiaoling_trim_v14_20270101.json`。

> **2027-01-01 v13 s02b 文案按用户口径（历史基线 v13，已被 v14 取代）**：旁白改为「手机拍照补食材；远程运维省电刷新，能随时关闭，五分钟没操作也能自动关闭。」（7.488s，仍在 7.6s 槽位内，总时长 178.403s 不变），画面同步改为「可随时关闭 · 5 分钟没操作也能自动关闭」；其余 31 拍与音频隐私未改；成片 178.403s / 38,409,567B / SHA-256 `fb5cf972c0fadcc49cf9d4829f4498c38e485791fbfa2682990970b759c937c0`；VXO `L_VXO=0.0863` / `gate=PASS` / `coverage=0.9955` / `E1-measured`；记录 `data/showcase_auto_close_wording_v13_20270101.json`。

> **2027-01-01 v12 s02b 自动关闭文案修正（历史基线 v12，已被 v13 取代）**：s02b 旁白把有歧义的「五分钟不用自动关」修正为「五分钟没操作自动关闭」（重录 7.272s，原 7.6s 槽位不变，总时长仍 178.403s），画面同步改为「5 分钟无操作自动关闭 · 可随时手关」；其余 31 拍、画面素材、音频隐私与真声段未改；成片 178.403s / 38,413,369B / SHA-256 `c5ed07f397333a9781b5bf7a08859239a1c7d7499b225fd97e187f43cc6f7b98`；VXO `L_VXO=0.0863` / `gate=PASS` / `coverage=0.9955` / `E1-measured`；记录 `data/showcase_auto_close_wording_v12_20270101.json`。

> **2027-01-01 v11 3 技能分工与全片去重复标签（历史基线 v11，已被 v12 取代）**：s01b 标题改为「3 个技能，各管一件事」、旁白重录为「三个技能，各管一件事。」（2.54s，替换含糊的「巡检、烹饪、语音，都会。」），三张卡保留明确分工（巡检=安全 / 烹饪=一餐 / 语音=对话）；全片去掉左上与右上章节 pill 重复的 kicker pill（s01b 的「3 技能」、s09a 的「语音 · 饮食记忆」等全部去重），s01b 底部 footer 改为素材溯源、不再重复三连句；成片 178.403s / 38,394,562B / SHA-256 `f93dfb9c2fbb95c4bcace004ec54377bf30917caf60c06939d9c3b8129375048`；VXO `L_VXO=0.0863` / `gate=PASS` / `coverage=0.9955` / `E1-measured`；记录 `data/showcase_skills_clarity_v11_20270101.json`。

> **2027-01-01 v10 voice label cleanup（历史基线 v10，已被 v11 取代）**：s09a 饮食记忆拍去掉与右上章节 pill 重复的左上「语音 · 饮食记忆」kicker，并去掉与底部 provenance 重复的「真板原声：用户问吃什么，小灵按饮食记忆回答」副标题；右上 `23/32 · 语音 · 饮食记忆` 与底部完整原声/匿名化说明保留；仅 s09a 文字层变化，成片 178.403s / 38,714,623B / SHA-256 `266bea9915cd53a836b95eeaf4e6259a3a1f3d116c5c16cd178f7543946e9d9a`；记录 `data/showcase_voice_dup_fix_v10_20270101.json`。

> **2027-01-01 v9 ops clarity（历史基线 v9，已被 v10 取代）**：s02b 总览页改为「管理台 · 补食材 / 远程运维」：capture 明示=手机补食材（拍冰箱/橱柜→记进食材本），control 明示=管理台「远程控制」Tab + 手机 /control 同套运维通道；补上省电刷新（关闭仅 5 秒最小心跳，0 截屏 / 0 轮询）、无操作 5 分钟自动关闭、可随时手动关、仅私网可用、点画面即点板端、远程不能确认在场；远程控制图改用管理台远程控制 Tab + 手机 /control 合成说明图 `assets/demo/live_remote_dual_20270101.png`；s01b 3 技能卡改为 巡检=安全（自动巡检/手机补拍）/ 烹饪=一餐（食材池/分步教学）/ 语音=对话（小灵唤醒/带上下文），去掉三张卡重复「同一个 Agent」；厨房主视觉 `assets/demo/kitchen_hero_nostand_20270101.png` 由原帧 AI 修图移除台面手机支架（原 `kitchen_hero_20261227.png` 保留作溯源）；s02b 旁白重录为「手机拍照补食材；远程运维省电刷新，五分钟不用自动关，也能随时手关。」（6.768s），其余 16 条 TTS 与 15 拍真实交互人声内容未改（整体响度归一使语音增益 2.3→2.2 dB）；终稿 178.403s / 38,718,297B / SHA-256 `75d4eb9e…`；记录 `data/showcase_ops_clarity_v9_20270101.json`、`data/kitchen_hero_nostand_20270101.json`。

> **2027-01-01 v8 visual（历史基线）**：s08a/s08b/s08c 营养 UI 卡不再用无实时帧占位的旧真板快照，改为当前 KitchenUI 离屏渲染 `data/board_nutrition_ui_live_20270101.png`（640×480；实时台面格填入 W2 真板相机帧 `video/w2_frames/w2_feiteng_zhengqi_06.jpg`，非空占位；营养数字为预置 1 顿示例数据，标签「板端 UI 渲染 · 营养示例数据」，非真板截图）；仅 s08 画面变化，音频内容与 v7 一致（解码 PCM MD5 `64c149a5c8b58fd86fe5531550b29411`）；v8 终稿 178.403s / 37,923,835B / SHA-256 `75d4eb9e…`（已被 v9 替代）；记录 `data/board_nutrition_ui_live_20270101.json`、`data/showcase_nutrition_live_ui_v8_20270101.json`。

> **2027-01-01 audio privacy fix v7（历史基线 audio v7，已被 v9 取代；优先于以下更早历史正文）**：按用户 00:50 截图定位，真正混入的其他家人聊天声在 s05a 口播源 `10_danger_voice.m4a` 约 2.10–2.72s（raw 222659 约 4.95–5.52s，约 260–294Hz 高基频声，位于「离开厨房模式」与「灶台还热的话」之间）；v7 在 s05a 把 2.10–2.72s 替换为 `05_danger_ack.mp4` 5.20–5.82s 干净环境底噪（0.62s），保留 0–2.10s 与 2.72–3.10s 用户讲解（匿名化 ~1.21×），s05b 不变。v6 误判的 s03a 环境底保持干净底噪 12.0–14.3s（不回滚），s05c「确认在场」两次用户语音仍全部移除（仅保留 danger 红屏→绿框画面 + 干净环境声 5.2–6.7s + 7.0–11.8s）。v7 终稿 14 拍真实交互人声（s05a 已去家人声）+ 1 拍真板画面/环境声（s05c）+ 17 拍 Edge-TTS，仅用户语音匿名化 ~1.21×、小灵/板端原声 1.0×，最终混音无家人聊天声、无重复确认人声；记录 `data/audio_privacy_fix_v7_20270101.json`。**CTA v5 品牌片尾重设计**：s12a/s12b 改为 `brand_outro` 居中片尾——深青黑品牌底 + 柔和青绿 halo/vignette，居中大号 App 动态图标（`assets/brand/zaoling-icon-animated.gif`，入场 0.55s ease-out 辉光 + ±1.2% 呼吸，同中心 960,290 跨两拍连续），s12a 3.6s 只放居中品牌名/tagline/巡检・烹饪・语音三标签；s12b 6.0s 为居中 CTA 卡 + 唯一 URL `github.com/JaceHo/ZaoLing` + `MIT 开源 · 可复跑测试 / 真板评测 / 证据链`。s12b 口播改为 **“开源仓库在 GitHub：JaceHo 斜杠 ZaoLing，搜灶灵也能找到。”**（5.23s，不再说“或看屏幕上的网址”，不再让中文 TTS 强拼混合大小写；屏幕保留真实 URL 并加“GitHub 搜索「灶灵」也能找到”）。旧 audio v4 事实保留：终稿 `video/zaoling_showcase_20261230_final.mp4`（178.403s / 32 拍 / 1920×1080 / 24fps / 37,641,666B / SHA-256 `8dc3cd6ffdb4c154d7939e9bd7c7991308675d46a3d93606afa588da93af221c`；-14.6 LUFS / -2.0 dBTP）。14 拍真实交互人声（s03a/s04a/s04b/s05a/s05b/s05d/s06b/s07a/s07b/s07c/s09a/s09b/s09c/s10a）+ 1 拍真板画面/环境声（s05c）+ 17 拍 Edge-TTS `zf_xiaoxiao` 旁白；所有真声拍零 TTS 桥接、无叠音；仅用户语音匿名化 ~1.21×，小灵/板端回答保留原声 1.0×。**0 拍 MOTION MIMIC**：原 s09a–d 4 拍 17.5s 示意已全部替换为真实原始素材——s09a 7.5s 饮食记忆问答（raw d7cb 原声 + 同源 61.0–68.5s 真板屏 B-roll 显示「饭团刚做好…趁热吃」）、s09b 3.65s 巡检模式切换（raw 223344）、s09c 5.7s 连续换菜+开始教学（raw 234535）、s09d 3.8s 真实板端语音界面截图 + 内置麦声学打断未通过边界卡。VXO 对 v7 终稿重测 `L_VXO=0.0862` / `gate=PASS` / `coverage=0.9955`。记录 `data/audio_real_voice_replacement_s09_v4_20270101.json` 与 `data/showcase_cta_brand_outro_v5_20270101.json`；旧 v3 174.703s / 16dc9620…、v4 177.803s / 995991e1… 为历史基线。审计包 `final/` 与 `attic/` 仅本地保留、gitignore；W6 v2 24h soak 运行中（非 PASS）。

## 它能做什么（效果）

- **巡检模式 · 灶台哨兵（安全）**：语音「我出门了」或定时触发 → 同一帧看灶热 / 灶台与器具 / 人在场 → 双模式时序状态机 → `safe → warn → danger` 分级动作（屏幕、语音喊话、手机推送、可扩展联动）→ 事件写 SHA-256 哈希链。
- **烹饪模式 · 灶台私厨（料理）**：台面拍一下 + 手机/板载补拍冰箱 → 食材池确认 → 本地菜谱库推荐 2 道 → 分步语音/步骤卡/计时；开始教学即播报第 1 步；底部「下一步 / 上一步 / 重做 / 换一道」，也支持「下一步 / 重复 / 上一步 / 换一道 / 换一道类似的 / 没有西红柿怎么办」。
- **语音模式 · 自由问答**：顶栏「语音」或口令「问AI / 小灵…」进入；结合当前页面 / 菜品 / 步骤 / 食材 / 计时 / 巡检结果 / 家庭口味 / 最近记录等上下文自由问答（不限菜谱，也可问天气、常识、闲聊）；主屏左侧保持实时画面，右栏显示你问 / 灶灵回答 / 提示 / 记忆摘要；点返回或空闲约 25s 自动回进入前的巡检/烹饪模式；首次启动弹一次三模式引导卡。
- **家庭饮食记忆**：做菜完成或明确说「开饭 / 记一下这顿」才记账；今日/本周营养粗估、缺口推荐、份数修改、删除/清空；**只做日常粗估 ±30%，非医疗建议**。
- **切页不脱岗**：烹饪页、复盘页与语音模式期间后台巡检继续（复用主线程实时台面帧，不二次占相机）；安全告警以全局告警条显示，语音模式进行中则语音暂存、结束后补播。
- **闲时省电**：默认 30s 降亮 / 90s 熄屏；熄屏相机重开到 1fps，静止画面巡检间隔自适应退避至 300s、VLM 复判窗口拉长到 180s，纯开关灯/亮度变化不误唤醒；触摸、语音、告警、计时到点秒级恢复；`unknown / warn / danger`、做菜计时、语音模式活跃时不休眠。
- **可解释、可删除**：`model_contrib` 记录每轮视觉/预筛/本地 CV/音频接口的贡献；四类记忆本地存储、哈希链可验、可清空；不保存原始音频/连续视频。

### 真机实测数字（详情与边界见 `docs/METRICS.md` / `docs/EVAL.md`）

| 指标 | 数值 | 口径与边界 |
|---|---|---|
| 板端 MAP MiniCPM-V-4.7-1B | **3/3 成功，p50 1.29s，max 1.62s** | 含网络请求；`data/map_latency.json` |
| 预筛省 VLM 调用（真实厨房静态） | **12→5（58.3%）** · **12→3（75.0%）** | 16×16 帧差复用旧判定；`data/board_prefilter_bench.json` / `kitchen_real_prefilter_stove_view.json` |
| 历史巡检审计（2026-12-28 刷新） | **1276 轮 / 160.1h；unknown 20.38%（目标 14.14%）；预筛 10449→6404（省 38.7%，已见 60s cap）；最近 24h 真板窗 233 轮：safe 105 / warn 102 / danger 1 / unknown 25（10.73%）** | `data/board_dynamic_eval.json`、`data/board_dynamic_eval_recent24h_20261228.json`；全历史厨房/办公桌混合，**不是真实厨房 6 场景标签化动态评测** |
| 真实厨房 W2 严格采集（2026-12-31） | **6 场景 × 12 帧 = 72 帧 READY；板端 qa VLM risk_accuracy=0.7083 · unknown_rate=0；明火离人 12 帧中 3 danger / 2 warn / 7 safe（漏报）** | `data/board_dynamic_eval_real_kitchen_strict_20261231.json`；板端俯拍沸腾段无可见白汽（用户确认妥协，`data/w2_steam_compromise_20261231.json`）；人进出 07/10 帧头部马赛克、弱光噪点明显——**不写成通过** |
| 看门狗 `kill -9` 自恢复 | **3.523s 恢复（≤10s）** | 写 `/tmp/run_app.txt` + 重启 launcher；`data/board_watchdog_restart_test.json` |
| 长稳 soak（W6） | **v2 24h 运行中**（2027-01-01 07:40:36 → 2027-01-02 07:40:36 CST，`zaoling-soak24h-20270101-v2.service`）；启动验证 4 样本、app PID 3428/soak PID 3788；终态要求 `verdict=PASS`、duration ≥ 86400s、restarts=0、console_failures=0、stale_samples=0、trace_stale_samples=0。**旧 12-31 轮作废**（采样器把 audit 静默误判 stale + 开机 watchdog 抢跑重启 launcher；已修 `c99127e` + `ee748fa`），旧证据保留 | `data/board_soak_24h_20270101_v2_start.json`、`data/board_soak_24h_20261231_final_fail_partial.json`；**终态未出前不写 PASS**，窗口内不部署/拍摄/重启 launcher |
| 闲时省电 | 12-22 基准：背光 **49.47→24.21→0**、唤醒 **156/267ms**、CPU **32.94%→20.03%**；**12-30 默认 30/90s 真板复测（212.87s / 2 轮）**：预览 fps **3.75→1.93→0.27**、CPU **34.83%→27.45%→17.58%**、首帧唤醒 **563/621ms**；12-28 新相机逻辑另有 10.91s 短测（非默认参数，只作参考） | 无功率传感器，不写瓦数；`data/board_power_test.json` + `data/board_power_retest_default30_90_20261230.json` + `data/board_power_retest_20261228.json`；24h 省电随 soak 采电池容量/电压代理，终态前不写通过 |
| 本地菜谱检索 | **163 道菜谱；82/82 食材池；检索平均 26.57ms / p95 43.7ms（板端）** | 确定性检索，不含 VLM/网络；`docs/METRICS.md` |
| 全量质量门禁 | `pytest tests/ -q`（收集/通过数见 `docs/METRICS.md`）· `claims_lint.py` · `coverage_report.py` · `review_packet.py` | 统一由 `docs/METRICS.md` 与 `docs/REVIEW-PACKET.md` 记账 |

## 架构：模型负责理解，程序负责规则，硬件负责现场

```
松果 CAM 640×480（摄像头 / 触屏 / 麦 / 扬声器 / 按键）
  采集
   ├─ 16×16 帧差预筛：静止帧复用旧判定；max_reuse_sec=60 到期强制重判
   ├─ 本地 SenseVoice ASR + YOLO11 Pose 人在场旁证
   └─ MiniCPM-V 4.7-1B（MAP 或 LAN 本地）→ 结构化 JSON（灶热 / 器具 / 人在场）
  理解与表达
   ├─ 语音模式：自由问答（MiniCPM-o 4.5 / 5.5 实时问答，主屏右栏助手，连续追问）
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

## 模型分工（dev / qa / prod）

| 能力 | dev（Mac 本机） | qa（松果 CAM 实机） | prod（评审冻结） |
|---|---|---|---|
| 视觉 VLM | 本地 llama.cpp :8081 `MiniCPM-V-4_7-1B-Q4_K_M` | 官方 MAP `MiniCPM-V-4.7-1B`；可显式覆写为 **LAN 本地 MiniCPM-V 4.7-1B** | MAP API，缺 `MAP_API_BASE`/`MAP_MODEL` 拒绝启动 |
| 语音输入 | 本地 SenseVoiceSmall ONNX | 板端本地 `maix.sensevoice` | 同 qa |
| 语音播报 | 本地 VoxCPM2 :8095 | MAP VoxCPM2 + TTS 缓存 / 本地提示音兜底 | 同 qa |
| 语音模式（自由问答） | 本地 MiniCPM-o 4.5 GGUF | MAP MiniCPM-o Realtime；失败留灶灵 UI，自动回原模式，不切换预装应用 | 同 qa |
| 语音问答与打断 | 顺序多轮真板实测；本地近端 VAD（固定 160ms AEC + 参考能量归一化门控 + 300–500ms 持续语音 + 1.5–2s 假打断恢复）+ `force_listen` 停播重放已接入；QA USB 输入 3 轮通过；**近端输入路径支持随时打断；内置麦声学打断未通过（2026-12-27 复测）**（`docs/EVAL.md`） | 同左；**近端输入路径支持随时打断；内置麦声学打断未通过（2026-12-27 复测）**（`docs/EVAL.md`） | 同 qa |
| 本地 CV 旁证 | 夹具/可模拟 | 板端 `yolo11s_pose.mud` 仅报人在场旁证，失败回退云 VLM | 同 qa |
| 预筛 | 16×16 帧差 `PrefilterState`（`max_reuse_sec=60` 到期强制重判） | 同左 | 同 qa |

## 5 分钟快速复现

```bash
cd ~/code/zaoling
./scripts/dev_setup.sh --full        # Mac 一键：本地模型 + 环境全查 + 全量测试 + 两条演示
# 等价手工（Python 缺 pytest/Pillow/PyYAML 时用 ./scripts/dev_setup.sh 或 3.12 解释器）
python3 scripts/claims_lint.py       # 对外口径守卫
python3 scripts/golden_path_demo.py  # 黄金路径：判定→动作→断网 unknown→哈希链
python3 scripts/journey_demo.py      # 用户旅程演示
python3 scripts/review_packet.py     # 评审证据包 docs/REVIEW-PACKET.md（--strict 终闸）
pytest tests/ -q                     # 全量测试；数字以 docs/METRICS.md 与现场输出为准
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

| 入口 | 用途 |
|---|---|
| [`docs/JUDGE-QUICKSTART.md`](docs/JUDGE-QUICKSTART.md) | 评委一页纸（2027-01-01 当前版）：3 分钟评审路径 + 5 分钟 Mac 复现 + 真板只读验收 + 证据索引 |
| [`docs/SUBMISSION-READINESS-2027-01-01.md`](docs/SUBMISSION-READINESS-2027-01-01.md) / [`docs/SUBMISSION.md`](docs/SUBMISSION.md) / [`docs/SUBMISSION-CHEATSHEET.md`](docs/SUBMISSION-CHEATSHEET.md) | 当前投稿状态总表（唯一真源）；提交清单与问卷步骤；一页纸速查与隐私口径 |
| [`docs/HARDWARE-WIRING-AND-INTERACTIONS.md`](docs/HARDWARE-WIRING-AND-INTERACTIONS.md) | 电源/固定/相机/触屏/补光灯/麦/扬声器/网络/手机/远程控制/云与 LAN 模型/推送/证据链全连接表 + 上电 60 秒自检 |
| [`docs/EVAL.md`](docs/EVAL.md) | 可复算实测数字与诚实边界（含真板 MAP / 预筛 / 离线 / 省电 / W2/W6） |
| [`docs/METRICS.md`](docs/METRICS.md) | 硬数字与口径清账唯一真源（脚本自动生成） |
| [`docs/PITCH.md`](docs/PITCH.md) | 申报/投稿口径与隐私精确口径（§0.1） |
| [`docs/MODEL-CONTRIBUTION.md`](docs/MODEL-CONTRIBUTION.md) / [`docs/LOCAL-MODEL.md`](docs/LOCAL-MODEL.md) | 模型贡献对照；本地 MiniCPM 三档架构 |
| [`docs/HARNESS-MEMORY.md`](docs/HARNESS-MEMORY.md) | Harness、四类记忆、按需视觉验证与 dev 验证 |
| [`docs/THREE-MODES.md`](docs/THREE-MODES.md) | 三模式（巡检/烹饪/语音）界面、自动返回、首用引导、上下文记忆与埋点 |
| [`docs/NUTRITION-MEMORY.md`](docs/NUTRITION-MEMORY.md) | 饮食记忆数据来源、估算边界、隐私/非医疗声明 |
| [`docs/POWER-SLEEP.md`](docs/POWER-SLEEP.md) / [`docs/FEEDBACK-SPEC.md`](docs/FEEDBACK-SPEC.md) / [`docs/CONSOLE.md`](docs/CONSOLE.md) | 省电与快速唤醒；声光电屏反馈规范；8770 管理台 |
| [`docs/LIVE-MEDIA-INGEST-2026-12-28.md`](docs/LIVE-MEDIA-INGEST-2026-12-28.md) / [`docs/REMOTE-CONTROL-EVIDENCE-2026-12-28.md`](docs/REMOTE-CONTROL-EVIDENCE-2026-12-28.md) | 2026-12-28 live 管理台/手机/板端/食材照片溯源；远程控制真板单次证据（开启/控制/安全拦截/截屏/关闭 5s 心跳） |
| [`docs/DEMO-SCRIPT.md`](docs/DEMO-SCRIPT.md) | 3 技能 32 拍终稿演示脚本（当前版；旧历史段落仅留追溯） |
| `kitchen/` | `kitchen/vision.py`（MiniCPM-V JSON）、`kitchen/patrol.py`（巡检编排/预筛/旁证）、`kitchen/state.py`（双模式状态机）、`kitchen/prefilter.py`、`kitchen/briefing.py`、`kitchen/camera.py`、`kitchen/board_ui.py`（640×480 三模式 UI）、`kitchen/omni_realtime.py`、`kitchen/cooking.py`、`kitchen/nutrition.py`、`kitchen/diet_memory.py`、`kitchen/agent_harness.py`、`kitchen/experience_memory.py`、`kitchen/relation_index.py`、`kitchen/events.py`（哈希链）、`kitchen/console.py` |
| `kitchen/recipes.json` | 本地菜谱库（163 道：44 道 HowToCook Unlicense + 119 道 ZaoLing clean-room 原创；无 UGC URL；来源见 `docs/RECIPE-LICENSES.md`） |
| `scripts/` | `scripts/fetch_recipes.py`、`board_run.py`、`board_preflight.py`、`board_dynamic_eval.py`、`board_watchdog.py`、`board_soak.py`、`collect_remote_control_evidence.py`、`build_showcase_film_microbeats.py`、`metrics_report.py`、`coverage_report.py`、`claims_lint.py`、`review_packet.py`、`relation_eval.py`、`deploy_zaoling.sh` |
| `assets/demo/` · `docs/README-IMAGE-AUDIT-2026-12-31.md` | 真板/管理台/手机页面截图（含 2026-12-28 live 素材、远程控制截屏与 12-27 真素材派生图）；README 首屏图片审计与选图口径见该审计文档；`data/*.json` 为真板证据（audit 原图不进公开仓） |
| `video/zaoling_showcase_20261230_final.mp4` | 终稿演示视频（178.403s / 32 拍 / 1920×1080 / 38,417,633B / SHA-256 `18073313…`；2027-01-01 audio v7 隐私修复：14 拍真实交互人声（s03a/s04a/s04b/s05a/s05b/s05d/s06b/s07a/s07b/s07c/s09a/s09b/s09c/s10a）+ 1 拍真板画面/环境声（s05c 用户确认语音已移除）+ 17 拍 Edge-TTS 旁白、零 TTS 桥接、0 拍 MOTION MIMIC；仅用户语音匿名化 ~1.21×，小灵/板端回答保留原声 1.0×；s09a 饮食记忆问答 + s09b 巡检模式 + s09c 连续换菜/开始教学为真板原声裁切接入，s09d 为真实板端语音界面截图 + 内置麦未通过边界卡；s12a/s12b 为居中品牌片尾，含板载同源 App 动态图标 + 唯一 CTA 口播 JaceHo 斜杠 ZaoLing / 搜灶灵也能找到）；`review_packet.py --strict` PASS；VXO `L_VXO=0.0863 / gate=PASS / coverage=0.9955`（v13 重测） |

## 已知限制（诚实清单）

- 成片原声口径（audio v7，2027-01-01 当前）：14 拍真实交互人声（s03a/s04a/s04b/s05a/s05b/s05d/s06b/s07a/s07b/s07c/s09a/s09b/s09c/s10a）+ 1 拍真板画面/环境声（s05c，用户两次「确认在场」语音均已从成片移除）+ 17 拍 Edge-TTS；**仅用户语音匿名化**（源镜头 1.12× + 成片追加 1.08× = 累计 ~1.21× 音高/共振峰变调），**小灵/板端回答保留原声（1.0×，不做音高/共振峰变调；仅 loudnorm 增益）**；原声源链 `02.mp4` / `05_danger_ack.mp4` / `03.mp4` / `07c_suspend_resume.mp4`；s03a 为 02.mp4 0.75–7.75s 真实语音交互（用户「自动巡检」→ 小灵「好，马上开始巡检」；源 1.12× + 成片 1.08× ≈ 1.21×；小灵原声 1.0×；用户笑声 4.9–5.6s 省略，用同片 12.0–14.3s 干净环境底补 2.3s（原 7.95–10.25s 为低电平近用户基频声，覆盖为干净底噪不回滚；真正家人聊天声位于 s05a，已在 v7 切除））；s05c 仅保留 danger 红屏→绿框画面 + 干净环境声（5.2–6.7s + 7.0–11.8s），本拍无小灵语音回答；s05d 的 7.4s 窗口含小灵原声回答（16.5–21.5s）+ 用户致谢（21.5–23.9s，已匿名化），更早的小灵唤醒/提问不在该窗口内（由画面与状态卡表达）；s05a 手机录像未拾取板端喊话；s07b/s07c 为真人口令（已匿名化）+ 小灵原声应答（1.25–8.0s / 9.4–16.0s）+ 短旁白桥接；17 拍 Edge-TTS `zf_xiaoxiao` 旁白/桥接（s07b/s07c 用短桥接，s03a/s05c/s05d 无 TTS）+ 原创 BGM。记录：`data/audio_privacy_fix_v7_20270101.json`（历史：`data/audio_privacy_fix_v6_20270101.json`、`data/audio_anonymization_audiov2_20270101.json`、`data/audio_speaker_split_revision_20270101.json`、`data/audio_s03a_voice_revision_20270101.json`）。
- 语音打断口径：**近端输入路径支持随时打断；内置麦声学打断未通过（2026-12-27 复测）**。真板内置麦 2026-12-27 复测未通过（AEC 抑制不足、降 gate 会回声自触发假打断），仅保留近端输入路径口径，不升级为无条件承诺。
- 识别样本：真实厨房 W2 6 场景 72 帧严格采集 READY（`data/board_dynamic_eval_real_kitchen_strict_20261231.json`），板端 qa VLM `risk_accuracy=0.7083`、`unknown_rate=0`；明火离人 12 帧中 3 danger/2 warn/7 safe 漏报，且板端俯拍沸腾段未见明显白汽、人进出 07/10 帧头部马赛克、弱光噪点明显——作为带限制的严格证据披露，不写成已通过。24h soak 2026-12-31 22:18 轮已作废（旧采样器把无新事件 audit 静默误判 stale，且旧 watchdog 开机抢跑重启 launcher 触发 VO/AX_POOL 泄漏卡死；已修 `c99127e` + `ee748fa`）；**v2 24h 于 2027-01-01 07:40:36 重起、预计 2027-01-02 07:40:36 结束，当前 RUNNING（未出终态前不写 PASS）**；省电默认 30/90 复测 212.87s，无功率传感器不能报瓦数；内置麦声学打断 2026-12-27 复测未通过，仅近端 QA USB 路径。
- 菜谱库 163 道；常见食材池 82/82 覆盖，演示高频 20 样都有 ≥2 道（`python3 scripts/coverage_report.py` 可复算），其余部分按匹配兜底。
- 单块板只有厨房一个机位；扩展位（窗/门）需后续板卡；away 目前靠语音/触屏切换，门磁/地理围栏是建议扩展。
- 手机端当前仅补拍/只读回看；**手机远程确认规划中**，当前仅设备旁语音/触屏确认（`docs/PITCH.md` §3.1）。
- 本地 MiniCPM-V 单样本延迟约 8.5s/帧，偶发结构化漂移已如实记录在 `docs/EVAL.md`。
- 闲时省电无 USB 功率计瓦数/1 小时长稳；默认休眠保留 ASR 支持语音唤醒；更深省电 `--idle-sleep-audio` 仅触摸唤醒；省电基准用固定 safe 假分析隔离模型耗时（`docs/POWER-SLEEP.md`）。
- 安全线只做辅助留痕，**不能替代燃气报警器与法定检查**；营养数值只做日常粗估（±30%），非医疗建议。

## 隐私口径与许可

> **隐私精确口径**以 [`docs/PITCH.md`](docs/PITCH.md) §0.1 为准：判定与状态机本地闭环；视觉推理帧按配置走 MAP API 或局域网本地 MiniCPM-V；**非连续录像、只在判定时刻抓单帧**；出网内容仅限推理帧 + 结构化事件（类型/时间/SHA-256 哈希）；不存原始视频流；断网仍能本地告警。对外表述由 `python3 scripts/claims_lint.py` 守门。

- 代码与文档：MIT（见 `LICENSE`）；第三方模型遵守各自协议（MiniCPM 系列、VoxCPM2、SenseVoice、YOLO11 等，商用前自查）。
- 菜谱来源：HowToCook Unlicense + ZaoLing clean-room 原创，明细见 `docs/RECIPE-LICENSES.md`；音频/照片证据只在本地板端，公开仓仅保留聚合统计与真机截图。
- 设计参考：Stovyn 的「You left with the stove on」独立场景、NFPA 住宅烹饪火灾统计；OpenBMB 火种计划 S2 官方评审口径与 S1 公开获奖实践（家庭视觉助手降本、ESP32 塔台雷达等）。
