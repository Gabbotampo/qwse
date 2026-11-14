#!/usr/bin/env bash
# E5b-b measurement queue (patched local llama.cpp build, needed for the non-uniform FFN).
# Load-insensitive measurements first; speed A/B last, each run gated by scripts/wait_idle.sh.
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
W=models/working/qwen3-8b-uncensored-Q4_K_M.gguf
R=models/experimental/e5b_remove_dead_thr0.1/model.gguf
C=models/experimental/e5b_requant_ctrl/model.gguf
python benchmarks/harness/bench_nll.py --model "$C" --tag e5b_requant_ctrl
python benchmarks/harness/bench_nll.py --model "$R" --tag e5b_remove_dead_thr0.1
python benchmarks/harness/bench_quality.py --model "$R" --tag e5b_remove_dead_thr0.1
for i in 1 2; do
  scripts/wait_idle.sh; python benchmarks/harness/bench_perf.py --model "$W" --repeats 3 --tag "e5b_perf_ab_orig$i" --config ngl=99,ctx=32768
  scripts/wait_idle.sh; python benchmarks/harness/bench_perf.py --model "$R" --repeats 3 --tag "e5b_perf_ab_pruned$i" --config ngl=99,ctx=32768
done
echo "queue done"
