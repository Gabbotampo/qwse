#!/usr/bin/env bash
# Day 2026-11-09 (after qwse-night2). Priority 1: is the THINKING-mode drop of E6c real (seed-1: 11/16 vs 6/16)?
# More thinking samples for orig, E5b and E6c (E5b separates "E6 pruning" from "ja/ko off").
# Priority 2: coding-v2 greedy + one sampled seed. All load-insensitive (no speed measurement).
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
while systemctl --user is-active --quiet qwse-night2; do sleep 60; done
X=models/experimental
W=models/working/qwen3-8b-uncensored-Q4_K_M.gguf
E5B=$X/e5b_remove_dead_thr0.1/model.gguf
E6C=$X/e6c_prune5_jako_off/model.gguf
for s in 2 1; do
  for m in "orig:$W" "e6c:$E6C" "e5b:$E5B"; do
    [ "$s" = 1 ] && [ "${m%%:*}" != e5b ] && continue      # seed 1 already done for orig and e6c
    python benchmarks/harness/bench_quality.py --model "${m#*:}" --tag "e9_think_${m%%:*}" --kind exec \
        --think --temperature 0.6 --seed $s --n-predict 4096
  done
done
echo "think2 done"
V2=benchmarks/tasks/coding_tasks_v2.py
for m in "orig:$W" "e6c:$E6C"; do
  python benchmarks/harness/bench_quality.py --tasks $V2 --model "${m#*:}" --tag "v2_${m%%:*}"
done
for m in "orig:$W" "e6c:$E6C"; do
  python benchmarks/harness/bench_quality.py --tasks $V2 --model "${m#*:}" --tag "v2_${m%%:*}_sampled" \
      --kind exec --temperature 0.6 --seed 1
done
echo "day done"
