#!/usr/bin/env bash
# Phase 3: Qwen-Scope SAE, only layers 12/20/28 (user authorisation 2026-11-12), to QWSE_DATA, sha256 verified.
set -uo pipefail
cd "$(dirname "$0")/.."
while systemctl --user is-active -q qwse-p3dl; do sleep 30; done
mountpoint -q $QWSE_DATA || { echo "QWSE_DATA not mounted"; exit 1; }
scripts/fetch_hf_files.sh Qwen/SAE-Res-Qwen3-8B-Base-W64K-L0_50 9b7d647127c303dd371e5dbd992236bd9799b171 \
  $QWSE_DATA/QWSE/downloads/Qwen__SAE-Res-Qwen3-8B-Base-W64K-L0_50 \
  config.json LICENSE README.md layer28.sae.pt layer20.sae.pt layer12.sae.pt
df -h $QWSE_DATA
