#!/usr/bin/env bash
# 2026-11-15: queue 7 lost the language probes of Qwen3.6-35B (janas-server has no /tokenize; bench_lang.py now falls
# back to llama-tokenize on the vocabulary GGUF). Re-runs only that step, after queue 7 and the deep check.
# Launch: systemd-run --user --unit=qwse-p3lang35 --collect scripts/run_p3_lang35_retry.sh
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
while systemctl --user is-active --quiet qwse-p3q7 || systemctl --user is-active --quiet qwse-p4deep; do sleep 300; done
scripts/wait_idle.sh
export QWSE_LLAMA_BIN=p3 GGML_VK_FA_WG_PER_CORE=8 QWSE_JANAS_ARGS="--quality high --no-store --keep 2"
python benchmarks/harness/bench_lang.py --model models/candidates/huihui-qwen3.6-35b-a3b-abliterated/model.jns --tag lang_q36_35b_abl
echo "lang retry done $(date '+%F %T')"
