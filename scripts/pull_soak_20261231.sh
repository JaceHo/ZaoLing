#!/usr/bin/env bash
# Read-only pull of a finished soak artifact set (default: v2 of 2026-12-31 run).
# Does not touch board services, launcher, or the soak window.
set -euo pipefail
cd "$(dirname "$0")/.."
PREFIX="${1:-board_soak_24h_20270101_v2}"
BOARD="${BOARD:-root@192.168.31.186}"
DIR="/maixapp/zaoling/data"
for ext in json log; do
  scp -q "$BOARD:$DIR/$PREFIX.$ext" "data/$PREFIX.$ext"
  echo "pulled data/$PREFIX.$ext"
done
/opt/homebrew/bin/python3.12 - "$PREFIX" <<'PY'
import json, sys, time
prefix = sys.argv[1]
o = json.load(open(f'data/{prefix}.json'))
keys = ('status', 'verdict', 'samples', 'duration_sec', 'stale_samples',
        'stale_ignored_cadence', 'stale_ignored_state', 'trace_stale_samples',
        'app_restarts', 'console_failures', 'reasons')
print(json.dumps({k: o.get(k) for k in keys}, ensure_ascii=False, indent=2))
print('pulled_at', time.strftime('%Y-%m-%d %H:%M:%S %z'))
PY
