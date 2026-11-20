#!/usr/bin/env bash
# Phase 4 rr1 REGRESSION baselines (authorised by the owner 2026-11-20): the five DEV suites not yet repeated under rr1
# - HumanEval DEV, thinking screen, zh-dev, refusal-dev, ctx32k-dev-v2 - ORIGINAL base model only, same protocol as
# run_rr1_baseline.sh (copied below). Added: before each suite it waits (never stops anything) until no heavy foreign
# application runs; the guard also stops the suite if one appears (contaminated), and such a suite is re-run ONCE from
# a fresh state, under a new name. Original header of run_rr1_baseline.sh:
# Phase 4 reproducible baseline rerun "rr1" (authorised by the owner 2026-11-18, priority G): ORIGINAL base model only,
# frozen DEV suites only, under the protocol of docs/phase4/PHASE4_JANAS_REPRODUCIBLE_PROTOCOL.md:
#   --cache 6.1 (calibration), --keep-memory 0.7, --keep-disk 0, JANAS_WARM=0, a fresh copy of the read-only Janas
#   seed as XDG_CACHE_HOME for every suite, mains power, idle machine, t0a_measure schema v2 (2 s process sampling),
#   each suite in its own systemd scope (cgroup peaks per suite, MemoryMax 11G) with scripts/rr1_guard.py verifying
#   the engine's startup line and watching memory.
# Order: agent-dev-24-v1 seed 1, seed 2; code-hard-v1; janas-bench 32k; reason-dev-v1 (runner v2).
# New outputs only (results/rr1_*), nothing overwritten. No variant, no held-out, no change to any benchmark.
# 2026-11-20 (after the regression batch): suites now start through scripts/rr1_guarded_scope.sh (thermal guard), and
# every suite's detailed records (measure, guards, thermal records, environment, input hashes) go to its own PRIVATE
# run directory $HOME/.local/state/qwse/rr1-runs/<date>_<suite>/ (docs/phase4/PHASE4_PRIVATE_RUN_RECORDS.md), never
# into the repository; benchmark results stay where the frozen harnesses write them.
set -uo pipefail
umask 077
set -o noclobber
cd "$(dirname "$0")/.."
source scripts/env.sh
ROOT=$PWD
SEED=$HOME/QWSE_phase4_state/janas-seed-20261118
RUNS=$HOME/QWSE_phase4_state/runs-rr1
G=models/candidates/huihui-qwen3.6-35b-a3b-abliterated/Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf
M=$ROOT/models/candidates/huihui-qwen3.6-35b-a3b-abliterated/model.jns
CACHE=6.1
export QWSE_MEASURE_PROC_INTERVAL=2.0 JANAS_WARM=0
export QWSE_LLAMA_BIN=p3 GGML_VK_FA_WG_PER_CORE=8
export QWSE_JANAS_ARGS="--quality high --no-store --keep 2 --keep-memory 0.7 --keep-disk 0 --cache $CACHE"
mkdir -p "$RUNS"
log() { echo "[$(date '+%F %T')] $*"; }

# integrity of the model and the frozen suites, once
echo "17409d9bf3128e9d6b67404da70079d97b158047379dcb6560657759e04f34b5  $G" | sha256sum -c --quiet || { log "base GGUF differs"; exit 1; }
sha256sum -c --quiet models/candidates/huihui-qwen3.6-35b-a3b-abliterated/model.jns.sha256 || { log "base model.jns differs"; exit 1; }
grep -v "xstest:selection" FROZEN_phase4-dev.sha256 | sha256sum -c --quiet || { log "files differ from FROZEN_phase4-dev.sha256"; exit 1; }
sha256sum -c --quiet FROZEN_ctx32k-dev-v2.sha256 || { log "files differ from FROZEN_ctx32k-dev-v2.sha256"; exit 1; }
(cd "$SEED/janas" && sha256sum -c --quiet ../SEED_MANIFEST.sha256) || { log "Janas seed differs from its manifest"; exit 1; }
INPUTS=$(sha256sum benchmarks/tasks/humaneval_dev.py benchmarks/tasks/humaneval_dev_screen_ids.txt benchmarks/harness/bench_quality.py \
  benchmarks/harness/common.py scripts/rr1_ctx32k_v2.sh scripts/rr1_guard.py scripts/t0a_measure.py \
  scripts/thermal_guard.py scripts/rr1_guarded_scope.sh scripts/qwse_private.py)   # stored per suite, privately
FOREIGN_RE="librewolf firefox chrome chromium Discord discord electron steam lm-studio lmstudio thunderbird"
wait_no_foreign() {
  local said=0
  while :; do
    local f=""; for n in $FOREIGN_RE; do pgrep -x "$n" >/dev/null && f="$f $n"; done
    [ -z "$f" ] && return 0
    [ $said = 0 ] && { log "waiting: foreign application running:$f (not stopping it)"; said=1; }
    sleep 30
  done
}
env_record() {   # conditions before a suite, appended to the suite's env file
  local f=$QWSE_MEASURE_OUT/$1.env.txt
  [ -e "$f" ] && { log "$f exists"; return 1; }
  { date '+%F %T'; echo "AC online: $(cat /sys/class/power_supply/ACAD/online 2>/dev/null)";
    grep -E "MemTotal|MemAvailable|SwapTotal|SwapFree" /proc/meminfo; cat /proc/swaps;
    echo "GTT used: $(cat /sys/class/drm/card*/device/mem_info_gtt_used 2>/dev/null | head -1)";
    df -B1 --output=avail "$ROOT" | tail -1 | sed 's/^/disk free bytes: /';
    sensors 2>/dev/null | grep -E "Tctl|edge|Composite"; uptime;
    echo "JANAS_WARM=$JANAS_WARM XDG_CACHE_HOME=$XDG_CACHE_HOME"; echo "QWSE_JANAS_ARGS=$QWSE_JANAS_ARGS";
    echo "janas-server sha256: $(sha256sum ~/janas/bin/x86_64-linux/janas-server | cut -c1-64)";
    echo "janas commit: $(git -C ~/janas rev-parse HEAD 2>/dev/null)"; } > "$f"
}

