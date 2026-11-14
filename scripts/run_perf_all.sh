#!/usr/bin/env bash
# All speed A/Bs at the very end, after every load-insensitive measurement (qwse-e6fix, qwse-e6c) is done.
# Each run is gated by wait_idle; order alternates so session drift is spread over all variants.
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
while systemctl --user is-active --quiet qwse-e6fix || systemctl --user is-active --quiet qwse-e6c; do sleep 30; done
X=models/experimental
W=models/working/qwen3-8b-uncensored-Q4_K_M.gguf
for i in 1 2; do
  for pair in "orig:$W" "e5b:$X/e5b_remove_dead_thr0.1/model.gguf" "e6p5:$X/e6_prune5/model.gguf" \
              "e6p10:$X/e6_prune10/model.gguf" "e6p20:$X/e6_prune20/model.gguf"; do
    [ -f "${pair#*:}" ] || continue
    scripts/wait_idle.sh
    python benchmarks/harness/bench_perf.py --model "${pair#*:}" --repeats 3 --tag "e6_perf_${pair%%:*}$i" --config ngl=99,ctx=32768
  done
done
echo "perf all done"
