# 灶灵 ZaoLing · 投稿淘汰阶段复审与全量总表（2026-12-27 复审）

> **2026-12-27 晚 R2 更新**：Desktop 真素材已摄入（`video/shots/01/07/09.mp4`、7 张派生图、66.2s 原声预剪 DRAFT、170s 动画 v3），最新复审与全量表见 `docs/SUBMISSION-READINESS-2026-12-27-R2.md`；本文件保留早间快照。

> 对象：`/Users/jace/code/zaoling`（品牌 **灶灵 ZaoLing**；公开仓库 `JaceHo/ZaoLing`，原 `JaceHo/kitchen-agent`；默认分支 `main`）。
> 本文件按「形式审查 → 初审 F1–F6 → 终评 W1–W6 → 获奖/传播」逐层复审，并给出全量材料、脚本、代码库总览。
> 原则：写得出证据的才写通过；未测/未通过如实标注，不拿草稿或未验证能力冒充终稿。本文件是 `SUBMISSION-READINESS-2026-12-23.md` 的 12-27 后续版本。

## 0. 结论先行（2026-12-27）

1. **本轮新落地（均已本地测试 + 已部署到真板 `/maixapp/zaoling`）**
   - **任务挂起/恢复会话栈**：`kitchen/task_stack.py` + `kitchen/board_ui.py` 集成。支持「停一下 / 先等等 / 暂停一下 / 接个电话 / 停一停」挂起当前做菜任务（保存步数、计时、食材池、偏好快照，LIFO 最多 4 层，落盘 `task_stack.json`），「回来继续 / 回到刚才的任务 / 恢复挂起的任务」恢复并重新计时；支持「刚才做到第几步 / 挂起了什么」查询和清空；不抢裸「继续 / 下一步」原语义。菜谱首页 live 预览右上角显示「⏸ 挂起 N 项 · 回来继续」。
   - **动作验证链**：`kitchen/action_verify.py`（`VerifiedActionRunner` + `verify_state`）实现「动作 → 验证（ack / state_ok / failed / unverified）→ 哈希链审计留痕」。已接入 harness `acknowledge_alert`（反馈 ack + 状态 state_ok + 审计 hash）、任务挂起/恢复状态验证（审计 meta.verify）、`_speak` 返回入队 ack；绝不把未验证写成功。
   - **内置麦声学打断复测**：真板 5 组探针完成并落盘 `data/board_barge_builtin_retest_2026-12-27.json`（脚本 `scripts/board_barge_probe.py`）。结论 **未通过**：TTS 播放期间 subband AEC 常态抑制约 0.3–8.1 dB（gate 10 dB 下 `ready_frames=0`，round1 外部人声未触发 interrupted）；强制降 gate=0 后由 TTS 回声自触发假打断并 `resumed`（gate0）；`fixed_delay_ms=0` 15s 不锁定（dyn0）。口径统一改为「**近端输入路径支持随时打断；内置麦声学打断未通过（2026-12-27 复测）**」，文档 + `claims_lint.py` 同步。
   - **文档口径刷新**：README / PITCH / EVAL / ENVIRONMENTS / USE-CASE-MATRIX / THREE-MODES / DEMO-SCRIPT 等全部改为「内置麦声学打断未通过（2026-12-27 复测）」；不再保留「复测中」措辞。
   - **真板部署**：`kitchen/task_stack.py`、`kitchen/action_verify.py`、`kitchen/board_ui.py`、`scripts/board_barge_probe.py` 已 scp 到板端；`python3 -m py_compile` 通过；`launcher.service` / `zaoling-console.service` / `zaoling-watchdog.service` 全部 active。
   - **视频分镜草稿 v2**：`scripts/make_demo_animatic.py` 更新做菜场景（挂起/回来继续）、留证场景（动作验证链）并重渲 `video/zaoling_demo_animatic_draft.mp4`；仍是带标注分镜草稿，真拍终稿仍需用户后续镜头替换 `video/shots/01..09.*`。
   - **短时 post-fix soak（clean）**：最终重部署后真板连续 361.95s / 13 samples，**0 次 App 重启、0 次管理台失败**，RSS 94.8–118.9MB、MemAvailable 最低 94.2MB；唯一 WARN 原因是 `stale_audit_samples=3`——空闲 45s 进入省电熄屏后按设计不再周期写巡检审计（只做环境采样，等画面变化唤醒），**不是进程崩溃/挂死**，更不能当 24h 通过。数据 `data/board_soak_postfix_20261227.json`（hostkind=board）；24h 长稳仍未完成。
2. **质量门禁**：见 §0.1；`claims_lint.py` PASS；`metrics_report.py` / `coverage_report.py` / `review_packet.py` 结果见下。
3. **仍卡投稿硬闸的缺口**：**F5 真板实拍成片**（当前仅动画分镜草稿）；**W2 真实厨房 6 场景×≥10 帧标签化动态评测 + 真实 unknown 率**（历史 822 轮/45.3h 以办公桌为主）；**W6 post-fix 24h soak 满时长**（当前仅 362s clean 短测 + 12-23 失败 24h 证据 + 321s 快照）。
4. **对 PineType 的补强点**：PineType 强在「通用 Computer Use 全双工插话 + USB HID 键鼠」；灶灵不转通用键鼠，而是用 **垂直厨房场景 + 全双工插话/任务挂起会话栈 + 动作→验证→哈希链留痕 + 离线/失败路径诚实边界** 做差异化。当前短板是「真板成片 + 真实厨房动态数字」，不是功能数量。

### 0.1 本轮质量门禁

