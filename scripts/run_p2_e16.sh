#!/usr/bin/env bash
# Phase 2 / E16: Nemotron-Cascade-8B donor (Qwen3-8B-Base sibling), interpolation P(I + lam (D - I)).
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
SSD=$QWSE_DATA/QWSE
mountpoint -q $QWSE_DATA || { echo "QWSE_DATA not mounted"; exit 1; }
# 1) space: rejected donor copy on the SSD (re-downloadable at the pinned revision 00f37992)
rm -f $SSD/hf/Lego-X__SWE-Lego-Qwen3-8B/*.safetensors && echo "SWE-Lego safetensors removed from SSD"
# 2) archive superseded variants (copies verified by sha256)
scripts/archive_variants.sh e14_e6r_e12 e13_swe-lego-qwen3-8b_lam0.5 e15c_bf16_prune e12_refl_l28_a0.5 e13_swe-lego-qwen3-8b_lam0
# 3) parent checkpoint back on the internal disk
rsync --bwlimit=60M $SSD/hf/Qwen__Qwen3-8B/*.safetensors checkpoints/e13/hf/Qwen__Qwen3-8B/ || { echo "restore failed"; exit 1; }
( cd checkpoints/e13/hf/Qwen__Qwen3-8B && while read -r f sha size; do echo "$sha  $f"; done < $QWSE_DATA/QWSE/hf/Qwen__Qwen3-8B/shards.txt | sha256sum -c --quiet ) && echo "Qwen3-8B restored and verified" || { echo "Qwen3-8B restore BAD"; exit 1; }
# 4) donor
QWSE_HF_DIR=$PWD/checkpoints/e13/hf scripts/fetch_hf_checkpoint.sh nvidia/Nemotron-Cascade-8B 276a779fe0c1fe2d63a68fd573fec7b4b0a1907e || exit 1
# 5) builds + DEV screening
for lam in 0.3 0.6 1; do
  python scripts/make_e13_donor.py --donor nvidia__Nemotron-Cascade-8B --lam $lam --imatrix checkpoints/imatrix_e13/orig_mix.gguf \
      --name e16_nemotron_lam$lam || { echo "build $lam failed"; continue; }
  M=models/experimental/e16_nemotron_lam$lam/model.gguf
  python benchmarks/harness/bench_nll.py --model $M --tag e16_nemotron_lam$lam --corpora code_python code_cpp code_rust docs_it ui_it ui_zh
  python benchmarks/harness/bench_quality.py --model $M --tag he_e16_nemotron_lam$lam --tasks benchmarks/tasks/humaneval_dev.py --n-predict 1024
done
echo "e16 done"
