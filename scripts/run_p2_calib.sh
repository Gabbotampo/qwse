#!/usr/bin/env bash
# Phase 2: DEV thinking traces of the original (calib-think-v1 + HumanEval dev[:16]), after qwse-p2think.
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
while systemctl --user is-active --quiet qwse-p2think; do sleep 30; done
python benchmarks/harness/gen_calib_traces.py --model models/working/qwen3-8b-uncensored-Q4_K_M.gguf --tag orig
echo "calib traces done"