| 门禁 | 结果 | 说明 |
|---|---|---|
| `python3 scripts/claims_lint.py` | **PASS**（19 files, 0 violations） | 新必含句「近端输入路径支持随时打断」「内置麦声学打断未通过」已入守卫；修掉旧 fixture 缺 EVAL 导致的 1 个失败测试 |
| `pytest tests/test_action_verify.py tests/test_task_stack.py tests/test_agent_harness.py tests/test_harness_ui_integration.py tests/test_cro_v4.py` | **38 passed** | 动作验证链 7 项 + 任务栈/UI 集成 9 项 + harness/UI/CRO 回归 |
| `python3 scripts/metrics_report.py` | recipes=163 · coverage=82/82 · tests=2258 → `data/metrics.json` / `docs/METRICS.md` | 指标由脚本生成，不手写 |
| `python3 scripts/coverage_report.py` | total=163 · pool=82 · covered=82 · ratio=1.0 · underused=0 · demo_high_freq 20/20 | 菜谱/食材覆盖可复算 |
| `python3 scripts/review_packet.py` | **PASS** · tests=2258 · chain ok(9) · pending=1 · fail=0 | 唯一 PENDING=真板实拍成片（F5） |
| 全量 pytest（最终 HEAD） | **PASS：2185 passed, 71 skipped, 0 failed（189.05s）** | `pytest -q tests`；直接 `pytest -q` 会误收集本地 scratch 备份导致同名 import mismatch，提交口径固定为 `tests` |
| 真板编译/服务 | **PASS**：`py_compile` OK；launcher/console/watchdog active | 板端 `maixcam2-943c` |
| 真板 post-fix 短测 soak（clean） | **WARN（非崩溃）**：362s / 13 samples / 0 restarts / 0 console failures / RSS 94.8–118.9MB（p50 101.7）/ HWM 121.9MB / MemAvailable min 94.2MB / console p50 34.7ms max 321.3ms；唯一 reason `stale_audit_samples=3`（熄屏休眠后无周期巡检审计，属省电设计，不是挂死） | `data/board_soak_postfix_20261227.json`（hostkind=board）；**24h 仍未跑** |

### 0.2 门禁回填

**2026-12-27 实测回填（最终 HEAD `57b5fa1`，已推送 GitHub `JaceHo/ZaoLing:main`）**

- **全量门禁复跑**：`pytest -q tests` → **2185 passed, 71 skipped, 2 warnings, 0 failed（189.05s）**；`claims_lint.py` → PASS（19 files, 0 violations）；`metrics_report.py` → recipes=163/coverage=82/82/tests=2258（`pytest --collect-only -q tests`）；`coverage_report.py` → ratio=1.0、underused=0、demo 20/20；`review_packet.py` → PASS tests=2258 chain ok(9) pending=1（仅 F5 成片）fail=0。
- **本轮顺带修掉的 7 个全量失败（均为可复现工程问题，不涉及造假）**：
  1. `task_stack.py` 的挂起口令曾把裸「暂停」抢走，和做菜计时「暂停」冲突 → 裸「暂停」保留给计时，`先暂停/暂停一下` 才挂起；补测试。
  2. `nutrition.py` 缺口推荐 `reasons[:3]` 把靠后的「清淡少盐」截掉 → 保留至多 4 条理由；补低钠场景通过。
  3. README 路径清单缺少 `kitchen/patrol.py` 等完整路径 → 恢复全限定路径，`test_z6` 通过。
  4. `test_omni_input_pacing` / `test_voice_mode_live_answer` 仍按旧签名/旧尾音窗口编写 → 对齐当前 `_send_barge_frames(ring,onset,jpeg)` 与 1.5s 尾音窗。
  5. `test_hw_test_bridge` 用冻结时间而 `_fresh_board` 写真实时间，且保存设置泄漏 `state.apply_runtime_limits` 到后续用例（导致 `test_journeys` 单跑过、全量挂）→ 改为真实时钟并加 autouse reset fixture。
  6. `test_journeys` 单跑通过、全量失败根因即上一条全局阈值泄漏；修复后连续两轮全量全绿。
  7. `metrics_report.py` 的 `pytest --collect-only` 原从仓库根收集，会撞上本地 `scratch/` 同名备份导致收集数漂移（2259→2261）→ 固定为 `pytest --collect-only -q tests`，现稳定 collected=2258。
- **GitHub 同步**：`github/main`（`aa4dc62`）与本地并发提交 `03a144d` 非 force 合并；解决 3 处文本冲突（品牌文档保留更精确措辞；console/手机补拍测试保留本地统一状态断言）；最终 merge commit `57b5fa1` 已推送 `https://github.com/JaceHo/ZaoLing` 的 `main`。
- **真板部署**：`task_stack.py`/`action_verify.py`/`board_ui.py` 已覆盖到 `/maixapp/zaoling/kitchen/`，`py_compile` 通过；launcher 重启后 App PID `18465` 连续运行 362s 无重启，console `failures=0`；短测 JSON 已拉回 `data/board_soak_postfix_20261227.json`。
- **仍不做成通过的项**：24h post-fix soak（未跑满）、真实厨房 6 场景 × ≥10 帧动态评测（未采）、真板实拍成片（未拍）、任务栈真板真人语音验收录屏（未录）。

---

## 1. 淘汰阶段复审（形式 → 初审 F1–F6 → 终评 W1–W6 → 获奖/传播）

### 1.1 形式审查 / 资格闸

| 检查项 | 状态 | 证据 | 淘汰风险 | 下一步 |
|---|---|---|---|---|
| 仓库可公开访问 | ✅ PASS | `https://github.com/JaceHo/ZaoLing` 公开；MIT `LICENSE`；12-27 改动已推送 `main`（`57b5fa1`） | 低 | 提交前再验匿名 GET raw 200 |
| 许可证 | ✅ PASS | `LICENSE`（MIT） | 低 | 无 |
| 硬规格：视频 ≤3 分钟 | ⚠️ 草稿满足 / 终稿缺 | `video/zaoling_demo_animatic_draft.mp4`（重渲 v2，仍草稿）；需真板实拍替换 | **高：草稿不能当终稿提交** | 用户补 `video/shots/01..09.*` 后重跑脚本 |
| 截止时间 | ⏳ 待执行 | 投稿截止 2027-01-15；初审 2 工作日反馈 | 中：流程性淘汰 | 建议 2027-01-10 前提交并留回执 |
| 敏感信息 | ✅ PASS | tracked 文件无密钥/私钥/`.env`；板端 audit 照片与 `audit.jsonl` 不入公开仓；`origin` 凭据不输出 | 低 | 提交前再跑一次扫描 |
| 口径一致 | ✅ PASS | `claims_lint.py` 19 文件 0 违规；内置麦口径已统一为未通过 | 低 | 每次改文案后重跑 |

