#!/usr/bin/env bash
# Phase 2 / E13: SWE-Lego donor interpolation. Waits for downloads, archive and the GPU queue.
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
for u in qwse-fetch2 qwse-p2he qwse-p2e6r; do while systemctl --user is-active --quiet $u; do sleep 60; done; done
grep -q "SWE-Lego-Qwen3-8B@.* complete" <(journalctl --user -u qwse-fetch2 --no-pager) || { echo "fetch incomplete"; exit 1; }
W=models/working/qwen3-8b-uncensored-Q4_K_M.gguf
mkdir -p checkpoints/imatrix_e13
# imatrix of the original on DEV text only: code calibration mix + DEV thinking traces (both disjoint from benchmarks)
cat checkpoints/calibration/code_mix_v1.txt checkpoints/imatrix_reason/calib_think_orig.txt > checkpoints/imatrix_e13/mix.txt
scripts/llama_tool.sh imatrix -m $W -f checkpoints/imatrix_e13/mix.txt -c 2048 -ngl 99 -fa on --parse-special \
    -o checkpoints/imatrix_e13/orig_mix.gguf > logs/imatrix_e13.log 2>&1 || { echo "imatrix failed"; exit 1; }
for lam in 0 0.5 1; do
  python scripts/make_e13_donor.py --donor Lego-X__SWE-Lego-Qwen3-8B --lam $lam --imatrix checkpoints/imatrix_e13/orig_mix.gguf || { echo "build $lam failed"; exit 1; }
done
for lam in 0 0.5 1; do
  M=models/experimental/e13_swe-lego-qwen3-8b_lam$lam/model.gguf
  python benchmarks/harness/bench_nll.py --model $M --tag e13_swelego_lam$lam --corpora code_python code_cpp code_rust docs_it ui_it ui_zh
  python benchmarks/harness/bench_quality.py --model $M --tag he_e13_swelego_lam$lam --tasks benchmarks/tasks/humaneval_dev.py --n-predict 1024
done
echo "e13 done"
