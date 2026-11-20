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
# 4. waits for the guard to finish, verifies that scope, guard and cgroup are gone, and writes
#    OUT_DIR/RUN_ID.wrapper.json next to the guard's OUT_DIR/RUN_ID.thermal.json.
# OUT_DIR is a PRIVATE run directory (docs/phase4/PHASE4_PRIVATE_RUN_RECORDS.md): for real runs it must be one created
# by `scripts/qwse_private.py newrun RUN_ID` under $HOME/.local/state/qwse/rr1-runs/ (0700, outside the repository);
# records are written 0600, exclusively, never overwritten.
# Exit: the command's exit code if the guard ended normally, nothing is left and every record was written; 75 if the
# guard intervened, did not end normally (with a zero command code), or anything outlived the run; 74 if a record
# could not be written (the run is not correctly recorded); 3 if refused before the scope started.
# Test mode (QWSE_THERMAL_TEST_SENSOR=file) is only accepted for qwse-tgtest-* units; it may use any private
# directory outside the repository.
set -uo pipefail
umask 077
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
PRIV=$ROOT/scripts/qwse_private.py
if [ -n "${QWSE_THERMAL_TEST_SENSOR:-}" ]; then
  [ -e "$out" ] || [ -L "$out" ] || mkdir -m 700 "$out" 2>/dev/null
  $PY "$PRIV" check "$out" || { say "record directory refused, $unit not started"; exit 3; }
else
  $PY "$PRIV" check "$out" --run || { say "record directory refused (use qwse_private.py newrun), $unit not started"; exit 3; }
fi

if [ -n "${QWSE_THERMAL_TEST_SENSOR:-}" ]; then
  $PY "$G" preflight --test-sensor "$QWSE_THERMAL_TEST_SENSOR" || { say "preflight refused, $unit not started"; exit 3; }
else
  $PY "$G" preflight --wait-cool 900 || { say "preflight refused, $unit not started"; exit 3; }
fi
if systemctl --user is-active --quiet "$gunit.service" || systemctl --user is-active --quiet "$unit.scope"; then
  say "$gunit or $unit already active, not started"; exit 3
fi
[ -e "$out/$run_id.thermal.json" ] && { say "$out/$run_id.thermal.json exists (run id used once), not started"; exit 3; }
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
# tells the guard (and rr1_guard.py) that the scope has ended, even if it was too brief to attach
marker_ok=1
printf '%s\n' "$rc" | $PY "$PRIV" write "$out" "$run_id.scope_exit" || { marker_ok=0; say "scope_exit marker not written"; }
for _ in $(seq 1 180); do systemctl --user is-active --quiet "$gunit.service" || break; sleep 0.5; done
if systemctl --user is-active --quiet "$gunit.service"; then
  say "guard still active after the command ended (processes left in the scope?); stopping the guard service"
  systemctl --user stop "$gunit.service"
fi
# verification after the run, recorded in OUT_DIR/RUN_ID.wrapper.json; a guard that ended without its final record
# (killed) has its record closed here, so it never keeps claiming active protection
$PY - "$out" "$run_id" "$unit.scope" "$gunit.service" "$rc" "$marker_ok" "$ROOT/scripts" <<'PYEOF'
import json, os, subprocess, sys, time
from pathlib import Path
out, run_id, unit, gunit, rc = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5])
marker_ok = sys.argv[6] == "1"
sys.path.insert(0, sys.argv[7])
import qwse_private
problems = [] if marker_ok else ["scope_exit marker not written"]
act = lambda u: subprocess.run(["systemctl", "--user", "is-active", "--quiet", u]).returncode == 0
tp = Path(out) / f"{run_id}.thermal.json"
try:
    s = json.loads(tp.read_text())
except (OSError, ValueError):
    s = None
final = bool(s) and s.get("exit_code") is not None
if s is not None and not final:
    s.update(status="guard ended without a final record", protection_active=False,
             closed_by_wrapper=time.strftime("%Y-%m-%d %H:%M:%S"))
    try:
        tmp = tp.with_suffix(".tmp")
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o600)
        try:
            os.write(fd, (json.dumps(s, indent=1) + "\n").encode()); os.fsync(fd)
        finally:
            os.close(fd)
        os.replace(tmp, tp)
    except OSError as e:
        problems.append(f"guard record not closed: {e.strerror}")
if act(unit):                       # our own scope must not outlive its guard; BindsTo= normally did this already
    subprocess.run(["systemctl", "--user", "stop", unit])
cg = ((s or {}).get("scope") or {}).get("control_group")
if not cg:
    cg_state = "not attached"
else:
    base = Path("/sys/fs/cgroup") / cg.lstrip("/")
    try:
        cg_state = "absent" if not base.exists() else ("empty" if not (base / "cgroup.procs").read_text().split() else "nonempty")
    except OSError:
        cg_state = "unknown"
scope_after, guard_after = act(unit), act(gunit)
status, code = (s or {}).get("status"), (s or {}).get("exit_code")
if s is None:
    wexit = rc if rc else 75
    problems.append("no guard record")
elif s.get("intervention"):
    wexit = 75
elif final and code == 0 and status in ("scope ended", "scope ended before the guard attached"):
    wexit = rc
else:
    wexit = rc if rc else 75
if scope_after or guard_after or cg_state in ("nonempty", "unknown"):
    wexit = 75
if s and s.get("record_errors"):
    problems.append(f"guard record errors: {len(s['record_errors'])}")
records_ok = final and not problems
rec = {"run_id": run_id, "unit": unit, "guard_unit": gunit, "command_rc": rc, "guard_status": status,
       "guard_exit_code": code, "guard_final": final, "intervention": (s or {}).get("intervention"),
       "stop_outcome": ((s or {}).get("stop") or {}).get("outcome"), "scope_active_after": scope_after,
       "guard_active_after": guard_after, "cgroup_after": cg_state, "records_ok": records_ok,
       "record_problems": problems, "wrapper_exit": None, "ended": time.strftime("%Y-%m-%d %H:%M:%S")}
if not records_ok and wexit != 75:
    wexit = 74                      # the run is not correctly recorded
rec["wrapper_exit"] = wexit
try:
    qwse_private.write_record(out, f"{run_id}.wrapper.json", (json.dumps(rec, indent=1) + "\n").encode())
except qwse_private.RecordError as e:
    print(f"thermal: wrapper record not written: {e}", file=sys.stderr)
    rec["records_ok"] = False
    if wexit != 75:
        wexit = 74
print(f"[{rec['ended']}] thermal: {unit} rc={rc}; guard: {status} | exit {code} | max {(s or {}).get('max_c')}"
      f" | scope after: {'active' if scope_after else 'inactive'}, cgroup {cg_state}"
      f" | records {'ok' if rec['records_ok'] else 'INCOMPLETE'} | wrapper exit {wexit}")
sys.exit(wexit)
PYEOF
