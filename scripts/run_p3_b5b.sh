#!/usr/bin/env bash
# Phase 3 / B5b: classic draft-model speculative decoding, Qwen3-0.6B Q8_0 drafting for E16 (runtime only).
# Waits for qwse-p3b2 (which ends with B5a). ctx 8192 for every config (target + draft KV must fit the 7.5 GiB GTT).
# Launch: systemd-run --user --unit=qwse-p3b5b --collect scripts/run_p3_b5b.sh
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=${QWSE_LLAMA_BIN:-local}
while systemctl --user is-active -q qwse-p3b2; do sleep 30; done
SRC=$QWSE_DATA/QWSE/downloads/Qwen__Qwen3-0.6B-GGUF/Qwen3-0.6B-Q8_0.gguf
D=models/drafts/qwen3-0.6b-q8_0.gguf
[ -f $D ] || cp $SRC $D
echo "9465e63a22add5354d9bb4b99e90117043c7124007664907259bd16d043bb031  $D" | sha256sum -c || exit 1
chmod 444 $D
O=results/p3_speed/b5b_draft06
mkdir -p $O
M=models/experimental/e16_nemotron_lam0.15/model.gguf
scripts/wait_idle.sh
# cost of the draft alone (per token) and of the target verifying k tokens, for the decomposition
scripts/llama_tool.sh bench -m $D -o jsonl -r 5 -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 128 > $O/draft_alone.jsonl 2> $O/draft_alone.err
X="-md $D -ngld 99 -ctkd q8_0 -ctvd q8_0 --spec-type draft-simple"
python benchmarks/harness/bench_spec.py --model $M --tag p3_speed/b5b_draft06 --ctx 8192 \
  --spec none \
  --spec "$X --spec-draft-n-max 1" \
  --spec "$X --spec-draft-n-max 2" \
  --spec "$X --spec-draft-n-max 3" \
  --spec "$X --spec-draft-n-max 4" \
  --spec "$X --spec-draft-n-max 6 --spec-draft-p-min 0.6" \
  --spec "$X --spec-draft-n-max 8 --spec-draft-p-min 0.8"
echo "b5b done $(date '+%F %T')"
