#!/usr/bin/env bash
# Phase 2 / E16d: complete the Nemotron evaluation before choosing the final candidate.
# Pre-registered decision rule (claude.md P2-8): most coding-v1 thinking passes (2 seeds) subject to
# coding-v2 greedy >= original - 1 (19) and HumanEval held-out >= original (101); ties -> lowest thinking time;
# if no Nemotron variant satisfies the constraints, E15b stays.
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
X=models/experimental
mountpoint -q $QWSE_DATA && scripts/archive_variants.sh e16_nemotron_lam0.6 e16_nemotron_lam1
M3=$X/e16_nemotron_lam0.3/model.gguf
python benchmarks/harness/bench_quality.py --model $M3 --tag v2_e16_lam0.3 --tasks benchmarks/tasks/coding_tasks_v2.py
python benchmarks/harness/bench_quality.py --model $M3 --tag he_e16_lam0.3 --tasks benchmarks/tasks/humaneval_heldout.py --n-predict 1024
python scripts/make_e13_donor.py --donor nvidia__Nemotron-Cascade-8B --lam 0.15 --imatrix checkpoints/imatrix_e13/orig_mix.gguf \
    --name e16_nemotron_lam0.15 || { echo "build 0.15 failed"; exit 1; }
M1=$X/e16_nemotron_lam0.15/model.gguf
python benchmarks/harness/bench_quality.py --model $M1 --tag he_e16_nemotron_lam0.15 --tasks benchmarks/tasks/humaneval_dev.py --n-predict 1024
for s in 1 2; do python benchmarks/harness/bench_quality.py --model $M1 --tag e16_think8k_lam0.15 --think --temperature 0.6 --seed $s --n-predict 8192 --kind exec; done
python benchmarks/harness/bench_quality.py --model $M1 --tag v2_e16_lam0.15 --tasks benchmarks/tasks/coding_tasks_v2.py
python benchmarks/harness/bench_quality.py --model $M1 --tag he_e16_lam0.15 --tasks benchmarks/tasks/humaneval_heldout.py --n-predict 1024
echo "e16d done"