### 1.2 初审硬闸（2 个工作日定生死，F1–F6）

| 编号 | 审核官会怎么杀 | 当前状态 | 现值证据 | 风险 | 闭环动作 |
|---|---|---|---|---|---|
| F1 动作←判定 | 只有聊天/预装 demo 换皮，模型判定不驱动动作 | ✅ PASS | `kitchen/replay.py` 回放 score→tier→planned/executed；`scripts/golden_path_demo.py` 事件链；`kitchen/agent_harness.py` observe→decide→act→verify→remember；动作验证链已接入 `acknowledge_alert`/任务挂起恢复 | 低 | 视频第一幕给「判定→动作」；答辩给 `verify` 证据 |
| F2 硬件真参与 | 全程 Mac 录屏，板子只当屏幕/喇叭 | ✅ PASS | `data/board_evidence.json`、`map_latency.json`、`board_p0_p1_evidence.json` 均 `hostkind=board`；本轮真板 5 组内置麦探针 + 部署验证 | 低 | 成片保留板端实拍 + 板端画面 |
| F3 场景具体可验证 | 万能助手，没有黄金链路/成功判据 | ✅ PASS | 主链「离开厨房 + 灶热 + 无人 → warn 30s → danger → 喊话/推送」；第二幕「盘点→推荐→拿菜→分步/计时」；新增任务挂起/恢复与动作验证链闭环 | 低 | 视频按黄金链路收束，不堆功能 |
| F4 过程可复现 | 仓库私有/缺件/数字无分母 | ✅ PASS | 仓库公开；README 一键命令；`data/metrics.json` + `docs/METRICS.md`；`review_packet.py`；本轮新增单测/证据均落盘 | 低 | 提交前全量 pytest + strict |
| F5 流程规格 | 入口弄错/视频超时/非真实场景/拖到最后一刻 | ⚠️ PARTIAL | 分镜草稿 v2 已重渲；**真板实拍成片未补** | **高（当前最大）** | 按 `video/SHOTLIST.md` 补 01/02/04/05/06/07/08/03 镜头并重渲 |
| F6 真实性与合规 | 合成冒充真实、隐私/版权/口径自相矛盾 | ✅ PASS（有护栏） | 草稿每页标 ANIMATIC DRAFT；真板证据独立；`claims_lint` 守卫；手机远程确认标规划中；内置麦复测未通过如实落盘（含 gate0 假打断证据） | 中：草稿误交 | 成片保留口径；不把草稿命名成最终片 |

**初审结论**：F1/F2/F3/F4/F6 已成硬证据；**F5 真板实拍成片**仍是唯一硬缺口。

### 1.3 终评胜负手（W1–W6，零和四维）

| 编号 | 胜负手 | 当前状态 | 证据/数字 | 主要风险 | 升级 / 赢点建议 |
|---|---|---|---|---|---|
| W1 机制主张 | 一句可复述、别家没有的机制 | ✅ 强 | 三层护栏：① 决策时序（盘点→推荐→拿菜）② 双模式时序状态机（离画框≠离开厨房，30/60s 宽限）③ SHA-256 哈希链；本轮新增「动作→验证→留痕」与「任务挂起/恢复会话栈」 | 首屏只说「厨房安全摄像头」会被同质化 | 首屏固定讲「一块板，三种模式：巡检 / 烹饪 / 语音」+「离画框 ≠ 离开厨房」；第二幕加「先等等 / 回来继续」 |
| W2 数字与失败路径 | 可复算数字、条件、失败降级 | 🟡 中强（历史统计已补，真实厨房动态仍缺） | 板端 MAP 3/3 p50 1.29s/max 1.62s；静态预筛 58.3%/75.0%；历史审计 822 轮/45.3h unknown 3.53%（目标 3.68%）、预筛 94.3%、帧差动态 5.1%；断网→unknown；MAP 抖动→TimeoutError unknown；163 菜谱/82 覆盖；本轮新增内置麦失败实验 5 组 JSON | 历史场景是**办公桌**不是厨房；不能把 5.1% 当真实厨房动态率；评委追问小时费用 | **最高性价比升级（4–8h，0 现金）**：现场采真实厨房 6 场景×≥10 帧（开火/关火/蒸汽/人进出/遮挡/断网），出标签化可复算 JSON + unknown 率；视频保留 5–8s 失败路径 |
| W3 模型相关性 | MiniCPM 是承重墙，不是贴牌 | ✅ 强 | VLM MiniCPM-V 4.7-1B；Omni qa 默认 MiniCPM-o 5.5 Realtime（2026-12-24 起 4.5 Realtime 已 404 下线）/ dev 本机 MiniCPM-o 4.5 GGUF；SenseVoice ASR；YOLO11 Pose 本地旁证；`model_contrib` 逐轮记录；本轮内置麦复测揭示 AEC 真实限制并如实记录 | 菜谱确定性检索可能被误读「不用模型」；内置麦不通过 | 视频明确「模型做看/听/问，确定性工程做菜谱与兜底」；保留 MAP 抖动 unknown 与内置麦失败证据；08 后半自动架构一页图如实分三层 |
| W4 传播价值 | 故事、画面、记忆点 | 🟡 中 | 170s 分镜草稿 v2（真实管理台/手机/板端截图+合成配音）；「省 15–25 元/顿」「先等等 / 回来继续」 | 草稿无真人/真板实拍，传播力弱 | 补 6–8 个真拍镜头（板端三目标、danger 喊话、设备旁确认、做菜步骤、挂起恢复）；开头 5 秒真实厨房钩子 |
| W5 文档-代码-演示一致 | 数字/日志/视频能互相对上 | ✅ 强 | `claims_lint` 19 文件 0 违规；事件哈希链 + 动作验证 meta；`review_packet` 自动汇总；本轮新增 `docs/SUBMISSION-READINESS-2026-12-27.md` 与 5 组 barge 证据 | 成片剪辑后忘重跑门禁 | 成片后更新 REVIEW-PACKET/METRICS/READINESS 再跑 strict；本文件为内部作战表 |
| W6 完整度/成熟度 | 真正常驻，不掉链子 | 🟡 中强（自恢复/soak 工具/吞吐修复已补，24h 未满） | 后台巡检解耦；看门狗 kill -9 **3.523s 恢复**；soak 发现并修管理台 OOM（`data/board_soak_*.json`，API 1.37–1.66s）；post-fix 短测（294s SMOKE + 本轮 362s clean 板端 soak：0 重启/0 console 失败、WARN 仅来自熄屏休眠后巡检审计静默，见 `data/board_soak_postfix_20261227.json`）；省电真板实测背光 49.47→24.21→0、预览 4.66→1.06fps；24h 旧测 FAIL 如实保留（`board_soak_24h.json`） | **24h post-fix 长稳未满**；内置麦声学打断未通过（2026-12-27）；手机远程确认未做 | **第二优先（4–8h 过夜，0 现金）**：真板跑 post-fix 24h soak 并落盘 JSON（看门狗/退避 + 日志轮转），用真实日志回答「会不会挂」；手机远程确认保持「规划中」不吹 |
| 获奖/传播 | 从过初审到拿主奖/社区资源 | 🟡 有上升空间 | 机制+三模式+真板+哈希链+动作验证+诚实边界（含 AEC 失败实验） | 故事仍停在功能层，缺真实家庭一餐/一次告警完整叙事 | 剪一条 45–60s「离开厨房→预警→回来继续做饭」故事版 + 170s 完整版；答辩用 OOM→修复→复测、AEC 失败→不吹 作为工程诚实证据 |

