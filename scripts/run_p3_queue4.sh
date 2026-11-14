#!/usr/bin/env bash
# Phase 3 queue, part 4 (prepared 2026-11-13 08:30): runs after qwse-p3q3.
#  agent-v1 seed 2 (E16, original) for a second paired sample; SAE collection (orig, E16); then whatever E17 decides
#  (validation / quantisation formats) is queued separately once the DEV screening is read.
# Launch: systemd-run --user --unit=qwse-p3q4 --collect scripts/run_p3_queue4.sh
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
while systemctl --user is-active -q qwse-p3q3; do sleep 60; done
export QWSE_LLAMA_BIN=p3 GGML_VK_FA_WG_PER_CORE=8
scripts/wait_idle.sh
echo "== agent seed 2 $(date '+%T')"
python benchmarks/agent/harness.py --model models/experimental/e16_nemotron_lam0.15/model.gguf --tag agent_e16 --seed 2
python benchmarks/agent/harness.py --model models/working/qwen3-8b-uncensored-Q4_K_M.gguf --tag agent_orig --seed 2
unset QWSE_LLAMA_BIN GGML_VK_FA_WG_PER_CORE
python benchmarks/agent/analyze.py agent_e16 agent_orig --seeds 1 2
echo "== SAE $(date '+%T')"
scripts/run_p3_c_sae.sh orig:models/working/qwen3-8b-uncensored-Q4_K_M.gguf e16:models/experimental/e16_nemotron_lam0.15/model.gguf
echo "queue4 done $(date '+%F %T')"
