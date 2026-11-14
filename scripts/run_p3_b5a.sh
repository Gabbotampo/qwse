#!/usr/bin/env bash
# Phase 3 / B5a: n-gram speculative decoding on E16 (no draft model, runtime only). Waits for qwse-p3b1.
# Launch: systemd-run --user --unit=qwse-p3b5a --collect scripts/run_p3_b5a.sh
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=${QWSE_LLAMA_BIN:-local}
while systemctl --user is-active -q qwse-p3b1; do sleep 30; done
M=models/experimental/e16_nemotron_lam0.15/model.gguf
scripts/wait_idle.sh
python benchmarks/harness/bench_spec.py --model $M --tag p3_speed/b5a_ngram \
  --spec none \
  --spec "--spec-type ngram-simple" \
  --spec "--spec-type ngram-simple --spec-ngram-simple-size-n 6 --spec-ngram-simple-size-m 16" \
  --spec "--spec-type ngram-simple --spec-ngram-simple-size-n 4 --spec-ngram-simple-size-m 8" \
  --spec "--spec-type ngram-map-k" \
  --spec "--spec-type ngram-mod" \
  --spec "--spec-type ngram-mod --spec-ngram-mod-n-min 4 --spec-ngram-mod-n-max 16 --spec-ngram-mod-n-match 8" \
  --spec "--spec-type ngram-cache"
echo "b5a done $(date '+%F %T')"
