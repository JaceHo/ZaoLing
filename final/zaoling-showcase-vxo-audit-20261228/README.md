# 灶灵 ZaoLing 成片 VXO 审计评审包（32 拍 / 175.9s 新片，2026-12-30 复测）

本目录是作品成片的可复核评审包，由 `vxo export` 于 2026-12-30 从 32 拍 / 175.875s 新主成片重新生成，与仓库主成片同步。

- **成片**：`final.mp4` — 175.875s / 4221 帧 / 1920×1080 / 24fps / H.264 + AAC / 37,126,975B；SHA-256 `07cb3b40f6fa8a979acbbc48b8e0425b969f007e61cc818c385e0da5dc07b910`（与 `video/zaoling_showcase_hybrid_draft_20261228.mp4` 一致）。
- **Web 预览**：`zaoling_showcase_30microbeats_web.mp4`（960×540，6,753,158B）与 `zaoling_showcase_30microbeats_web360.mp4`（640×360，3,190,836B），已从同一新主成片重生成；文件名沿用旧 slug。
- **VXO 实测**（`vxo-loss/1.2`）：`L_VXO=0.0782`，`L_top=0.0540`，`L_bottom=0.1024`，`grade=healthy`，`gate=PASS`，`coverage=0.9955`，`E1-measured`；32 拍中真板/实拍 28 拍，4 拍 `MOTION MIMIC`（s09a–d，17.5s / 9.9%，画面内标注）。
- **历史口径**：旧 30 拍 / 160.5s 成片（SHA `e27204ab…`，`vxo-loss/1.1`）读数 `L_VXO=0.0757` 只作历史记录；与当前 32 拍新片不同引擎/不同成片，不直接相减。旧评审包备份在 `.vxo/final_backup_30beats_20261228/`（gitignored）。
- **诚实边界**：成片仍保留 `hybrid_draft` 文件名且 F5 `pending=1`（true danger 红屏/喊话 `04a_danger_board.mp4` 仍缺）；warn 级真拍不冒充 danger；内置麦声学打断 2026-12-27 复测未通过；手机远程确认未上线；营养 ±30% 非医疗。W6 24h 长稳仍 FAIL/作废，新省电仅 10.91s 短测；`board_soak.py` 采样器缺陷已修复（19 单测通过），真板当前网络不可达尚未重跑 24h，不宣称通过。

## 文件

| 文件 | 内容 |
|---|---|
| `final.mp4` | 32 拍 / 175.9s 新主成片（SHA `07cb3b40…`） |
| `VXO-AUDIT.md` | VXO 审计正文（含 32 拍新片复测、历史 30 拍轮、诚实边界与产物位置） |
| `after_loss.json` / `after_report.md` | 当前 32 拍新片 `vxo-loss/1.2` 实测 Loss 与报告（`L_VXO=0.0782`） |
| `before_loss.json` / `before_report.md` | 12 场基线历史 Loss（`L_VXO=0.1254`，旧引擎口径） |
| `report.md` | 当前 loss 报告副本 |
| `storyboard.md` | 32 拍逐拍时间线、脚本、分镜 prompt（2026-12-30 更新） |
| `blueprint.md` | 32 拍蓝图对照（After 列为已渲染实测） |
| `manifest.json` / `provenance.json` / `changes.json` | 当前优化 manifest、来源与改动记录（32 拍 / `0.0782` / SHA `07cb3b40…`） |
| `zaoling_showcase_30microbeats_web.mp4` / `..._web360.mp4` | 960×540 / 640×360 轻量预览（新主成片生成） |

复算命令（仓库根目录）：`python3 ~/cowork/skills/vxo/scripts/vxo.py ingest --project . --video video/zaoling_showcase_hybrid_draft_20261228.mp4`；`python3 ~/cowork/skills/vxo/scripts/vxo.py loss --project .`；`python3 ~/cowork/skills/vxo/scripts/vxo.py export --project . --video video/zaoling_showcase_hybrid_draft_20261228.mp4 --name zaoling-showcase-vxo-audit-20261228 --overwrite`。
