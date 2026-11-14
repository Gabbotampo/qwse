#!/usr/bin/env bash
# E5b-b follow-up: noise floor of the coding suite and multi-sample exec pass rates.
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
W=models/working/qwen3-8b-uncensored-Q4_K_M.gguf
R=models/experimental/e5b_remove_dead_thr0.1/model.gguf
C=models/experimental/e5b_requant_ctrl/model.gguf
while pgrep -f run_e5b_b_queue.sh >/dev/null; do sleep 30; done   # never overlap with the speed A/B
python benchmarks/harness/bench_quality.py --model "$C" --tag e5b_requant_ctrl
for s in 1 2 3 4 5; do
  python benchmarks/harness/bench_quality.py --model "$W" --tag baseline_sampled --kind exec --temperature 0.6 --seed $s
  python benchmarks/harness/bench_quality.py --model "$R" --tag e5b_remove_dead_thr0.1_sampled --kind exec --temperature 0.6 --seed $s
done
echo "extra done"
