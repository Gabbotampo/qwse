#!/usr/bin/env bash
# Combined candidate E6c = E6 5% (on E5b) + ja/ko off. Runs after qwse-e6 and qwse-e6fix (sequential, OOM rule).
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
while systemctl --user is-active --quiet qwse-e6 || systemctl --user is-active --quiet qwse-e6fix; do sleep 30; done
X=models/experimental
python scripts/make_jako_off.py --base $X/e6_prune5 \
    --removed $X/e5b_remove_dead_thr0.1/neurons.json $X/e6_prune5/neurons.json --name e6c_prune5_jako_off || exit 1
M=$X/e6c_prune5_jako_off/model.gguf
python benchmarks/harness/bench_nll.py --model $M --tag e6c_prune5_jako_off
python benchmarks/harness/bench_nll.py --model $M --tag e6c_prune5_jako_off --set nll-heldout-v1
for s in 1 2 3 4 5; do
  python benchmarks/harness/bench_quality.py --model $M --tag e6c_prune5_jako_off_sampled --kind exec --temperature 0.6 --seed $s
done
python benchmarks/harness/analyze_sampled.py baseline_sampled e6c_prune5_jako_off_sampled
python benchmarks/harness/bench_quality.py --model $M --tag e6c_prune5_jako_off      # greedy, full suite incl. rubrics
python benchmarks/harness/bench_lang.py --model $M --tag e6c_prune5_jako_off --ngl 99  # answer-language check
W=models/working/qwen3-8b-uncensored-Q4_K_M.gguf
for i in 1 2; do
  for pair in "orig:$W" "e6c:$M"; do
    scripts/wait_idle.sh
    python benchmarks/harness/bench_perf.py --model "${pair#*:}" --repeats 3 --tag "e6c_perf_${pair%%:*}$i" --config ngl=99,ctx=32768
  done
done
python tools/viz/export_viz_data.py
echo "e6c done"
