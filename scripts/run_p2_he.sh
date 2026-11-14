#!/usr/bin/env bash
# Phase 2: HumanEval baselines (independent benchmark), greedy, no thinking, after qwse-p2e12.
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
while systemctl --user is-active --quiet qwse-p2e12 || systemctl --user is-active --quiet qwse-p2e12b; do sleep 60; done
W=models/working/qwen3-8b-uncensored-Q4_K_M.gguf
E5B=models/experimental/e5b_remove_dead_thr0.1/model.gguf
python benchmarks/harness/bench_quality.py --model $W --tag he_orig --tasks benchmarks/tasks/humaneval_dev.py --n-predict 1024
python benchmarks/harness/bench_quality.py --model $W --tag he_orig --tasks benchmarks/tasks/humaneval_heldout.py --n-predict 1024
python benchmarks/harness/bench_quality.py --model $E5B --tag he_e5b --tasks benchmarks/tasks/humaneval_heldout.py --n-predict 1024
echo "he done"
