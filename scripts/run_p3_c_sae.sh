#!/usr/bin/env bash
# Phase 3 / C: Qwen-Scope SAE analysis (layers 12/20/28). Residuals of the SAME DEV texts for each model
# (llama-qwse-hidden, ctx 12288, KV f16: ~6.5 GB GTT, safe), SAE encoding on CPU one layer at a time, then the report.
#   scripts/run_p3_c_sae.sh orig:models/working/qwen3-8b-uncensored-Q4_K_M.gguf e16:models/experimental/e16_nemotron_lam0.15/model.gguf [...]
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
mountpoint -q $QWSE_DATA || { echo "QWSE_DATA not mounted (SAE files)"; exit 1; }
tags=()
for pair in "$@"; do
  tag=${pair%%:*}; model=${pair#*:}
  tags+=("$tag")
  [ -f checkpoints/sae/$tag/codes_l28.npz ] && continue
  scripts/wait_idle.sh > /dev/null
  python analysis/sae/sae_pipeline.py collect --tag "$tag" --model "$model" || { echo "collect $tag failed"; exit 1; }
done
python analysis/sae/sae_analyze.py --tags "${tags[@]}"
echo "sae done $(date '+%F %T')"
