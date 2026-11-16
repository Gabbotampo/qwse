#!/usr/bin/env bash
# code-hard-v1 baseline of the base model (authorised by the owner 2026-11-16), frozen protocol: greedy, thinking off,
# n_predict 4096, context 32768, Janas runtime with the composite settings. Waits for an idle machine and never
# stops other processes (scripts/t0a_measure.py waits for foreign inference processes).
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
sha256sum -c FROZEN_code-hard-v1.sha256 || { echo "code-hard-v1 files differ from the freeze"; exit 1; }
scripts/wait_idle.sh
export QWSE_LLAMA_BIN=p3 GGML_VK_FA_WG_PER_CORE=8 QWSE_JANAS_ARGS="--quality high --no-store --keep 2"
M=models/candidates/huihui-qwen3.6-35b-a3b-abliterated/model.jns
python scripts/t0a_measure.py code_hard_dev -- python benchmarks/harness/bench_quality.py --model $M \
  --tag t0a_q36_35b_code_hard --tasks benchmarks/tasks/code_hard.py --n-predict 4096 --ctx 32768
echo "code-hard baseline done $(date '+%F %T')"
