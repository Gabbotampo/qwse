#!/usr/bin/env bash
# Phase 2 / E11: KL divergence on the original model's own thinking traces (nll-think-v1), for every
# variant built so far. Question: do the variants that lose accuracy in thinking diverge more on
# reasoning text than on the nll-v1 corpora? Evaluation only (traces come from the benchmark tasks).
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
X=models/experimental
W=models/working/qwen3-8b-uncensored-Q4_K_M.gguf
python benchmarks/harness/bench_nll.py --set nll-think-v1 --model $W --tag baseline --make-base
for v in e5b_remove_dead_thr0.1 e6c_prune5_jako_off e6_prune5 e5c_e5b_plus_jako_off e10a_e6c_gateup_q3k \
         e5_zero_jako_specific e6_prune10; do
  [ -f $X/$v/model.gguf ] && python benchmarks/harness/bench_nll.py --set nll-think-v1 --model $X/$v/model.gguf --tag $v
done
echo "p2 think kld done"
