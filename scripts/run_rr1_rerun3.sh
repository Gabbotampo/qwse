#!/usr/bin/env bash
# Phase 4 rr1 follow-up 3: code-hard-v1 RE-RUN, second attempt (2026-11-19). The first attempt (code_hard_dev_rerun,
# started 20:55:51) was stopped at the owner's request at 21:01 so that an application could be used; restarted on
# the owner's signal. Copied from run_rr1_rerun2.sh, which was:
# Phase 4 rr1 follow-up 2: RE-RUN of agent-dev-24-v1 seed 1 and code-hard-v1 (2026-11-18). The user journal shows a
# browser (LibreWolf) running 14:58-14:59 and 15:26-17:38, i.e. during part of seed 1 and all of code-hard: their
# memory figures are contaminated by an external load. Same protocol as run_rr1_baseline.sh; new tag and names,
# nothing overwritten; starts only after qwse-rr1 and qwse-rr1-s2rerun have finished.
# Original header follows:
# Phase 4 reproducible baseline rerun "rr1" (authorised by the owner 2026-11-18, priority G): ORIGINAL base model only,
# frozen DEV suites only, under the protocol of docs/phase4/PHASE4_JANAS_REPRODUCIBLE_PROTOCOL.md:
#   --cache 6.1 (calibration), --keep-memory 0.7, --keep-disk 0, JANAS_WARM=0, a fresh copy of the read-only Janas
#   seed as XDG_CACHE_HOME for every suite, mains power, idle machine, t0a_measure schema v2 (2 s process sampling),
#   each suite in its own systemd scope (cgroup peaks per suite, MemoryMax 11G) with scripts/rr1_guard.py verifying
#   the engine's startup line and watching memory.
# Order: agent-dev-24-v1 seed 1, seed 2; code-hard-v1; janas-bench 32k; reason-dev-v1 (runner v2).
# New outputs only (results/rr1_*), nothing overwritten. No variant, no held-out, no change to any benchmark.
set -uo pipefail
# 2026-11-20: historical one-shot runner (already executed). Heavy rr1 sessions must now start through
# scripts/rr1_guarded_scope.sh (thermal guard, PHASE4_THERMAL_GUARD_SPEC.md); this runner does not, so it refuses.
echo "$(basename "$0"): historical runner without the thermal guard; use scripts/rr1_guarded_scope.sh. Not run." >&2; exit 2
cd "$(dirname "$0")/.."
source scripts/env.sh
ROOT=$PWD
SEED=$HOME/QWSE_phase4_state/janas-seed-20261118
RUNS=$HOME/QWSE_phase4_state/runs-rr1
G=models/candidates/huihui-qwen3.6-35b-a3b-abliterated/Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf
M=$ROOT/models/candidates/huihui-qwen3.6-35b-a3b-abliterated/model.jns
CACHE=6.1
export QWSE_MEASURE_OUT=$ROOT/results/rr1_q36_35b QWSE_MEASURE_PROC_INTERVAL=2.0 JANAS_WARM=0
export QWSE_LLAMA_BIN=p3 GGML_VK_FA_WG_PER_CORE=8
export QWSE_JANAS_ARGS="--quality high --no-store --keep 2 --keep-memory 0.7 --keep-disk 0 --cache $CACHE"
mkdir -p "$QWSE_MEASURE_OUT" "$RUNS"
log() { echo "[$(date '+%F %T')] $*"; }

# integrity of the model and the frozen suites, once
echo "17409d9bf3128e9d6b67404da70079d97b158047379dcb6560657759e04f34b5  $G" | sha256sum -c --quiet || { log "base GGUF differs"; exit 1; }
sha256sum -c --quiet models/candidates/huihui-qwen3.6-35b-a3b-abliterated/model.jns.sha256 || { log "base model.jns differs"; exit 1; }
for f in FROZEN_agent-dev-24-v1.sha256 FROZEN_code-hard-v1.sha256 FROZEN_reason-dev-v1.sha256 FROZEN_reason-dev-runner-v2.sha256; do
  sha256sum -c --quiet "$f" || { log "files differ from $f"; exit 1; }
done
(cd "$SEED/janas" && sha256sum -c --quiet ../SEED_MANIFEST.sha256) || { log "Janas seed differs from its manifest"; exit 1; }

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
  scripts/wait_idle.sh
  env_record "$name" || return 1
  log "== $name start"
  python scripts/rr1_guard.py "$name" "qwse-rr1-$name.scope" "$CACHE" "$glob" > "$QWSE_MEASURE_OUT/$name.guard.out" 2>&1 &
  local gpid=$!
  systemd-run --user --scope --unit="qwse-rr1-$name" -p MemoryMax=11G -q \
    env XDG_CACHE_HOME="$st" python scripts/t0a_measure.py "$name" -- "$@"
  local rc=$?
  wait $gpid
  log "== $name end rc=$rc"
}

T=rr1r_q36_35b
suite code_hard_dev_rerun2 "$ROOT/results/${T}_code_hard/quality_*/server.log" -- python benchmarks/harness/bench_quality.py \
  --model $M --tag ${T}_code_hard --tasks benchmarks/tasks/code_hard.py --n-predict 4096 --ctx 32768
log "rr1 code-hard rerun 2 done"
