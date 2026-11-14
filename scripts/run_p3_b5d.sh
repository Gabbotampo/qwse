#!/usr/bin/env bash
# Phase 3 / B5d: speculative decoding at the user's required context of 32k (user request 2026-11-12).
# Target E16 fully on the iGPU (ngl 99, KV q8_0, ctx 32768, as in every Phase 2/3 benchmark). Draft placements that
# keep the GTT (7.49 GiB) within limits: draft on CPU, draft KV q4_0, n-gram (no draft). Memory and swap recorded.
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=${QWSE_LLAMA_BIN:-local}
M=models/experimental/e16_nemotron_lam0.15/model.gguf
D6=models/drafts/qwen3-0.6b-q8_0.gguf
DF=models/drafts/qwen3-8b-dflash-q4_k_m.gguf
scripts/wait_idle.sh
python benchmarks/harness/bench_spec.py --model $M --tag p3_speed/b5d_32k --ctx 32768 \
  --spec none \
  --spec "--spec-type ngram-simple --spec-ngram-simple-size-n 6 --spec-ngram-simple-size-m 16" \
  --spec "-md $D6 -ngld 0 -td 8 --spec-type draft-simple --spec-draft-n-max 3" \
  --spec "-md $DF -ngld 0 -td 8 --spec-type draft-dflash --spec-draft-n-max 3"
# GPU-resident drafts at 32k are NOT run: E16 32k (4.7 + 2.25 GB KV) + draft (0.6B: ~1.6 GB with q4 KV; DFlash ~0.8 GB)
# exceed the 7.49 GiB GTT. Overcommitting the GTT crashed LM Studio on 2026-11-12 13:55 ("Not enough memory for
# command submission"). They need a larger GTT (kernel parameter, user's decision) or a smaller target context.
echo "b5d done $(date '+%F %T')"
