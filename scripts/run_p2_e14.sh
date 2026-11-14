#!/usr/bin/env bash
# Phase 2 / E14: E6r (reasoning-aware 5 % pruning) + E12 steering bias; held-out thinking check (seed 1, 8192).
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
while systemctl --user is-active --quiet qwse-p2e13; do sleep 60; done
python scripts/make_e12_bake.py --layer 28 --alpha 0.5 --base models/experimental/e6_prune5_reason/model.gguf \
    --name e14_e6r_e12 || { echo "bake failed"; exit 1; }
M=models/experimental/e14_e6r_e12/model.gguf
python benchmarks/harness/bench_nll.py --set nll-think-v1 --model $M --tag e14_e6r_e12
python benchmarks/harness/bench_quality.py --model $M --tag e14_think8k --think --temperature 0.6 --seed 1 --n-predict 8192 --kind exec
echo "e14 done"
