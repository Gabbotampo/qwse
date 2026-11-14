#!/usr/bin/env bash
# coding-v2 runs lost to the 10:31 OOM (generated program without memory cap), now with the cgroup cap.
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
while systemctl --user is-active --quiet qwse-e10; do sleep 60; done
V2=benchmarks/tasks/coding_tasks_v2.py
W=models/working/qwen3-8b-uncensored-Q4_K_M.gguf
E6C=models/experimental/e6c_prune5_jako_off/model.gguf
python benchmarks/harness/bench_quality.py --tasks $V2 --model "$E6C" --tag v2_e6c
for m in "orig:$W" "e6c:$E6C"; do
  python benchmarks/harness/bench_quality.py --tasks $V2 --model "${m#*:}" --tag "v2_${m%%:*}_sampled" --kind exec --temperature 0.6 --seed 1
done
echo "day2 done"
