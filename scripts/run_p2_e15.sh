#!/usr/bin/env bash
# Phase 2 / E15: consolidated candidates built ONCE from BF16 (single quantisation), then held-out validation.
#   E15a = P(Qwen3-8B) + E12 bias (L28, alpha 0.5), imatrix Q4_K_M            (quality candidate, same speed)
#   E15b = E15a with the FFN neurons of E5b U E6r removed before quantisation   (fast candidate, ~-5.7 % bytes)
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
for u in qwse-p2e13 qwse-p2e14 qwse-p2e13b; do while systemctl --user is-active --quiet $u; do sleep 60; done; done
X=models/experimental
IM=checkpoints/imatrix_e13/orig_mix.gguf
# free internal disk: lambda=1 is rejected (worse PPL everywhere); archive it on QWSE_DATA if mounted
mountpoint -q $QWSE_DATA && scripts/archive_variants.sh e13_swe-lego-qwen3-8b_lam1
python scripts/make_e13_donor.py --donor Lego-X__SWE-Lego-Qwen3-8B --lam 0 --imatrix $IM --bias 28:0.5 --name e15a_bf16_e12 \
    || echo "E15a build failed"
python scripts/make_e13_donor.py --donor Lego-X__SWE-Lego-Qwen3-8B --lam 0 --imatrix $IM --bias 28:0.5 --name e15b_bf16_prune_e12 \
    --remove $X/e5b_remove_dead_thr0.1/neurons.json $X/e6_prune5_reason/neurons.json || echo "E15b build failed"
A=$X/e15a_bf16_e12/model.gguf; B=$X/e15b_bf16_prune_e12/model.gguf; L0=$X/e13_swe-lego-qwen3-8b_lam0/model.gguf
[ -f $A ] || A=$L0   # fallback: validate the lambda=0 rebuild itself
if [ -f $B ]; then
  python benchmarks/harness/bench_nll.py --set nll-think-v1 --model $B --tag e15b_bf16_prune_e12
  python benchmarks/harness/bench_nll.py --model $B --tag e15b_bf16_prune_e12 --corpora code_python code_cpp code_rust docs_it ui_it ui_zh
fi
for s in 1 2; do python benchmarks/harness/bench_quality.py --model $A --tag e15a_think8k --think --temperature 0.6 --seed $s --n-predict 8192 --kind exec; done
python benchmarks/harness/bench_quality.py --model $A --tag he_e15a --tasks benchmarks/tasks/humaneval_heldout.py --n-predict 1024
if [ -f $B ]; then
  python benchmarks/harness/bench_quality.py --model $B --tag he_e15b --tasks benchmarks/tasks/humaneval_heldout.py --n-predict 1024
  python benchmarks/harness/bench_quality.py --model $B --tag e15b_think8k --think --temperature 0.6 --seed 1 --n-predict 8192 --kind exec
fi
W=models/working/qwen3-8b-uncensored-Q4_K_M.gguf
for pair in "orig:$W" "lam0:$L0" "e15a:$A" "e15b:$B"; do
  [ -f "${pair#*:}" ] || continue
  scripts/wait_idle.sh
  python benchmarks/harness/bench_perf.py --model "${pair#*:}" --repeats 3 --tag "e15_perf_${pair%%:*}" --config ngl=99,ctx=32768
done
python benchmarks/harness/bench_quality.py --model $A --tag v2_e15a --tasks benchmarks/tasks/coding_tasks_v2.py
echo "e15 done"