---

## 2. 全量总表：aspects / status / todos / time-cost / 升级与获奖点

> 工时按已有代码/素材估算；**新增直接现金成本≈0**（已有松果 CAM、USB 麦、开源工具/本机 ffmpeg；MAP token 按实际用量计费，当前未计量）。
> 时间单位：人时（h）或工作日（d）；「进行中」不写成完成。

| # | 方面（Aspect） | 当前状态（Status） | 剩余 Todo | 时间/成本 | 升级/获奖点建议 |
|---|---|---|---|---|---|
| 1 | 品牌与定位（灶灵 ZaoLing / 巡检·灶台哨兵 / 烹饪·灶台私厨 / 语音·自由问答） | ✅ 已统一（README/PITCH/UI/文档）；保留 app id `zaoling`、包名 `kitchen` 兼容契约 | 无 | 0 | 首屏一句「一块板，三种模式」；语音是跨模式入口，不单列专家；答辩不展开内部旧名 |
| 2 | 安全核心：同帧三目标 + 双模式状态机 + unknown | ✅ 已实现并测试；MAP 抖动/断网→unknown 已实测 | 真实厨房 6 场景标签化动态评测；保留 unknown 视频样本 | 4–8h + 厨房时段；0 现金 | **W2 最高性价比升级**：讲「离画框≠离开厨房」「看不清报 unknown 转人工」 |
| 3 | 切页/Omni 后台巡检 + 全局告警（P0-1） | ✅ 已修：烹饪/复盘/Omni 后台巡检；复用主线程帧；全局告警条；Omni 语音告警暂存补播 | 真板 10 分钟冒烟留日志/视频 | 1h | 「做菜/问 AI 时安全也不下线」直接对应 W1/W6 |
| 4 | 预筛节流 `max_reuse_sec=60` + 历史节省率 | ✅ 已实现并测；历史审计 19 会话/2277 次目标省 94.3% | 真实厨房动态帧跳过率（历史为办公桌） | 2–4h；0 现金 | W2：「不重复烧模型」+真实节省比例，诚实标注办公桌边界 |
| 5 | Omni 实时问答与语音打断 | 🟡 **部分**：顺序多轮通过；QA USB 输入 3 轮通过；**内置麦声学打断 2026-12-27 复测未通过**（AEC 常态抑制 0.3–8.1dB、gate0 假打断、动态延迟不锁定，证据 `data/board_barge_builtin_retest_2026-12-27.json`） | 不再把内置麦当通过项；如继续攻需修 far 参考/AEC 或换近场麦（1–2d，可选）；录 QA USB 近端有效镜头 | 录镜头 0.5h；DSP 返工 1–2d（可选） | W3/W6：MiniCPM-o 官方模型亮点；用「发现 AEC 限制并如实收口」当工程诚实证据 |
| 6 | 灶台私厨（163 菜谱 / 82 覆盖 / 三源食材池 / 手机补图） | ✅ 已实现；163 道菜谱、常见池 82/82、高频 20/20 | 拍真实台面→食材池确认→推荐→步骤卡/计时；手机补图镜头 | 1–2h（录制） | W1 时序护栏（推荐先于拿菜）+ W4 省 15–25 元/顿故事 |
| 7 | 任务挂起/恢复会话栈（新） | ✅ 内核 + 板端 UI 集成 + 9 项测试通过 + 已部署真板；支持挂起/恢复/状态查询/清空/嵌套切换，LIFO≤4，落盘 `task_stack.json`，预览徽标可见 | 真板真机语音说「先等等 / 回来继续」验收录屏；Omni 实时模式内截获「先等等」尚待接 | 0.5–1h 真机验收；接 Omni 0.5–1d（可选） | **对比 PineType 的全双工插话点**：用「停一下 / 接个电话 / 回来继续」演示任务挂起恢复，W4 故事钩子 |
| 8 | 动作验证链（新） | ✅ `kitchen/action_verify.py` + `board_ui.py` 已接入 `acknowledge_alert`、任务挂起/恢复审计、`_speak` 入队 ack；7 项测试通过；审计 meta 带 `verify` + `action_id`，哈希链可复核 | 扩展到更多动作（timer 到点推送、模式切换）可选；录一条审计 verify 证据镜头 | 0.5h 补镜头；扩展 2–4h（可选） | **对比 PineType 的 Computer Use 补强点**：强调「动作发出≠生效」→ 验证后再留痕；评审可现场 `verify_audit_chain` |
| 9 | 家庭饮食记忆与营养粗估 | ✅ dev 已验证；真板营养条有截图；边界清楚（±30%、非医疗） | 真板审计页饮食筛选补一张截图；真实称重对照未测（不强求） | 1h | W6 产品化亮点：家庭常驻记忆；守住非医疗边界 |
| 10 | 管理台 + `/capture` 手机站（8770） | ✅ 已实现且修性能：看板只验最近 12 条照片 + 哈希缓存；板端 dashboard 1.37–1.66s；六 Tab/补拍/导出/菜谱详情 | 手机远程确认「我在这里」= 规划中（若做需 1–2d + 链路/安全测试）；补真实推送/手机页镜头 | 0 或 1–2d（可选） | 讲「设备在场零手机，不在场手机补位」；手机远程确认未实现前不宣称 |
| 11 | 通知升级链（飞书默认/Server酱/WxPusher） | ✅ 单向推送已实现；管理台测试消息 | 录一段真实 danger 推送到达画面 | 0.5h | W5：判定→语音→推送→事件链闭环在同一时间轴 |
| 12 | 闲时省电 / 快速唤醒 | ✅ 真板实测：背光 49.47→24.21→0；触摸/语音唤醒 156ms/267ms；预览 4.66→1.06fps；CPU 32.94%→20.03% | 24h 含省电/语音唤醒长稳；`--idle-sleep-audio` 真机未测 | 过夜 + 1h | W6：「省电不省安全」；无功率计不写瓦数 |
| 13 | 真实厨房动态评测（6 场景×≥10 帧） | ❌ **未完成**：已有历史审计 unknown/预筛/帧差（办公桌为主）+ 厨房静态小样本 + 断网轮，不能冒充真实厨房动态 | 现场采 6 场景各 ≥10 帧，固定标签跑默认 VLM/预筛，出可复算 JSON | 4–8h + 厨房时段；0 现金 | **W2 最高性价比升级**：把「真实厨房动态未测」补成小样本统计 + 条件 |
| 14 | 长稳 / 看门狗 / 异常自恢复 | 🟡 中强：看门狗 kill -9 **3.523s**；soak 工具 + OOM 修复；post-fix 294s SMOKE + 本轮 362s clean 板端 soak（0 重启/0 console 失败；WARN=熄屏休眠审计静默）；**post-fix 24h 未满**；旧 24h FAIL 保留 | 跑满 post-fix 24h soak 并落盘 JSON；补日志轮转/内存趋势结论 | 过夜；0 现金 | **W6 第二优先（4–8h 过夜）**：用「发现 OOM→修复→复测」回答「会不会挂」；不把短测写成 24h 通过 |
| 15 | 模型贡献可查 `model_contrib` | ✅ 已加：视觉调用/预筛复用/到期重判/本地 CV 旁证/音频接口状态 | 视频/答辩引用该字段；补真实巡检事件例子 | 0.5h | W3 防「贴牌」：哪个模型做了哪一步逐轮可查 |
| 16 | 视频 / 传播素材 | 🟡 分镜草稿 v2 已重渲（170.05s，9 段，合成配音，明确标 draft）；**08 后半 10s 已自动插入本地 MiniCPM 三层架构一页图（由 docs 生成，无需用户提供）**；`video/shots/` 真拍文件仍为 0 | 按 `docs/VIDEO-SHOT-PROVIDE-AUDIT-2026-12-27.md` 补 P0 5 段 + P1 6 段真拍镜头；`08_a.mp4` 可只替换 08 前 8s 证据镜头；用户提供后重跑脚本 | 拍摄 2–4h + 重渲 1–2h；0 现金 | **F5/W4 第一优先级**：真板实拍 + 真实厨房故事；前 5 秒钩子；加挂起/恢复镜头 |
| 17 | 文档与口径 | ✅ 本轮刷新 README/PITCH/EVAL/ENVIRONMENTS/USE-CASE-MATRIX/THREE-MODES/DEMO-SCRIPT + 本文件；claims_lint PASS | 跑 metrics/coverage/review_packet 回填；成片后同步视频名/评测数字 | 0.5–1h | W5：「数字—证据—视频」一一对应 |
| 18 | GitHub / 许可 / 可复现 | ✅ 公开、MIT；本轮新增内核/测试/证据/文档待 commit/push（需处理 github/main behind 1） | 提交本次改动并验匿名 raw；提交前敏感扫描 + strict | 20min | F4：审核可匿名复跑 |
| 19 | 投稿流程（问卷/回执/截止） | ⏳ 待提交 | 填作品问卷、存回执、盯 2 工作日初审反馈；最晚 2027-01-15 | 1h | 设 2027-01-10 内部截止，避免流程淘汰 |
| 20 | 撞车终扫 | ⏳ 计划 2027-01-09～12 | 按 `docs/COMPETITION.md` 做 GitHub/B站/小红书/Discord 扫描并留痕 | 2h | 附 10 行《撞车对照表》强化差异化（对比 PineType 等） |