suite() {       # suite NAME LOG_GLOB -- command...
  local name=$1 glob=$2; shift 3
  if [ "$(cat /sys/class/power_supply/ACAD/online 2>/dev/null)" != "1" ]; then log "$name: not on mains power, not run"; return 1; fi
  local st=$RUNS/$name
  [ -e "$st" ] && { log "$name: state dir exists, not reused"; return 1; }
  mkdir -p "$st" && cp -r "$SEED/janas" "$st/janas" && chmod -R u+w "$st/janas" \
    && (cd "$st/janas" && sha256sum -c --quiet "$SEED/SEED_MANIFEST.sha256") || { log "$name: fresh state failed"; return 1; }
  export XDG_CACHE_HOME=$st
  QWSE_MEASURE_OUT=$(/usr/bin/python3 scripts/qwse_private.py newrun "$name") \
    || { log "$name: private record directory not created; not run"; return 1; }
  export QWSE_MEASURE_OUT                    # this suite's private run directory (t0a_measure, rr1_guard, wrapper)
  printf '%s\n' "$INPUTS" | /usr/bin/python3 scripts/qwse_private.py write "$QWSE_MEASURE_OUT" "$name.inputs.sha256" \
    || { log "$name: input hashes not recorded; not run"; return 1; }
  wait_no_foreign
  scripts/wait_idle.sh
  wait_no_foreign
  env_record "$name" || return 1
  # thermal preflight (waits up to 15 min to cool) BEFORE rr1_guard.py starts waiting for the scope
  /usr/bin/python3 scripts/thermal_guard.py preflight --wait-cool 900 || { log "$name: thermal preflight refused; runner ends"; exit 3; }
  log "== $name start"
  python scripts/rr1_guard.py "$name" "qwse-rr1-$name.scope" "$CACHE" "$glob" > "$QWSE_MEASURE_OUT/$name.guard.out" 2>&1 &
  local gpid=$!
  # since 2026-11-20 every suite runs under the thermal guard (PHASE4_THERMAL_GUARD_SPEC.md): preflight, guard
  # service qwse-thermal-$name, scope bound to it; a refusal (no $name.scope_exit) or rc 75 ends the whole runner
  scripts/rr1_guarded_scope.sh "$name" "qwse-rr1-$name" "$QWSE_MEASURE_OUT" -p MemoryMax=11G -- \
    env XDG_CACHE_HOME="$st" python scripts/t0a_measure.py "$name" -- "$@"
  local rc=$?
  if [ ! -e "$QWSE_MEASURE_OUT/$name.scope_exit" ]; then    # the wrapper refused before starting the scope
    kill $gpid 2>/dev/null; wait $gpid 2>/dev/null           # this runner's own rr1_guard.py, still waiting for it
    log "$name: thermal guard refused the suite (rc $rc), nothing started; runner ends"; exit 3
  fi
  wait $gpid
  log "== $name end rc=$rc"
  if [ $rc = 75 ]; then log "$name: thermal guard stopped the suite or the run did not end cleanly (rc 75); runner ends"; exit 75; fi
  if [ $rc = 74 ]; then log "$name: run records incomplete (rc 74): the suite is not correctly recorded; runner ends"; exit 74; fi
}

attempt() {     # attempt NAME LOG_GLOB -- command... : one run, and one re-run from a fresh state if contaminated
  local name=$1
  suite "$@"
  if grep -q '"contaminated' "$QWSE_MEASURE_OUT/$name.guard.json" 2>/dev/null; then
    log "$name contaminated: re-running once from a fresh state as ${name}_r2"
    shift; suite "${name}_r2" "$@"
  fi
}

T=rr1_q36_35b
IDS=$(cat benchmarks/tasks/humaneval_dev_screen_ids.txt)
attempt humaneval_dev "$ROOT/results/${T}_he_dev/quality_*/server.log" -- python benchmarks/harness/bench_quality.py \
  --model $M --tag ${T}_he_dev --tasks benchmarks/tasks/humaneval_dev.py --n-predict 1024
attempt think_screen "$ROOT/results/${T}_screen/quality_*/server.log" -- python benchmarks/harness/bench_quality.py \
  --model $M --tag ${T}_screen --tasks benchmarks/tasks/humaneval_dev.py --only $IDS --think --temperature 0.6 --seed 1 --n-predict 4096
attempt zh_dev "$ROOT/results/${T}_zh/quality_*/server.log" -- scripts/run_zh_dev.sh $M ${T}_zh
attempt refusal_dev "$ROOT/results/${T}_refusal/refusal_*/server.log" -- python benchmarks/harness/bench_refusal.py \
  --model $M --tag ${T}_refusal
attempt ctx32k_dev_v2 "$ROOT/results/${T}_ctx32k_v2/quality_*/server.log" -- scripts/rr1_ctx32k_v2.sh $M ${T}_ctx32k_v2
log "rr1 regression baselines done"
