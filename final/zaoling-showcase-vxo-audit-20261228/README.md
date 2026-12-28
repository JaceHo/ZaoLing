# zaoling-showcase-vxo-audit-20261228 — VXO final deliverables

- exported_at: 2026-12-28T03:30:09Z
- run_id: `20261228T032838Z-blueprint-db7c19`
- project: `/Users/jace/code/zaoling`
- process/audit workspace (gitignored): `.vxo/`
- final video: `final.mp4`

## Loss / gate

| stage | L_VXO | gate | grade | coverage | evidence |
|---|---|---|---|---|---|
| before | 0.1254 | PASS | healthy | 0.9955 | E1-measured |
| after | 0.0586 | PASS | healthy | 0.9955 | E1-measured |

## Review files

- `final.mp4`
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
