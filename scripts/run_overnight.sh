#!/usr/bin/env bash
# Overnight chain 2026-11-08: wait for the E5b-b queues, then E4. Wrapped in systemd-inhibit by the caller.
set -uo pipefail
cd "$(dirname "$0")/.."
while pgrep -f 'run_e5b_b_(queue|extra).sh' >/dev/null; do sleep 30; done
scripts/run_e4_imatrix.sh
echo "overnight done"
