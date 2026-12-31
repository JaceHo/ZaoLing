#!/usr/bin/env bash
# Read-only pull of the 2026-12-31 24h soak final artifacts after 2027-01-01 22:18:02 CST.
# Does not touch board services, launcher, or soak window.
set -euo pipefail
cd "$(dirname "$0")/.."

BOARD="${BOARD:-root@192.168.31.186}"
DIR="/maixapp/zaoling/data"
for f in board_soak_24h_20261231.json board_soak_24h_20261231.log; do
  scp -q "$BOARD:$DIR/$f" "data/$f"
  echo "pulled data/$f"
done
/opt/homebrew/bin/python3.12 - <<'PY'
import json, time
o = json.load(open('data/board_soak_24h_20261231.json'))
keys = ('status', 'verdict', 'samples', 'duration_sec', 'stale_samples',
        'stale_ignored_cadence', 'trace_stale_samples', 'app_restarts',
        'console_failures', 'reasons')
print(json.dumps({k: o.get(k) for k in keys}, ensure_ascii=False, indent=2))
print('pulled_at', time.strftime('%Y-%m-%d %H:%M:%S %z'))
PY
