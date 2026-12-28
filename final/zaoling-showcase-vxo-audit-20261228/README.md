# zaoling-showcase-vxo-audit-20261228 — VXO final deliverables

- exported_at: 2026-12-28T03:11:51Z
- run_id: `20261228T031037Z-loss-945280`
- project: `/Users/jace/code/zaoling`
- process/audit workspace (gitignored): `.vxo/`
- final video: `not yet exported (render then re-export with --video <final.mp4>)`

## Loss / gate

| stage | L_VXO | gate | grade | coverage | evidence |
|---|---|---|---|---|---|
| before | 0.1254 | PASS | healthy | 0.9955 | E1-measured |
| after | 0.0757 | PASS | healthy | 0.9955 | E1-measured |

## Review files

- `storyboard.md`
- `blueprint.md`
- `report.md`
- `manifest.json`
- `changes.json`
- `provenance.json`

## Rules

- Keep working files, caches, frames, memory, scripts, and intermediate audits in `.vxo/` (gitignored).
- Keep final videos and this review bundle in `final/` so the user can track them.
- Verify a re-rendered final video: `python3 skills/vxo/scripts/vxo.py run --project <proj> --media <final.mp4> --base-manifest <manifest> --optimize`

## Additional audit files

- `VXO-AUDIT.md` — 完整审计与修复清单（含类型确认项、诚实边界、P1–P3 清单）
- `before_report.md` / `before_loss.json` — baseline 实测/评审 loss
- `after_loss_plan.json` — 手动 30 拍计划预测 loss（plan-only，非实测）

> 注意：本评审包不包含重渲成片；`manifest.json`、`storyboard.md` 与 `report.md` 对应的是 **未渲染的手动微切计划**。重剪后请用 `vxo ingest` + `vxo loss` 重新实测，再用 `vxo export --video <final.mp4>` 覆盖导出。
