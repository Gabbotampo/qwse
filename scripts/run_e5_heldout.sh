#!/usr/bin/env bash
# E5 out-of-sample check on ja/ko/zh man pages (never used for neuron selection). Runs after part 3.
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
until grep -q 'overnight3 done' logs/overnight3.log; do sleep 30; done
W=models/working/qwen3-8b-uncensored-Q4_K_M.gguf
python benchmarks/harness/bench_nll.py --model "$W" --tag baseline --set nll-heldout-v1 --make-base
python benchmarks/harness/bench_nll.py --model models/experimental/e5_zero_jako_specific/model.gguf --tag e5_zero_jako_specific --set nll-heldout-v1
python benchmarks/harness/bench_nll.py --model models/experimental/e5b_remove_dead_thr0.1/model.gguf --tag e5b_remove_dead_thr0.1 --set nll-heldout-v1
echo "heldout done"
