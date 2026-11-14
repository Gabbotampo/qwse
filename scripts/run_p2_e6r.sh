#!/usr/bin/env bash
# Phase 2 / E6r: E6 5 % with reasoning-aware importance; KLD on nll-think-v1 and nll-v1 (same bytes as E6 5 %).
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
while systemctl --user is-active --quiet qwse-p2he; do sleep 60; done
python scripts/make_e6_prune.py --frac 0.05 --importance reason_mix || { echo "build failed"; exit 1; }
M=models/experimental/e6_prune5_reason/model.gguf
python benchmarks/harness/bench_nll.py --set nll-think-v1 --model $M --tag e6_prune5_reason
python benchmarks/harness/bench_nll.py --model $M --tag e6_prune5_reason
echo "e6r done"
