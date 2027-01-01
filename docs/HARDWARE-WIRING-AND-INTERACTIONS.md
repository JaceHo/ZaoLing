# 接线、连接与交互总览（HARDWARE WIRING & INTERACTIONS）

> 目的：评委/复现者拿到一块松果 CAM 后，能按这一页把**电源、固定、网络、音频、屏幕/触屏、手机、云端/局域网模型、推送**全部接对，并知道每一条交互的边界。
> 口径：只写已实测/代码可核对的事实；规划中或未通过的能力显式标注。硬件参考 `docs/MOUNTING.md`、`docs/DEPLOY.md`、`docs/ENVIRONMENTS.md`、`docs/LOCAL-MODEL.md`、`docs/CONSOLE.md`、`docs/FEEDBACK-SPEC.md`。

## 1. 一张图看懂（物理与数据连接）

```text
                     ┌──────────────────────── 松果 CAM（MaixCAM2 兼容，maixcam2-943c）────────────────────────┐
                     │                                                                                           │
   USB-C 5V 供电 ───▶│ 电源口（无功率传感器；无电流/瓦数读数）                                                    │
   1/4" 螺纹支架 ───▶│ 机身螺孔 → 桌面三脚架/软管夹/球头架（灶台斜上方高位俯拍，避开油烟直喷）                    │
                     │                                                                                           │
                     │  [摄像头 640×480] ──拍单帧→ close()──▶ 视觉判定（MAP 或 LAN 本地 MiniCPM-V）              │
                     │  [640×480 触屏] ──三模式 UI / 按钮 / 告警边框 / 步骤卡                                     │
                     │  [补光灯 B25] ──按 cue 脉冲（wake/recognized/warn/unknown/danger/ack/mode/timer）            │
                     │  [扬声器 card 0 / plughw:0,1] ◀── VoxCPM2 播报 / 本地提示音                                  │
                     │  [内置麦克风] ── 唤醒 / 顺序多轮 ASR；近端 QA USB 路径注入在 AEC 之后、duck 之前 │
                     │  [Wi-Fi 6 JM301] ──┐                                  ┌── [USB-C 数据口] → 虚拟网卡 usb1 10.8.161.1 │
                     └─────────────────────┼──────────────────────────────────┼────────────────────────────────────┘
                                           │                                  │ (macOS en8；不是串口)
                                           ▼                                  ▼
                        局域网 192.168.31.186 / maixcam2-943c.local        SSH / 部署（USB 优先，断则回 WiFi）
                         ├─ :8770 /            管理台（6 Tab，--token 鉴权）
                         ├─ :8770 /capture     手机多图补拍（patrol / pantry 场景隔离）
                         ├─ :8770 /control     远程查看/控制/截屏（仅局域网 + 同 token；安全动作拦截）
                         └─ :8770 /api/photo/* 补拍收件箱 API（同 token）
                                           │
              ┌────────────────────────────┼─────────────────────────────────┐
              ▼                            ▼                                 ▼
   官方 MAP API（出网）              LAN 本地模型（可选）               飞书机器人（默认推送）
   MiniCPM-V 4.7-1B 视觉 JSON       MiniCPM-V 4.7-1B llama.cpp          bot → 用户私聊（位置/隐患/置信度/现场图）
   MiniCPM-o 实时问答（语音模式）   :18081（不依赖 MAP 视觉）          回退：Server酱 / WxPusher
   VoxCPM2 语音播报
              │
              ▼
   板端确定性闭环：状态机 → 动作验证 → events.jsonl（SHA-256 链）/ audit.jsonl / ui_events.jsonl
   出网仅限推理帧 + 结构化事件；非连续录像、判定时刻抓单帧；不存原始视频流、不存原始音频
```

## 2. 线缆与固定检查表（真实现场）

