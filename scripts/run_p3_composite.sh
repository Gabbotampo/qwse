#!/usr/bin/env bash
# Phase 3 / new-base candidates: the held-out composite of the 30 % goal (2026-11-14), exactly the E16/E17 protocol.
#   scripts/run_p3_composite.sh <model.gguf|model.jns> <tag>
# Smoke gate first: HumanEval DEV greedy (41, DEV split, also a data point); below 20/41 the prompt format is taken
# as broken and the run stops (nothing held-out is spent). Then coding-v1 thinking (2 seeds, 8192), coding-v2 greedy +
# 2 sampled seeds, HumanEval held-out, language fidelity, agent-v1 seeds 1-2 (frozen harness).
# .jns files run on Janas through benchmarks/harness/common.py (CPU; QWSE_JANAS_ARGS).
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
M=$1; T=$2
export QWSE_LLAMA_BIN=p3 GGML_VK_FA_WG_PER_CORE=8
echo "== $T smoke: HumanEval DEV $(date '+%T')"
python benchmarks/harness/bench_quality.py --model $M --tag he_dev_$T --tasks benchmarks/tasks/humaneval_dev.py --n-predict 1024
P=$(python3 - "$T" <<'PY'
import json, glob, sys
f = sorted(glob.glob(f"results/he_dev_{sys.argv[1]}/*/summary.json"))[-1]
print(sum(t["passed"] for t in json.load(open(f))["tasks"]))
PY
)
echo "HE dev $P/41"
[ "${P:-0}" -lt 20 ] && { echo "smoke gate FAILED: stopping $T"; exit 1; }
echo "== $T coding-v1 thinking $(date '+%T')"
for s in 1 2; do python benchmarks/harness/bench_quality.py --model $M --tag ${T}_think8k --think --temperature 0.6 --seed $s --n-predict 8192 --kind exec; done
echo "== $T coding-v2 $(date '+%T')"
python benchmarks/harness/bench_quality.py --model $M --tag v2_$T --tasks benchmarks/tasks/coding_tasks_v2.py
for s in 1 2; do python benchmarks/harness/bench_quality.py --model $M --tag v2_${T}_sampled --tasks benchmarks/tasks/coding_tasks_v2.py --kind exec --temperature 0.6 --seed $s; done
echo "== $T held-out HE + languages $(date '+%T')"
python benchmarks/harness/bench_quality.py --model $M --tag he_held_$T --tasks benchmarks/tasks/humaneval_heldout.py --n-predict 1024
python benchmarks/harness/bench_lang.py --model $M --tag lang_$T
echo "== $T agent-v1 $(date '+%T')"
for s in 1 2; do python benchmarks/agent/harness.py --model $M --tag agent_$T --seed $s; done
python benchmarks/agent/analyze.py agent_$T agent_e16 agent_orig --seeds 1 2
echo "composite $T done $(date '+%F %T')"
