#!/usr/bin/env bash
# Phase 3 / new base candidates (user authorised 2026-11-14: uncensored versions, Apache-2.0).
# Huihui abliterated (same author as the project's original base), imatrix GGUF by mradermacher, pinned revisions.
set -uo pipefail
cd "$(dirname "$0")/.."
scripts/fetch_hf_files.sh mradermacher/Huihui-Qwen3.5-9B-abliterated-i1-GGUF 4cc15cd6f643e668e18902550f80e2274a212473 \
  models/candidates/huihui-qwen3.5-9b-abliterated Huihui-Qwen3.5-9B-abliterated.i1-Q4_K_M.gguf
scripts/fetch_hf_files.sh mradermacher/Huihui-Qwen3.6-35B-A3B-abliterated-i1-GGUF 860d616938187b0a7fb2dfcb24d07911b6364904 \
  models/candidates/huihui-qwen3.6-35b-a3b-abliterated Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf
echo "downloads done $(date '+%F %T')"