| 项 | 正确做法 | 常见坑 |
|---|---|---|
| 供电 | USB-C **5V** 供电；线沿墙走线并做应力释放，不悬垂拉拽接口 | 不要把 USB 数据口当串口；数据口枚举为虚拟网卡 `10.8.161.1`（macOS 常见 `en8`） |
| 固定 | 1/4" 标准螺纹孔 + 桌面三脚架/软管夹/球头架；镜头斜俯视，同帧覆盖**灶台炉头 + 人手/操作位**；避开油烟直喷与逆光 | 高度/俯角不足会漏掉人手或灶台；不要只拍灶台不拍操作位 |
| 散热/安全 | 板子远离明火与蒸汽直喷；厨房测试时注意防水防油 | 不要把板子放在灶台正上方低处 |
| 屏幕/触屏 | 640×480 横屏；由 launcher 启动「灶灵 ZaoLing」App；界面有巡检/烹饪/语音三模式 | SSH 直跑 App 会和 launcher 抢显示/VO（`VO init failed`）；演示统一从 launcher 进 |
| 相机纪律 | 每轮拍完先 `close()` 再请求模型；进程持有相机时写 `/maixapp/modelbest/run/busy` | 不 close 就重开触发 `AX_POOL` 错误；MaixVision/其他应用占用相机时先退出 |
| 网络与时间 | 板端连 Wi-Fi JM301（`192.168.31.186` / mDNS `maixcam2-943c.local`）；等 **NTP 同步**后再判定/写哈希链 | 时钟未同步的批次时间戳不可信，不进入正式 `events.jsonl` |
| 手机接入 | 手机与板子同一 Wi-Fi；打开 `http://<板端IP>:8770/capture`（带同一 `--token`） | 手机不在同一局域网打不开；不要把 token 发到公开群/截图里 |
| 密钥 | 只放板端 `/root/.config/zaoling/map.env`（600，不入库）：`MAP_API_BASE` / `MAP_MODEL` / `MAP_API_KEY` / `FEISHU_APP_ID` / `FEISHU_APP_SECRET` / `FEISHU_OPEN_ID` | 不要写进仓库/文档/截图；管理台只显示「已配置/未配置」，不回显密钥 |
| 麦克风（近端 QA） | Mac 侧 USB 麦（EMEET SmartCam C60E 4K）采人声 → 归一 16k S16 PCM → 经 QA 近端注入链路送入板端（在 AEC 之后、duck 之前） | **板端无 USB 音频 host/card**；演示/文案统一写「近端输入路径」 |

## 3. 连接矩阵（谁连谁、走什么、边界是什么）

