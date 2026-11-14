#!/usr/bin/env bash
# Phase 2 / E15c: lambda=0 rebuild + E5b U E6r neuron removal, NO steering bias: isolates the pruning effect in
# thinking (E14 = E6r + E12 fell to 6/16 on coding-v1 thinking seed 1, mostly bugfix tasks).
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
while systemctl --user is-active --quiet qwse-p2e15; do sleep 120; done
X=models/experimental
# needs the BF16 checkpoints internally: restore from QWSE_DATA if qwse-cleanup removed them
for repo in Qwen__Qwen3-8B Lego-X__SWE-Lego-Qwen3-8B; do
  if ! ls checkpoints/e13/hf/$repo/*.safetensors >/dev/null 2>&1; then
    rsync --bwlimit=60M $QWSE_DATA/QWSE/hf/$repo/*.safetensors checkpoints/e13/hf/$repo/ || { echo "restore failed"; exit 1; }
  fi
done
python scripts/make_e13_donor.py --donor Lego-X__SWE-Lego-Qwen3-8B --lam 0 --imatrix checkpoints/imatrix_e13/orig_mix.gguf \
    --name e15c_bf16_prune --remove $X/e5b_remove_dead_thr0.1/neurons.json $X/e6_prune5_reason/neurons.json || exit 1
python benchmarks/harness/bench_quality.py --model $X/e15c_bf16_prune/model.gguf --tag e15c_think8k --think --temperature 0.6 --seed 1 --n-predict 8192 --kind exec
echo "e15c done"
