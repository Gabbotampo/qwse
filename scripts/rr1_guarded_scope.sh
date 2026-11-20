#!/usr/bin/env bash
# Mandatory launch path for heavy rr1 sessions since 2026-11-20 (docs/phase4/PHASE4_THERMAL_GUARD_SPEC.md):
#   scripts/rr1_guarded_scope.sh RUN_ID UNIT OUT_DIR [systemd-run -p properties...] -- command...
# 1. thermal preflight (verified sensor, reading valid and updating, CPU below 90 C; waits up to 15 min to cool);
#    refused -> nothing is started, exit 3;
# 2. starts the thermal guard as its own transient user service qwse-thermal-RUN_ID (outside the scope) and waits
#    until it reports "waiting_for_scope";
# 3. runs the command in the scope UNIT.scope with Description "qwse run RUN_ID" and BindsTo=/After= on the guard
#    service: if the guard service ends for any reason, systemd stops the scope; without the guard the scope does
#    not start;
# 4. waits for the guard to finish and reports its record OUT_DIR/RUN_ID.thermal.json.
# Exit: the command's exit code if the guard did not intervene; 75 if the guard stopped the session; 3 if refused.
# Test mode (QWSE_THERMAL_TEST_SENSOR=file) is only accepted for qwse-tgtest-* units.
set -uo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
PY=/usr/bin/python3
G=$ROOT/scripts/thermal_guard.py
[ $# -ge 5 ] || { echo "usage: $0 RUN_ID UNIT OUT_DIR [-p PROP ...] -- command..." >&2; exit 2; }
run_id=$1 unit=$2 out=$3; shift 3
props=()
while [ $# -gt 0 ] && [ "$1" != "--" ]; do props+=("$1"); shift; done
[ "${1:-}" = "--" ] || { echo "missing -- before the command" >&2; exit 2; }
shift
[ $# -gt 0 ] || { echo "no command" >&2; exit 2; }
gunit=qwse-thermal-$run_id
test_args=()
if [ -n "${QWSE_THERMAL_TEST_SENSOR:-}" ]; then
  case $unit in qwse-tgtest-*) ;; *) echo "test sensor refused for $unit" >&2; exit 3 ;; esac
  test_args=(--test-sensor "$QWSE_THERMAL_TEST_SENSOR")
  for v in STALE_S:--stale-s STOP_TIMEOUT:--stop-timeout APPEAR_TIMEOUT:--appear-timeout INTERVAL:--interval; do
    e=QWSE_THERMAL_TEST_${v%%:*}; [ -n "${!e:-}" ] && test_args+=("${v#*:}" "${!e}")
  done
fi
say() { echo "[$(date '+%F %T')] thermal: $*"; }

if [ -n "${QWSE_THERMAL_TEST_SENSOR:-}" ]; then
  $PY "$G" preflight --test-sensor "$QWSE_THERMAL_TEST_SENSOR" || { say "preflight refused, $unit not started"; exit 3; }
else
  $PY "$G" preflight --wait-cool 900 || { say "preflight refused, $unit not started"; exit 3; }
fi
if systemctl --user is-active --quiet "$gunit.service" || systemctl --user is-active --quiet "$unit.scope"; then
  say "$gunit or $unit already active, not started"; exit 3
fi
[ -e "$out/$run_id.thermal.json" ] && { say "$out/$run_id.thermal.json exists (run id used once), not started"; exit 3; }
mkdir -p "$out"
systemd-run --user --unit="$gunit" --collect -q --working-directory="$ROOT" \
  ${QWSE_THERMAL_TEST_SENSOR:+--setenv=THERMAL_GUARD_SYSTEMCTL=${THERMAL_GUARD_SYSTEMCTL:-systemctl}} \
  $PY "$G" watch --run-id "$run_id" --unit "$unit.scope" --out "$out" "${test_args[@]}" \
  || { say "guard service did not start, $unit not started"; exit 3; }
ok=0
for _ in $(seq 1 60); do
  if grep -q '"status": "waiting_for_scope"' "$out/$run_id.thermal.json" 2>/dev/null \
     && systemctl --user is-active --quiet "$gunit.service"; then ok=1; break; fi
  systemctl --user is-active --quiet "$gunit.service" || break
  sleep 0.5
done
if [ $ok != 1 ]; then
  say "guard not armed ($(grep -o '"status": "[^"]*"' "$out/$run_id.thermal.json" 2>/dev/null)), $unit not started"
  systemctl --user stop "$gunit.service" 2>/dev/null
  exit 3
fi
say "guard $gunit armed for $unit (run $run_id)"
systemd-run --user --scope --unit="$unit" --description="qwse run $run_id" \
  -p BindsTo="$gunit.service" -p After="$gunit.service" "${props[@]}" -q "$@"
rc=$?
for _ in $(seq 1 180); do systemctl --user is-active --quiet "$gunit.service" || break; sleep 0.5; done
if systemctl --user is-active --quiet "$gunit.service"; then
  say "guard still active after the scope ended; stopping the guard service"
  systemctl --user stop "$gunit.service"
fi
status=$($PY -c 'import json,sys; s=json.load(open(sys.argv[1])); print(s["status"], "| exit", s["exit_code"], "| max", s["max_c"])' \
  "$out/$run_id.thermal.json" 2>/dev/null || echo "no guard record")
say "$unit rc=$rc; guard: $status"
if grep -q '"intervention": {' "$out/$run_id.thermal.json" 2>/dev/null; then exit 75; fi
case $status in "scope ended | exit 0"*) exit $rc ;; *) exit $(( rc != 0 ? rc : 75 )) ;; esac
