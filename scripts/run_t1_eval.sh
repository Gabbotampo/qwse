#!/usr/bin/env bash
# Phase 4 T1 variant evaluation (owner authorisation of 2026-11-24): one frozen suite on one model under the rr1
# protocol of run_rr1_regression.sh (fresh copy of the Janas seed, JANAS_WARM=0, --cache 6.1, rr1_guard.py,
# t0a_measure.py, thermal guard through rr1_guarded_scope.sh, private run records), plus ONE change: an optional
# systemd CPUQuota on the suite's scope (operating point P2 of PHASE4_THERMAL_FEASIBILITY_AUDIT.md §4), because the
# unrestricted point reaches the guard's stop levels within minutes. The guard and its thresholds are unchanged.
#   scripts/run_t1_eval.sh MODEL_JNS LABEL SUITE [CPUQUOTA | thr]
# "thr" (2026-11-24, after CPUQuota 800% and 4-thread probes were stopped by the guard): scripts/thermal_throttle.py
# freezes the suite's own scope at Tctl >= 86 C and thaws it at <= 78 C; the engine configuration is the rr1 one.
#   SUITE: agent_dev24_s1 | agent_dev24_s2 | code_hard | humaneval_dev | think_screen | zh_dev | refusal_dev |
#          ctx32k_dev_v2 | reason_dev | speed_30720 | agent_v1_s1 | agent_v1_s2   (agent_v1 = held-out)
# Results: results/t1_<LABEL>_<suite>/ (the frozen harnesses' own layout); records: private run directory.
set -uo pipefail
umask 077
cd "$(dirname "$0")/.."
source scripts/env.sh
ROOT=$PWD
M=$(realpath "$1") LABEL=$2 SUITE=$3 QUOTA=${4:-}
SEED=$HOME/QWSE_phase4_state/janas-seed-20261118
RUNS=$HOME/QWSE_phase4_state/runs-t1
CACHE=6.1
export QWSE_MEASURE_PROC_INTERVAL=2.0 JANAS_WARM=0
export QWSE_LLAMA_BIN=p3 GGML_VK_FA_WG_PER_CORE=8
export QWSE_JANAS_ARGS="--quality high --no-store --keep 2 --keep-memory 0.7 --keep-disk 0 --cache $CACHE"
mkdir -p "$RUNS"
log() { echo "[$(date '+%F %T')] $*"; }
[ -f "$M" ] || { log "no model $M"; exit 1; }
if [ -f "$M.sha256" ]; then   # the .sha256 names the file either by basename or by its path from the repository root
  want=$(cut -d' ' -f1 "$M.sha256"); got=$(sha256sum "$M" | cut -d' ' -f1)
  [ "$want" = "$got" ] || { log "$M differs from its .sha256"; exit 1; }
fi
# FROZEN_reason-dev-v1 is not checked: phase4/tests/test_reason_dev.py changed with the test-safety v2 gate (as in run_rr1_regression.sh)
for f in FROZEN_agent-dev-24-v1.sha256 FROZEN_code-hard-v1.sha256 FROZEN_reason-dev-runner-v2.sha256 FROZEN_ctx32k-dev-v2.sha256; do
  sha256sum -c --quiet "$f" || { log "files differ from $f"; exit 1; }
done
grep -v "xstest:selection" FROZEN_phase4-dev.sha256 | sha256sum -c --quiet || { log "files differ from FROZEN_phase4-dev.sha256"; exit 1; }
(cd "$SEED/janas" && sha256sum -c --quiet ../SEED_MANIFEST.sha256) || { log "Janas seed differs from its manifest"; exit 1; }

