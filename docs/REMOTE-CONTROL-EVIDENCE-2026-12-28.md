# 远程控制 · 真板证据包（2026-12-28）

> 采集对象：松果 CAM `maixcam2-943c` · 统一站 `http://192.168.31.186:8770`
> 采集窗口：2026-12-28 12:30:09–12:30:21 CST（脚本总耗时 12.3s，含关闭后 5s 心跳复核）
> 原始证据：`data/remote_control_evidence_20261228.json` · 真板 640×480 截图：`assets/demo/remote_control_board_20261228.jpg`（60,701 bytes · SHA-256 `66c0d195a678a9600c40e3435b307fe25f9f652d60e1f0a8325a8ce956ff06de`）
> 复算脚本：`scripts/collect_remote_control_evidence.py`（默认干跑；`--apply` 才开关远程控制；`finally` 自动关闭）

## 1. 这次实际做了什么

| 步骤 | 请求 / 动作 | 实测返回 | 证据去向 |
|---|---|---|---|
| 1. 采集前状态 | `GET /api/status` + `/api/hw-test/state` | 设备在线，远程控制关闭（`remote_enabled=false`、`board_minimal=true`），当前页 `patrol` | JSON `state_before` |
| 2. 开启远程控制 | `POST /api/hw-test/remote {enabled:true, reason:"submission_evidence"}` | 73.2ms；返回「远程控制已开启：板端恢复实时画面与全量菜单」；`board_remote_enabled=true`、`board_minimal=false`、`remote_enabled=true`、`bridge_online=true` | JSON `actions[0]` / `state_remote_on` |
| 3. 全量状态心跳 | 等下一次 `seq` 变化 | `seq 4→6`，本采样窗口 **0.90s**（期间至少 2 次全量上报，约 0.45s/次；符合开启态约 0.4–0.5s 上报，而非关闭态 5s 心跳） | JSON `full_state_heartbeat` |
| 4. 控制通道（同模式） | `POST /api/hw-test/command {action:"mode", mode:"patrol"}` | 231.6ms；`ok=true, queued=false`，命令 id `1798432211410757560_d4284ef3`；板端返回「已切到巡检模式」、`page=patrol`；审计 `remote_mode` 写入哈希链 | JSON `control_checks.mode` + audit hash `7044e054…` |
| 5. 安全边界 | `POST /api/hw-test/command {action:"tap", target:"ack"}`（「确认在场」） | 152.4ms；**`ok=false, blocked=true`**；提示「安全边界：远程不能确认在场……必须在板端现场操作」；审计 `remote_blocked` 写入哈希链 | JSON `control_checks.remote_ack_blocked` + audit hash `0c77b2b8…` |
| 6. 手动截屏 | `POST /api/hw-test/command {action:"screenshot", trigger:"manual"}` + `GET /api/hw-test/screen.jpg` | 板端 JPEG **60,701B / 640×480**；下载 112.6ms、HTTP 200；截图内容：巡检页告警 + 真实灶台画面 + 自动/手动巡检与「确认在场」按钮 | `assets/demo/remote_control_board_20261228.jpg` |
| 7. 关闭远程控制 | `POST /api/hw-test/remote {enabled:false, reason:"evidence_cleanup"}` | 审计 `remote_toggle` 写入哈希链；连续两次采样（seq 11→12）均为 `minimal=true, remote_enabled=false, heartbeat=true`，间隔 **5.0s** | JSON `actions` 最后一项 / `remote_off_verify` |

采集时刻真板画面（真实 `/api/hw-test/screen.jpg`，640×480，巡检页当前告警：灶台锅具干烧、水槽锅具干烧等，自动/手动巡检与「确认在场」在屏）：

![真板 640×480 远程截屏](assets/demo/remote_control_board_20261228.jpg)

## 2. 审计哈希链条目（本次时间窗）

| 时间 | action | 标题 / 摘要 | 完整 SHA-256 | meta 摘要 |
|---|---|---|---|---|
| 12:30:10 | `remote_toggle` | 远程控制：开启 · 来源 `submission_evidence` | `776184f5a508991313d657dd277db393eecf289952c62c5ed9bcb943606c9631` | actor=`remote_console`, enabled=true |
| 12:30:11 | `remote_mode` | 远程切模式：patrol · 已切到巡检模式 | `7044e05401fcf7358d49b6efeb57a5308368f976bafbc69a055a6f3b5b5c752f` | actor=`remote_console`, mode=patrol, ok=true |
| 12:30:11 | `remote_blocked` | 远程安全操作被拦截：确认在场 | `0c77b2b82341ea9cb40742346a824edb0de488bb9919a6477fe6f0e185bdd454` | actor=`remote_console`, target=ack, reason=`safety_boundary` |
| 12:30:13 | `remote_toggle` | 远程控制：关闭 · 来源 `evidence_cleanup` | `28e3767bd83dc56d6273a7a57d5045f0c5515e2e4493b537128430627ff7fa92` | actor=`remote_console`, enabled=false |

本次 12:30 干净采集共 4 条 `remote_console` 审计记录；完整条目（含 command_id / ts / meta）见 `data/remote_control_evidence_20261228.json` 的 `audit_entries`。

## 3. 取证边界

- **不是 30 分钟长稳**：`docs/REMOTE-LOAD-BENCH.md` 保留三态 60s 负载与 30 分钟开启态长稳未通过的历史；本证据只证明「开启 → 全量状态 → 控制 → 安全拦截 → 截屏 → 关闭 → 5s 最小心跳」单次链路真实可用，不替代长稳或 24h soak。
- **安全边界**：远程只能查看/控制/设置；「确认在场 / 解除安全告警」必须设备旁操作；远程点击会被拦截并留痕。手机远程确认仍为规划中。
- **写入审计是真实的**：本次 `remote_toggle` / `remote_mode` / `remote_blocked` 已追加到真板审计链；这是预期行为，不是测试假数据。
- **素材口径**：截图是真实板端 640×480 当前画面，可作为远程控制/当前巡检页补充证据；未用它替代 32 拍成片中明确标注的 `MOTION MIMIC` 示意段，也不替代真实厨房动态评测或真板实拍终稿。
- **采集后状态**：脚本 `finally` 已关闭远程控制，并复核 `remote_enabled=false`、`board_minimal=true`、5.0s 心跳；未把真板留在远程开启态。