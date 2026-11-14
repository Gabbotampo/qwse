#!/usr/bin/env bash
# Phase 2 / E12b: bake the reflection steering vector (layer 28, alpha from the screen) into the weights,
# check equivalence with the runtime control vector, then HELD-OUT validation: coding-v1 thinking, 8192 tokens,
# seeds 1 and 2 (baseline: results/baseline_think8k, same settings).
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
while systemctl --user is-active --quiet qwse-p2e12; do sleep 60; done
A=$(python analysis/reasoning/pick_alpha.py)
echo "chosen alpha $A"
[ "$A" = none ] && { echo "no alpha beats the base on DEV, stopping"; exit 0; }
W=models/working/qwen3-8b-uncensored-Q4_K_M.gguf
python scripts/make_e12_bake.py --layer 28 --alpha $A || { echo "bake failed"; exit 1; }
M=models/experimental/e12_refl_l28_a$(python -c "print(f'{float(\"$A\"):g}')")/model.gguf
python benchmarks/harness/check_equiv.py --a $W --a-extra "--control-vector-scaled checkpoints/cvec/refl_l28_a${A}.gguf:1.0 --control-vector-layer-range 28 28" --b $M
for s in 1 2; do
  python benchmarks/harness/bench_quality.py --model $M --tag e12_think8k --think --temperature 0.6 --seed $s --n-predict 8192 --kind exec
done
echo "e12b done"