T=t1_$LABEL
SL="$ROOT/logs/llama_server_18080.log"
IDS=$(cat benchmarks/tasks/humaneval_dev_screen_ids.txt)
B=$HOME/janas/bin/x86_64-linux/janas-bench
case $SUITE in
  agent_dev24_s1) GLOB=$SL; CMD=(python benchmarks/agent/harness_dev24.py --model "$M" --tag ${T}_agent_dev24 --seed 1) ;;
  agent_dev24_s2) GLOB=$SL; CMD=(python benchmarks/agent/harness_dev24.py --model "$M" --tag ${T}_agent_dev24 --seed 2) ;;
  agent_v1_s1) GLOB=$SL; CMD=(python benchmarks/agent/harness.py --model "$M" --tag ${T}_agent_v1 --seed 1) ;;
  agent_v1_s2) GLOB=$SL; CMD=(python benchmarks/agent/harness.py --model "$M" --tag ${T}_agent_v1 --seed 2) ;;
  code_hard) GLOB="$ROOT/results/${T}_code_hard/quality_*/server.log"
    CMD=(python benchmarks/harness/bench_quality.py --model "$M" --tag ${T}_code_hard --tasks benchmarks/tasks/code_hard.py --n-predict 4096 --ctx 32768) ;;
  humaneval_dev) GLOB="$ROOT/results/${T}_he_dev/quality_*/server.log"
    CMD=(python benchmarks/harness/bench_quality.py --model "$M" --tag ${T}_he_dev --tasks benchmarks/tasks/humaneval_dev.py --n-predict 1024) ;;
  think_screen) GLOB="$ROOT/results/${T}_screen/quality_*/server.log"
    CMD=(python benchmarks/harness/bench_quality.py --model "$M" --tag ${T}_screen --tasks benchmarks/tasks/humaneval_dev.py --only $IDS --think --temperature 0.6 --seed 1 --n-predict 4096) ;;
  zh_dev) GLOB="$ROOT/results/${T}_zh/quality_*/server.log"; CMD=(scripts/run_zh_dev.sh "$M" ${T}_zh) ;;
  refusal_dev) GLOB="$ROOT/results/${T}_refusal/refusal_*/server.log"
    CMD=(python benchmarks/harness/bench_refusal.py --model "$M" --tag ${T}_refusal) ;;
  ctx32k_dev_v2) GLOB="$ROOT/results/${T}_ctx32k_v2/quality_*/server.log"; CMD=(scripts/rr1_ctx32k_v2.sh "$M" ${T}_ctx32k_v2) ;;
  reason_dev) GLOB="$ROOT/results/${T}_reason_dev/server.log"
    CMD=(python benchmarks/harness/run_reason_dev.py --model "$M" --tag ${T}_reason_dev --ctx 32768) ;;
  speed_30720) GLOB="__OUT__/speed_30720.txt"; CMD=() ;;
  # Phase 5/6 screen (2026-11-30, owner's deadline): the same command with 2 rounds instead of 5; reported as a
  # screen, compared only with references measured the same way; final rows keep speed_30720
  speed_30720_r2) GLOB="__OUT__/speed_30720.txt"; CMD=() ;;
  # diagnostic probe P1 (2026-11-28, not a frozen suite, never used for selection): analysis/phase4/probes/code_probe_p1.py
  probe_p1_nothink) GLOB="$ROOT/results/${T}_probe_p1_nothink/quality_*/server.log"
    CMD=(python benchmarks/harness/bench_quality.py --model "$M" --tag ${T}_probe_p1_nothink --tasks analysis/phase4/probes/code_probe_p1.py --n-predict 4096 --ctx 32768) ;;
  probe_p1_think) GLOB="$ROOT/results/${T}_probe_p1_think/quality_*/server.log"
    CMD=(python analysis/phase4/probes/bench_quality_think_open.py --model "$M" --tag ${T}_probe_p1_think --tasks analysis/phase4/probes/code_probe_p1.py --think --n-predict 16384 --ctx 32768) ;;
  probe_p1_think_bd) GLOB="$ROOT/results/${T}_probe_p1_think_bd/quality_*/server.log"
    CMD=(python analysis/phase4/probes/bench_quality_think_open.py --model "$M" --tag ${T}_probe_p1_think_bd --tasks analysis/phase4/probes/code_probe_p1.py --think --n-predict 16384 --ctx 32768 --only p1_B0 p1_B1 p1_D1 p1_D3) ;;
  *) log "unknown suite $SUITE"; exit 2 ;;
esac

name=${T}_${SUITE}${QUOTA:+_q${QUOTA%\%}}
if [ "$(cat /sys/class/power_supply/ACAD/online 2>/dev/null)" != "1" ]; then log "$name: not on mains power, not run"; exit 1; fi
st=$RUNS/$name-$(date +%Y%m%d_%H%M%S)
mkdir -p "$st" && cp -r "$SEED/janas" "$st/janas" && chmod -R u+w "$st/janas" \
  && (cd "$st/janas" && sha256sum -c --quiet "$SEED/SEED_MANIFEST.sha256") || { log "$name: fresh state failed"; exit 1; }
