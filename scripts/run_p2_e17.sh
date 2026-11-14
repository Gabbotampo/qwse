#!/usr/bin/env bash
# Phase 2 / E17: QWSE-8B-fast = QWSE-8B (E16 lam 0.15) minus the E5b U E6r FFN neurons, built once from BF16;
# full validation; third thinking seed for QWSE-8B; speed A/B at the end (wait_idle).
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
X=models/experimental
Q=$X/e16_nemotron_lam0.15/model.gguf
python scripts/make_e13_donor.py --donor nvidia__Nemotron-Cascade-8B --lam 0.15 --imatrix checkpoints/imatrix_e13/orig_mix.gguf \
    --name e17_qwse8b_fast --remove $X/e5b_remove_dead_thr0.1/neurons.json $X/e6_prune5_reason/neurons.json || { echo "build failed"; exit 1; }
F=$X/e17_qwse8b_fast/model.gguf
python benchmarks/harness/bench_quality.py --model $F --tag he_e17_fast --tasks benchmarks/tasks/humaneval_dev.py --n-predict 1024
python benchmarks/harness/bench_quality.py --model $F --tag v2_e17_fast --tasks benchmarks/tasks/coding_tasks_v2.py
for s in 1 2; do python benchmarks/harness/bench_quality.py --model $F --tag v2_e17_fast_sampled --tasks benchmarks/tasks/coding_tasks_v2.py --kind exec --temperature 0.6 --seed $s; done
for s in 1 2; do python benchmarks/harness/bench_quality.py --model $F --tag e17_fast_think8k --think --temperature 0.6 --seed $s --n-predict 8192 --kind exec; done
python benchmarks/harness/bench_quality.py --model $F --tag he_e17_fast_heldout --tasks benchmarks/tasks/humaneval_heldout.py --n-predict 1024
python benchmarks/harness/bench_quality.py --model $Q --tag e16_think8k_lam0.15 --think --temperature 0.6 --seed 3 --n-predict 8192 --kind exec
W=models/working/qwen3-8b-uncensored-Q4_K_M.gguf
for i in 1 2; do for pair in "orig:$W" "qwse:$Q" "fast:$F"; do
  scripts/wait_idle.sh
  python benchmarks/harness/bench_perf.py --model "${pair#*:}" --repeats 3 --tag "e17_perf_${pair%%:*}$i" --config ngl=99,ctx=32768
done; done
echo "e17 done"