**成本小结**：新增硬件/软件现金≈0；剩余工时约 **2–4 个工作日**可清零投稿硬缺口（真拍成片 3–6h、真实厨房动态评测 4–8h、post-fix 24h soak 过夜、真机任务栈验收 1h）；MAP token 费用未计量，不编造。

---

## 3. 文档 / 材料总览（全量）

| 材料 | 作用 | 状态 | Todo / 时间 | 升级/获奖建议 |
|---|---|---|---|---|
| `README.md` | 总入口、架构、快速开始、口径 | ✅ 已刷新（内置麦未通过口径 + 指标入口） | 成片后补最终视频链接 15min | 保持第一屏「一块板，三种模式」 |
| `docs/PITCH.md` | 申报文案/隐私精确口径 | ✅ 已刷新；claims_lint 守门 | 无 | 问卷/视频字幕沿用精确口径 |
| `docs/PROJECT.md` | 项目说明与版本演进 | ✅ 已刷新 | 无 | 答辩补充真实用户故事 |
| `docs/EVAL.md` | 实测数字与诚实边界 | ✅ 本轮补内置麦 5 组复测结论与证据路径 | 补真实厨房 6 场景 JSON | 把「未测」变「有条件小样本」 |
| `docs/ENVIRONMENTS.md` | dev/qa/板端环境与声学边界 | ✅ 本轮更新内置麦复测未通过细节 | 无 | 评委复现入口 |
| `docs/USE-CASE-MATRIX.md` | 用例矩阵（H3 语音/打断） | ✅ 本轮更新口径 | 无 | 强调近端路径可用 + 内置麦边界 |
| `docs/THREE-MODES.md` | 巡检/烹饪/语音三模式 | ✅ 本轮更新口径 | 无 | 三模式对外统一说法 |
| `docs/DEMO-SCRIPT.md` | 170s 分镜与拍摄约束 | ✅ 与视频草稿 v2 一致（08 含自动架构一页图） | 补真拍镜头按此拍 2–4h | 前 5 秒加真实钩子；加挂起/恢复台词 |
| `docs/VIDEO-SHOT-PROVIDE-AUDIT-2026-12-27.md` | 视频/截图/W2 帧缺口审计：P0/P1/P2 文件名、拍什么、验收口径、口径红线 | ✅ 本轮新增 | 用户按表补 P0/P1 与 W2 数据 | 把「缺素材」变成可直接执行的拍摄清单；架构一页图明确无需用户提供 |
| `docs/SUBMISSION-READINESS-2026-12-27.md` | 本文件：淘汰阶段复审 + 总表 + 总览 | ✅ 本轮新增 | 每次阶段推进更新 | 内部作战表 |
| `docs/SUBMISSION-READINESS-2026-12-23.md` | 12-23 历史快照 | ✅ 保留（12-27 版本为准） | 无 | 历史对照 |
| `docs/COMPETITION*.md` / `docs/README-SOTA-AUDIT-2026-12-26.md` / `docs/S2-EDGE-SOTA-AUDIT-2026-12-22.md` | 历史竞争/ SOTA 审计 | ✅ 历史审计；README-SOTA 注记已更新 | 无 | 答辩引用「多轮自审」 |
| `docs/METRICS.md` | 可复算硬数字真源 | 🟡 待重跑 `metrics_report.py` | 5min | 不手改数字 |
| `docs/REVIEW-PACKET.md` | 评审证据包（自动生成） | 🟡 待重跑；成片后 `--strict` | 5min | 提交闸门 |
| `docs/SUBMISSION.md` / `docs/SUBMISSION-CHEATSHEET.md` | 投稿对照/一页速查 | ✅ 公开、分镜草稿口径 | 成片后更新最终文件名 15min | 评审 5 分钟能看完 |
| `docs/HARNESS-MEMORY.md` | 统一 Harness/经验记忆/动作验证 | ✅ 已更新到现实现状 | 补 `action_verify` 证据示例 15min | W1/W5 工程亮点 |
| `docs/ENVIRONMENTS.md` / `docs/LOCAL-MODEL.md` / `docs/MODEL-CONTRIBUTION.md` | 环境与模型贡献 | ✅ | 无 | W3 防贴牌 |
| `docs/NUTRITION-MEMORY.md` / `docs/POWER-SLEEP.md` / `docs/CONSOLE.md` / `docs/FEEDBACK-SPEC.md` | 专项规格 | ✅ | 无 | 边界清楚 |
| `docs/ARCHITECTURE-UPGRADE-2026-12-21.md` / `MODEL-UPGRADE-AUDIT-2026-12-23.md` / `RECIPE-DATA-AUDIT-2026-12-26.md` | 架构/模型/菜谱审计 | ✅ | 无 | 复算入口 |
| `data/board_barge_builtin_retest_2026-12-27.json` | 内置麦声学打断 5 组复测证据 | ✅ 本轮新增 | 无 | W2/W5 诚实失败路径 |
| `data/board_dynamic_eval.json` | W2 历史审计/预筛/帧差聚合 | ✅ | 现场重采真实厨房后复算 | W2 可复算 JSON（标注办公桌边界） |
| `data/board_watchdog_restart_test.json` | W6 kill -9 自恢复实测 3.523s | ✅ | 可多次采样取 p95 | W6 硬证据 |
| `data/board_soak*.json` | soak 工具 + pre-fix FAIL + post-fix SMOKE/快照/本轮 362s clean | ✅/🟡 | 补 post-fix 24h | W6 发现→修复→复测 |
| `data/board_soak_24h.json`（板端） | 12-23 24h FAIL 证据（console 失败/内存低） | ✅ 如实保留 | 不用它冒充当前通过 | 历史失败 → 修复对照 |
| `video/zaoling_demo_animatic_draft.mp4` | 170.05s 分镜草稿 v2（08 前 8s 事件链 + 后 10s 自动架构一页图） | 🟡 已重渲（draft） | 真拍镜头替换 `video/shots/01..09.*`（08 可用 `08_a.mp4`）后重跑 | F5 第一缺口 |
| `video/SHOTLIST.md` / `video/shots/README.md` / `video/storyboard_contact_sheet.png` / `video/slides/*` | 分镜表与替换说明 | ✅ 更新口径（含 `08_architecture.png`） | 随真拍镜头更新 | 拍摄清单 |
| `assets/demo/architecture_one_pager.png` | 从 `docs/MODEL-CONTRIBUTION.md` + `docs/LOCAL-MODEL.md` 自动生成的本地 MiniCPM 三层混合架构一页图（1920×1080） | ✅ 本轮新增（08 后半自动插入，无需用户提供） | 模型/数字口径更新时重跑 `scripts/make_architecture_onepager.py` | W3 防贴牌；答辩一页图 |
| `assets/demo/*.png` / `assets/brand/*` | 真实界面截图/品牌素材 | ✅ | 无 | 视频/答辩素材 |
| `LICENSE` / `data/metrics.json` / `data/golden_path.dev.json` / `data/map_latency.json` / `data/board_offline_failure.json` 等 | 许可/硬数字/黄金链路/延迟/断网证据 | ✅ | 随门禁刷新 | F4 可复算 |

