#!/usr/bin/env bash
# T1 preparation baselines of the ORIGINAL base model (authorised by the owner 2026-11-16), one at a time, DEV only:
#   1. ctx32k-dev-v2 (frozen protocol: greedy, thinking off, n_predict 2048, context 32768)
#   2. reason-dev-v1 (frozen items; runner frozen in FROZEN_reason-dev-runner-v1.sha256)
# Each waits for an idle machine first; scripts/t0a_measure.py records RSS, GTT, swap and wall time and never stops
# other processes. No held-out suite, no variant.
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
for f in FROZEN_ctx32k-dev-v2.sha256 FROZEN_reason-dev-v1.sha256 FROZEN_reason-dev-runner-v1.sha256; do
    sha256sum -c --quiet "$f" || { echo "files differ from $f"; exit 1; }
done
sha256sum -c --quiet models/candidates/huihui-qwen3.6-35b-a3b-abliterated/model.jns.sha256 || { echo "base model.jns differs"; exit 1; }
export QWSE_LLAMA_BIN=p3 GGML_VK_FA_WG_PER_CORE=8 QWSE_JANAS_ARGS="--quality high --no-store --keep 2"
M=models/candidates/huihui-qwen3.6-35b-a3b-abliterated/model.jns
scripts/wait_idle.sh
python scripts/t0a_measure.py ctx32k_dev_v2 -- scripts/run_ctx32k_dev_v2.sh $M t0a_q36_35b_ctx32k_v2
echo "ctx32k-dev-v2 done $(date '+%F %T')"
scripts/wait_idle.sh
python scripts/t0a_measure.py reason_dev -- python benchmarks/harness/run_reason_dev.py --model $M \
  --tag t0a_q36_35b_reason_dev --ctx 32768
echo "reason-dev-v1 done $(date '+%F %T')"