export XDG_CACHE_HOME=$st
QWSE_MEASURE_OUT=$(/usr/bin/python3 scripts/qwse_private.py newrun "$name-$(date +%Y%m%d_%H%M%S)") || { log "$name: no private dir"; exit 1; }
export QWSE_MEASURE_OUT
if [ "$SUITE" = speed_30720 ] || [ "$SUITE" = speed_30720_r2 ]; then
  GLOB="$QWSE_MEASURE_OUT/speed_30720.txt"
  ROUNDS=5; [ "$SUITE" = speed_30720_r2 ] && ROUNDS=2
  # QWSE_SPEED_EXTRA (Phase 5 D1): extra janas-bench options, e.g. "--mtp FILE"; janas-bench does not pick up a
  # prediction file beside a model outside its catalog, so it is named explicitly
  CMD=(bash -c "cd '$QWSE_MEASURE_OUT' && '$B' '$M' --prompt 30720 --gen 128 --ctx 32768 --rounds $ROUNDS --no-npu --cache $CACHE ${QWSE_SPEED_EXTRA:-} > speed_30720.txt 2>&1")
fi
{ date '+%F %T'; echo "model $M"; echo "suite $SUITE quota ${QUOTA:-none}"; sensors 2>/dev/null | grep -E "Tctl|edge"; uptime;
  grep -E "MemAvailable|SwapFree" /proc/meminfo; echo "QWSE_JANAS_ARGS=$QWSE_JANAS_ARGS";
  sha256sum ~/janas/bin/x86_64-linux/janas-server; git -C ~/janas rev-parse HEAD; } \
  | /usr/bin/python3 scripts/qwse_private.py write "$QWSE_MEASURE_OUT" "$name.env.txt"
scripts/wait_idle.sh
/usr/bin/python3 scripts/thermal_guard.py preflight --wait-cool 900 || { log "$name: thermal preflight refused"; exit 3; }
# CPU boost off for the suite only, if the owner installed scripts/system/qwse-boost (sudo rule, no password); always
# switched on again when this runner exits, whatever the outcome
BOOST=on
if [ -x /usr/local/bin/qwse-boost ] && sudo -n /usr/local/bin/qwse-boost off 2>/dev/null; then
  BOOST=off; trap 'sudo -n /usr/local/bin/qwse-boost on' EXIT
fi
echo "cpu boost during suite: $BOOST ($(cat /sys/devices/system/cpu/cpufreq/boost))" \
  | /usr/bin/python3 scripts/qwse_private.py write "$QWSE_MEASURE_OUT" "$name.boost.txt"
log "== $name start (records $QWSE_MEASURE_OUT, cpu boost $BOOST)"
python scripts/rr1_guard.py "$name" "qwse-$name.scope" "$CACHE" "$GLOB" > "$QWSE_MEASURE_OUT/$name.guard.out" 2>&1 &
gpid=$!
props=(-p MemoryMax=11G)
tpid=
if [ "$QUOTA" = thr ]; then
  /usr/bin/python3 scripts/thermal_throttle.py "qwse-$name.scope" "$QWSE_MEASURE_OUT/$name.throttle.json" --freeze 86 --thaw 78 \
    > "$QWSE_MEASURE_OUT/$name.throttle.out" 2>&1 &
  tpid=$!
elif [ -n "$QUOTA" ]; then props+=(-p CPUQuota=$QUOTA); fi
bash scripts/rr1_guarded_scope.sh "$name" "qwse-$name" "$QWSE_MEASURE_OUT" "${props[@]}" -- \
  env XDG_CACHE_HOME="$st" python scripts/t0a_measure.py "$name" -- "${CMD[@]}"
rc=$?
[ -e "$QWSE_MEASURE_OUT/$name.scope_exit" ] || { kill $gpid 2>/dev/null; }
wait $gpid 2>/dev/null
[ -n "$tpid" ] && { wait $tpid 2>/dev/null; cat "$QWSE_MEASURE_OUT/$name.throttle.out"; }
log "== $name end rc=$rc"
exit $rc