---

## 4. 脚本总览（按用途）

| 脚本 | 作用 | 状态 | Todo / 时间 | 升级/获奖建议 |
|---|---|---|---|---|
| `scripts/board_barge_probe.py` | 真板内置麦声学打断探针（AEC 遥测/mic-only/事件 JSON） | ✅ 新增，已 scp 板端 | 可加 NLMS 对比（可选 1–2d） | 把「AEC 能力边界」做成可复算实验 |
| `scripts/board_dynamic_eval.py` | 历史/真实动态帧评测与未知率/帧差聚合 | ✅ 历史 822 轮 JSON；缺真实厨房 6 场景 | 现场采 6×≥10 帧 4–8h | **W2 最高性价比升级** |
| `scripts/board_watchdog.py` | 看门狗（interval 5s/退避 5–60s/死 PID 清理） | ✅ kill -9 3.523s 恢复 | 补真板日志轮转 | W6 成熟度证据 |
| `scripts/board_soak.py` | 板端长稳采样（内存/RSS/console/audit） | ✅ 工具稳定；post-fix 362s clean 已落盘（0 重启，WARN=休眠审计静默）；24h 未满 | 过夜跑满 24h | W6「会不会挂」 |
| `scripts/make_demo_animatic.py` | 分镜草稿生成与真拍替换重渲（支持 08 分段 + `08_a.mp4` 分段替换 + full_image 架构页） | ✅ v2 已重渲（draft）；待真拍镜头 | 用户补镜头后 1h 重渲 | F5/W4 第一优先 |
| `scripts/make_architecture_onepager.py` | 从 `docs/MODEL-CONTRIBUTION.md` + `docs/LOCAL-MODEL.md` 确定性绘制 1920×1080 架构一页图 | ✅ 本轮新增 | 模型/数字口径更新时重跑 | W3 模型贡献一页看懂；08 自动插入 |
| `scripts/qa_usb_capture.py` | QA USB 输入路径近端声学验证 | ✅ 历史 3 轮通过 | 录近端演示 30min | 支撑「近端可用 + 内置麦未通过」 |
| `scripts/claims_lint.py` | 对外口径守卫（禁词/必含句/旧数字） | ✅ PASS 19 文件；新口径入守卫 | 改文案后随手跑 | W5/F6 防夸大 |
| `scripts/metrics_report.py` / `coverage_report.py` / `review_packet.py` | 硬数字/菜谱覆盖/评审证据包生成 | ✅ 待本轮重跑回填 | 5–10min | 提交闸门 |
| `scripts/golden_path_demo.py` / `replay.py`（kitchen） | 黄金链路 score→tier→action 回放 | ✅ | 录一条 CLI 证据 15min | F1 初审硬闸 |
| `scripts/coverage_report.py` / `validate_recipes.py` / `audit_recipes.py` / `enrich_recipe_timers.py` | 163 菜谱数据校验/覆盖/计时富化 | ✅ | 无 | W2 数据可复算 |
| `scripts/board_power_bench.py` / `board_preflight.py` / `board_run.py` | 省电真板实测/预检/板端运行入口 | ✅ 省电实测有数据 | 无 | W6 省电不省安全 |
| `scripts/deploy_zaoling.sh` / `deploy_qa.sh` / `verify_env.py` / `console.py` | 部署/环境校验/管理台入口 | ✅ | 无 | F4 复现入口 |
| `scripts/demo_dev_angles.py` / `demo_usecase_matrix.py` / `diet_memory_demo.py` / `journey_demo.py` | 演示/用例/饮食/旅程脚本 | ✅ | 无 | 答辩演示脚本 |
| `scripts/eval_voice_router.py` / `scripts/lan_local_vlm.py` / `scripts/audit_report.py` | 语音路由评测/局域网本地 VLM/审计报告 | ✅ | 无 | W3 模型贡献证据 |
| `scripts/fetch_recipes.py` / `gen_recipes.py` / `original_rewrites.py` / `rebuild_original_recipes.py` / `curate_recipe_steps.py` | 菜谱数据管线 | ✅ | 无 | 数据来源/许可可复算 |
| `scripts/audio_setup.py` / `dev_audio_loop.py` / `patch_sensevoice_pcm.py` / `clean_logs.py` / `repair_logs.py` / `clean_board_logs.py` / `bench_remote_load.py` | 音频/日志/远程负载辅助 | ✅ | 无 | 运维可复现 |

