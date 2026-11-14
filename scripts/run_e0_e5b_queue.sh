#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
until grep -q '^saved' logs/nll_base_run.log; do sleep 15; done
python benchmarks/harness/bench_nll.py --model models/working/qwen3-8b-uncensored-Q4_K_M.gguf --tag e0_sanity_selfkld --corpora code_python ui_ja
python benchmarks/harness/bench_nll.py --model models/experimental/e5b_zero_dead_thr0.1/model.gguf --tag e5b_zero_dead_thr0.1
echo "queue done"