| 连接 | 方向/协议 | 入口/配置 | 已实测 | 边界 |
|---|---|---|---|---|
| 电源 | USB-C 5V | 物理口 | 真板长期运行 + 212.87s 默认省电复测；v2 soak 仅连续约 10h20m（未满 24h，已停） | **无 current/power 传感器**，不报瓦数；瓦数需外接 USB 功率计 |
| 支架 | 1/4" 螺纹 | 物理孔 | 真机安装与机位调校 | 仅一个固定机位；窗/门扩展位仅预留，需第二块板 |
| 摄像头 | 板内 CPM/Maix 相机 | `640×480` 单帧抓拍 | 真板巡检、做菜、语音三模式共用 | 只在判定时刻抓单帧；非连续录像；板端俯拍沸腾蒸汽段看不到明显白汽（已披露） |
| 触屏 | 板内 640×480 触摸 | 巡检/烹饪/语音三模式按钮 + 顶栏 | 真板 UI 截图与触摸操作实测 | 暗屏/休眠时第一下触摸只点亮，避免盲触误操作 |
| 补光灯 | 板内 `maix.light.Light`（pin B25） | 统一 cue 脉冲（`kitchen/feedback.py`） | 规范表与单测；真机灯默认关闭，休眠/唤醒状态恢复 | 真机实测中未点亮演示强依赖，按 `docs/FEEDBACK-SPEC.md` 规范 |
| 扬声器 | 板载 card 0 → `aplay -q -D plughw:0,1` | VoxCPM2 告警/教学/语音播报 + 本地提示音兜底 | 真板播报/告警实测 | 默认设备会报 `audio open error`；必须显式 `plughw:0,1`；TTS 失败降级提示音 |
| 内置麦 | 板载音频输入 | SenseVoice ASR、小灵唤醒、语音模式问答 | 真板顺序多轮 / 语音模式实测 | 顺序多轮与语音问答 |
| 近端 QA 音频 | Mac USB 麦 → QA 注入 | `scripts/qa_usb_capture.py` → 16k S16 PCM | 3 轮 USB 输入打断通过（AEC 160ms、VAD 触发、重放、新回答） | 仅近端输入路径；不是内置麦效果；`06_usb_barge.mp4` 仍缺（不阻塞）；视频 s09a–c 已用真实原声裁切、s09d 用真实语音界面截图 + 自动返回原模式说明，0 拍 MOTION MIMIC |
| 局域网管理台 | HTTP `:8770/` | `zaoling-console.service`（systemd，Restart=always） | 真板管理台 + 6 Tab + 统一 token | 仅私网/局域网；开启 `--lan` 必须配 `--token`；不要直接暴露公网 |
| 手机补拍 | HTTP `:8770/capture` | 手机浏览器一次多图上传；`batch` + 场景 `patrol`/`pantry` | 真板 + 手机实拍（视频 s04a–c） | 仅同一 Wi-Fi；照片只写入收件箱，分析与合并只在板端；两场景严格隔离 |
| 手机只读回看 | HTTP `:8770/capture` 历史/状态 | 上传状态、历史缩略图 | 真板与手机实测 | 只读本人上传图；看不到设备机位画面；不改状态机 |
| 远程控制 | HTTP `:8770/control`（同一站） | 开启态约 0.4–0.5s 上报、关闭 5s 最小心跳；截屏只存 `/dev/shm` | 真板开启/控制/安全拦截/截屏/关闭 + 4 条审计哈希（`docs/REMOTE-CONTROL-EVIDENCE-2026-12-28.md`） | 仅私网；**远程点「确认在场/解除告警」被拦截并写审计**；手机远程确认仍规划中 |
| 视觉模型（云） | HTTPS → `api.modelbest.cn/v1` | `MAP_API_BASE` / `MAP_MODEL=MiniCPM-V-4.7-1B` / `MAP_API_KEY` | 板上 3/3 成功，p50 1.29s / max 1.62s；真实厨房 W2 72 帧严格采集 | 出网为推理帧 + 结构化事件；缺配置拒绝启动（prod）；断网报 unknown 转人工 |
| 语音问答（云） | MAP `MiniCPM-o` 实时 | 语音模式 | 真板小灵唤醒 + 对话（视频 s05d，小灵回答保留原声；用户语音已匿名化） | 用户先唤醒再问答；不宣称无条件主动播报；近端输入路径支持随时打断 |
| 视觉模型（LAN） | HTTP `:18081`（Mac 侧 llama.cpp） | `MAP_API_BASE=http://<mac-lan-ip>:18081/v1`、`MAP_MODEL=MiniCPM-V-4_7-1B-Q4_K_M.gguf` | dev 默认同款；板端可显式覆写为 LAN 本地（`data/lan_local_vlm_board.json`） | 仅视觉可切 LAN；MiniCPM-o 语音仍走 MAP；Mac 与板必须同 LAN |
| 推送 | HTTPS → 飞书机器人私聊（默认）；Server酱/WxPusher 回退 | `FEISHU_APP_ID/SECRET/OPEN_ID` | 真板 danger 告警 → 真手机飞书推送，屏裁图无头像/token（视频 s05b） | 只推结构化告警 + 现场截图；凭据不入库；推送失败 sink 返回 False，不记已执行 |
| 证据链 | 板端本地 JSONL | `events.jsonl` / `audit.jsonl` / `ui_events.jsonl`，SHA-256 链 | 黄金路径 9 事件 chain ok；真板审计链校验通过 | 只存哈希/结构化事件与必要截图；公开仓只放聚合数字与脱敏截图 |
| 外部供电监测 | （未接入）USB 功率计 | — | 未做 | 如需瓦数必须外接硬件；软件不猜 |