---

## 5. 代码库总览（`kitchen/` 与测试）

| 模块/文件 | 作用 | 状态 | Todo / 时间 | 升级/获奖建议 |
|---|---|---|---|---|
| `kitchen/board_ui.py` | 板端 640×480 UI 主循环、语音路由、Harness 集成、任务栈/动作验证接入 | ✅ 本轮改：任务栈挂起/恢复/徽标 + `action_runner` + 审计 verify + `_speak` ack；38 项相关测试通过；已部署真板 | 真机语音验收录屏 0.5h | 视频主镜头来源 |
| `kitchen/task_stack.py` | 任务挂起/恢复 LIFO 会话栈内核（≤4 层、JSON 原子写、坏文件容错） | ✅ 本轮新增 + 单测 | 接 Omni 实时内截获（可选 0.5–1d） | **对比 PineType 的全双工插话差异化** |
| `kitchen/action_verify.py` | 动作验证链内核（before/after 快照、ack/state_ok/failed/unverified、审计 meta） | ✅ 本轮新增 + 7 项测试 | 扩展 timer/模式切换动作（可选 2–4h） | **「动作→验证→留痕」可现场复核** |
| `kitchen/agent_harness.py` | observe→decide→act→verify→remember 统一 Harness | ✅ 既有；本轮 action 返回 verify 字段被验证链复用 | 可在 verify 汇总 action_verification（可选 1–2h） | W1 机制核心 |
| `kitchen/audit_log.py` | SHA-256 哈希链审计/照片哈希/链校验 | ✅ 既有；动作验证写 meta.verify | 无 | W5 留痕核心 |
| `kitchen/continuity.py` / `voice_flow.py` | 跨重启续做/语音流程 | ✅ 既有；任务栈复用 continuity 快照 | VoiceFlow 非板端路径未接任务栈（可选） | 用户故事「回来继续」 |
| `kitchen/state.py` / `patrol.py` / `patrol_cadence.py` / `prefilter.py` / `vision.py` / `perception.py` / `local_cv.py` | 安全状态机、巡检节流、VLM/本地旁证 | ✅ 既有；历史统计/断网/MAP 抖动用例 | 真实厨房 6 场景 4–8h | W1/W2/W3 |
| `kitchen/omni_realtime.py` / `omni_aec.py` / `omni_barge.py` / `omni_worker.py` / `voice_service.py` / `voice_workers.py` / `voice_attention.py` / `voice_ctl.py` / `voice_profiles.py` / `audio.py` | Omni 实时问答、AEC/duck、打断判定、语音服务 | 🟡 顺序多轮/QA USB 通过；内置麦复测未通过（2026-12-27 证据） | 修 far 参考/AEC 或换近场麦（1–2d 可选） | 不吹内置麦；用失败实验证明边界 |
| `kitchen/cooking.py` / `continuity.py` / `recipes.json` / `recipe_qa.py` / `ingredient_pool.py` / `nutrition.py` / `nutrition_data.py` / `diet_memory.py` / `diet_dialogue.py` / `culinary_tips.py` | 菜谱/步骤计时/食材池/营养粗估/饮食记忆 | ✅ 163 菜谱/82 覆盖/高频 20/20；任务栈可挂起恢复做菜 | 录真实做菜/挂起恢复镜头 1–2h | W1/W4 |
| `kitchen/experience_memory.py` / `pantry_store.py` / `household_presets.py` / `settings.py` / `social.py` / `notifier.py` / `photo_inbox.py` / `briefing.py` | 经验记忆/食材库/家庭预设/通知/手机补图/简报 | ✅ 既有 | 录通知/补图镜头 0.5h | W4/W6 |
| `kitchen/console.py` / `hw_test.py` / `hw_key.py` / `camera.py` / `board.py` / `power.py` / `feedback.py` / `log_health.py` / `events.py` / `qa_trace.py` | 管理台/调试桥/相机/电源/反馈/日志 | ✅ 既有；OOM 修复后 dashboard 1.37–1.66s；本轮一并部署 board_ui 后服务 active | 真板远程确认仍规划中 | W6 稳定性 |
| `kitchen/replay.py` / `actions.py` / `interaction.py` / `user_text.py` / `context_router.py` / `relation_index.py` / `visual_verify.py` / `local_voice.py` / `local_omni.py` / `dev_mimic.py` / `brand.py` / `http_ssl.py` | 回放/动作/交互/视觉步骤验证/本地语音等 | ✅ 既有 | 无 | F1/F4 |
| `tests/`（161 个测试文件） | 单测/集成/真板证据回归 | ✅ 本轮新增 `test_action_verify.py`、`test_task_stack.py`；既有 63 项 continuity + harness 等；全量结果见 METRICS | 全量 pytest 回填 | F4 可复算 |

---

## 6. 提交前 72h 清单

- [ ] 用户补真拍镜头到 `video/shots/01..09.*` → 重跑 `make_demo_animatic.py` → 更新 `video/` 终稿名与 `DEMO-SCRIPT`（F5/W4）。
- [ ] 真实厨房 6 场景×≥10 帧标签化动态评测 → `data/board_dynamic_eval_*.json`（W2，4–8h）。
- [ ] 真板 post-fix 24h soak 过夜跑满 → 落盘 JSON，并与旧 24h FAIL 对照（W6）。
- [ ] 真板语音验收「先等等 / 回来继续 / 刚才做到第几步」并录屏；可选录一条 `acknowledge_alert` verify 审计镜头（W1/W4）。
- [ ] 重跑 `metrics_report.py` / `coverage_report.py` / `review_packet.py`（成片后 `--strict`）/ `claims_lint.py` / 全量 pytest。
- [ ] commit 本轮改动并 push GitHub（先 `git fetch github` 处理 behind 1，不 force）；匿名 raw GET 复核。
- [ ] 2027-01-10 前提交问卷并存回执；2027-01-09～12 做撞车终扫。
