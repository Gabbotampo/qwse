#!/usr/bin/env bash
# Phase 2 / E13b: held-out confirmation of the lambda=0 rebuild (BF16 + abliteration + imatrix Q4_K_M) and
# multi-file check of the SWE-Lego interpolation (coding-v2 greedy), after qwse-p2e14.
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
for u in qwse-p2e13 qwse-p2e14; do while systemctl --user is-active --quiet $u; do sleep 60; done; done
L0=models/experimental/e13_swe-lego-qwen3-8b_lam0/model.gguf
L5=models/experimental/e13_swe-lego-qwen3-8b_lam0.5/model.gguf
python benchmarks/harness/bench_quality.py --model $L0 --tag he_e13_lam0 --tasks benchmarks/tasks/humaneval_heldout.py --n-predict 1024
python benchmarks/harness/bench_quality.py --model $L0 --tag v2_e13_lam0 --tasks benchmarks/tasks/coding_tasks_v2.py
python benchmarks/harness/bench_quality.py --model $L5 --tag v2_e13_lam05 --tasks benchmarks/tasks/coding_tasks_v2.py
echo "e13b done"
