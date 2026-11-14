#!/usr/bin/env bash
# Overnight chain part 3: E3 combined candidate (E5b-b + least important layer), KLD, then 3-way speed A/B.
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
until grep -q 'overnight2 done' logs/overnight2.log; do sleep 30; done
python scripts/make_e3_combined.py --n 1
E3=models/experimental/e3_e5b_drop1/model.gguf
python benchmarks/harness/bench_nll.py --model "$E3" --tag e3_e5b_drop1
W=models/working/qwen3-8b-uncensored-Q4_K_M.gguf
R=models/experimental/e5b_remove_dead_thr0.1/model.gguf
for i in 1 2; do
  for pair in "orig:$W" "e5b:$R" "e3:$E3"; do
    scripts/wait_idle.sh
    python benchmarks/harness/bench_perf.py --model "${pair#*:}" --repeats 3 --tag "e3_perf_ab_${pair%%:*}$i" --config ngl=99,ctx=32768
  done
done
echo "overnight3 done"
