#!/usr/bin/env bash
# Phase 2: second thinking seed and coding-v2 for E15b (fast candidate).
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
B=models/experimental/e15b_bf16_prune_e12/model.gguf
python benchmarks/harness/bench_quality.py --model $B --tag v2_e15b --tasks benchmarks/tasks/coding_tasks_v2.py
python benchmarks/harness/bench_quality.py --model $B --tag e15b_think8k --think --temperature 0.6 --seed 2 --n-predict 8192 --kind exec
echo "e15d done"