## 4. 交互闭环（用户看到什么、板子做什么）

1. **巡检模式（灶台哨兵）**：固定机位抓单帧 → 预筛复用/重判 → MiniCPM-V 输出灶热/器具/人在场 JSON → 双模式状态机（在家/离开厨房 × 人在场 × 宽限）→ `safe / warn / danger / unknown` → 屏幕红/琥珀边框 + 语音 + 补光灯 + 飞书推送 → 事件写哈希链；异常时设备旁语音/触屏「确认在场」→ 90s 确认窗 → 降级为 `已确认在场`。`unknown` 转人工，不假报 `safe`。
2. **烹饪模式（灶台私厨）**：三源食材池（相机变化识别 / 手机补拍 / 语音口述，管理台食材本共享）→ 用户确认（未确认不推荐）→ 本地 163 道菜谱确定性检索 → 分步卡片 + 语音 + 计时 → 任务可挂起（「先停一下」）/恢复（「回来继续」）→ 完成后按需记入饮食记忆与营养粗估（±30%，非医疗建议）。
3. **语音模式（自由问答）**：顶栏「语音」或「小灵…」唤醒 → 带入当前页面/菜品/步骤/食材/计时/巡检结果/饮食记忆等上下文 → MiniCPM-o 实时回答 → 空闲约 25s 或点返回自动回到进入前模式；近端输入路径支持随时打断。
4. **手机交互**：`/capture` 一次选多张，选场景（巡检补拍 / 补充食材）→ 上传 → 回板端点「收补图」→ 板端消费并合并报告；`/control` 桌面/手机远程查看/控制/截屏，安全动作（确认在场/解除告警）远程不可点。
5. **省电与唤醒**：默认 30s 降亮 / 90s 熄屏；熄屏降相机到 1fps、静止巡检退避至 300s、VLM 复判窗口拉长到 180s；触摸、语音、告警、计时到点唤醒；背光值 `49.47→24.21→0`（12-22 基准）；默认 30/90 复测 212.87s / 2 轮，首帧唤醒 563/621ms（无功率计，不报瓦数）。

## 5. 上电前 60 秒自检

- [ ] USB-C 5V 已接、线缆有应力释放；支架螺纹锁紧，画面同时含灶台与操作位。
- [ ] 退出 MaixVision/其他占摄像头与音频的应用；launcher 里能看到并启动 **灶灵 ZaoLing**。
- [ ] Wi-Fi 连通、NTP 已同步；`ssh camai`（USB 优先，断则 WiFi）可达。
- [ ] `/root/.config/zaoling/map.env` 权限 600；`MAP_API_BASE/MAP_MODEL/MAP_API_KEY` 存在（运行 `python3 scripts/board_preflight.py --env-file ~/.config/zaoling/map.env`）。
- [ ] `zaoling-console.service` active；`:8770/`、`:8770/capture` 手机同 Wi-Fi 可开且带 token。
- [ ] 飞书「通知与硬件 → 发送飞书测试」能到手机。
- [ ] 音频：扬声器卡 0 / `plughw:0,1`；若要演示近端打断，Mac USB 麦已接好；文案统一写「近端输入路径支持随时打断」。
- [ ] **soak 状态**：W6 24h soak 已于 2027-01-01 18:00:58 CST 停止（约 10h20m，未满 24h）；当前无 soak 窗口限制，正常验收/部署前先确认 service inactive。
