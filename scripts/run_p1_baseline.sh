#!/usr/bin/env bash
# Phase 1 closure: complete the ORIGINAL model's baseline.
#  - thinking mode (Ollama default): 16 exec tasks, temperature 0.6, budget 8192 tokens, seeds 1-3
#  - coding-v2 sampled seeds 2-3 (seed 1 done) for a 3-seed v2 baseline
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
W=models/working/qwen3-8b-uncensored-Q4_K_M.gguf
for s in 2 3; do
  python benchmarks/harness/bench_quality.py --tasks benchmarks/tasks/coding_tasks_v2.py --model "$W" --tag v2_orig_sampled \
      --kind exec --temperature 0.6 --seed $s
done
for s in 1 2 3; do
  python benchmarks/harness/bench_quality.py --model "$W" --tag baseline_think8k --kind exec --think \
      --temperature 0.6 --seed $s --n-predict 8192
done
echo "p1 baseline done"
