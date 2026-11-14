#!/usr/bin/env bash
# Phase 3 downloads authorised by the user on 2026-11-12 (pinned revisions, sha256 verified).
set -uo pipefail
cd "$(dirname "$0")/.."
S=$QWSE_DATA/QWSE/downloads
mountpoint -q $QWSE_DATA || { echo "QWSE_DATA not mounted"; exit 1; }
scripts/fetch_hf_files.sh Qwen/Qwen3-0.6B-GGUF 23749fefcc72300e3a2ad315e1317431b06b590a $S/Qwen__Qwen3-0.6B-GGUF \
  Qwen3-0.6B-Q8_0.gguf LICENSE README.md params || exit 1
scripts/fetch_hf_files.sh z-lab/Qwen3-8B-DFlash-b16 9b41424b7109f9c5413454f481b09a82b85333f4 $S/z-lab__Qwen3-8B-DFlash-b16 \
  model.safetensors config.json README.md || exit 1
# donor with a permissive licence (MIT), replaces Nemotron per the user's decision; working copy on the internal disk
QWSE_HF_DIR=checkpoints/e13/hf scripts/fetch_hf_checkpoint.sh deepseek-ai/DeepSeek-R1-0528-Qwen3-8B 6e8885a6ff5c1dc5201574c8fd700323f23c25fa
df -h /home $QWSE_DATA
