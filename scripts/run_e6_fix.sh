#!/usr/bin/env bash
# Re-run the two prune20 sampled seeds lost to the binary-stdout harness crash, after qwse-e6 is done.
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
while systemctl --user is-active --quiet qwse-e6; do sleep 30; done
for s in 1 4; do
  python benchmarks/harness/bench_quality.py --model models/experimental/e6_prune20/model.gguf --tag e6_prune20_sampled --kind exec --temperature 0.6 --seed $s
done
python benchmarks/harness/analyze_sampled.py baseline_sampled e6_prune20_sampled
echo "fix done"
