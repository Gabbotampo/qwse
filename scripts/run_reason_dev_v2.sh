#!/usr/bin/env bash
# reason-dev-v1 baseline of the ORIGINAL base model with runner v2 (authorised by the owner 2026-11-16; v1's run was
# invalid). Queued after the ctx32k-dev-v2 retry, never in parallel; waits for an idle machine; DEV only.
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
while systemctl --user is-active --quiet qwse-p4t1base || systemctl --user is-active --quiet qwse-p4ctx32kretry; do sleep 60; done
for f in FROZEN_reason-dev-v1.sha256 FROZEN_reason-dev-runner-v2.sha256; do
    sha256sum -c --quiet "$f" || { echo "files differ from $f"; exit 1; }
done
sha256sum -c --quiet models/candidates/huihui-qwen3.6-35b-a3b-abliterated/model.jns.sha256 || { echo "base model.jns differs"; exit 1; }
export QWSE_LLAMA_BIN=p3 GGML_VK_FA_WG_PER_CORE=8 QWSE_JANAS_ARGS="--quality high --no-store --keep 2"
M=models/candidates/huihui-qwen3.6-35b-a3b-abliterated/model.jns
scripts/wait_idle.sh
python scripts/t0a_measure.py reason_dev_v2 -- python benchmarks/harness/run_reason_dev.py --model $M \
  --tag t0a_q36_35b_reason_dev_v2 --ctx 32768
echo "reason-dev-v1 (runner v2) done $(date '+%F %T')"
