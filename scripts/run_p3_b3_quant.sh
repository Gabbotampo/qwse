#!/usr/bin/env bash
# Phase 3 / B3: quantisation formats of the final model, all from ONE F16 intermediate (never requantised from Q4).
#   scripts/run_p3_b3_quant.sh <donor dir name> <lambda> <tag>
#   e.g. scripts/run_p3_b3_quant.sh deepseek-ai__DeepSeek-R1-0528-Qwen3-8B 0.3 e17l03
# For every format: file size, tg128 at depth 0 and 16k (p3 build + FA patch), PPL on 3 nll-v1 corpora
# (-c 1024, memory-safe), HumanEval dev greedy (41, DEV split). The reference is the same recipe in Q4_K_M with E16's
# per-tensor types. Variants are deleted after measuring (rebuildable from the F16 with scripts/quant_from_f16.py);
# the F16 is deleted at the end. Disk peak ~16 GB + 2 variants.
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
DON=$1; LAM=$2; TAG=$3
F16=checkpoints/p3/${TAG}_f16.gguf
IM=checkpoints/imatrix_e13/orig_mix.gguf
REF=models/experimental/e16_nemotron_lam0.15/model.gguf   # per-tensor types of our Q4_K_M
O=results/p3_quant/$TAG
mkdir -p $O checkpoints/p3
[ -f $F16 ] || python scripts/make_e13_donor.py --donor $DON --lam $LAM --imatrix $IM --name p3q_${TAG}_q4km_ref --keep-f16 $F16 \
  || { echo "F16 build failed"; exit 1; }
# variant name | ftype | extra args for quant_from_f16.py
VARIANTS=(
  "q4km_ref|-|-"
  "q4km_out_q4k|Q4_K_M|--pins-from $REF --override output\\.weight=q4_k"
  "q4km_down_q4k|Q4_K_M|--pins-from $REF --override ffn_down=q4_k --override attn_v=q4_k"
  "q4ks|Q4_K_S|-"
  "q4_0|Q4_0|-"
  "iq4xs|IQ4_XS|-"
  "q5km|Q5_K_M|-"
  "q3km|Q3_K_M|-"
)
for v in "${VARIANTS[@]}"; do
  IFS='|' read -r name ftype extra <<< "$v"
  N=p3q_${TAG}_${name}
  M=models/experimental/$N/model.gguf
  if [ "$name" != "q4km_ref" ] && [ ! -f $M ]; then
    # shellcheck disable=SC2086
    python scripts/quant_from_f16.py --f16 $F16 --name $N --ftype $ftype --imatrix $IM $( [ "$extra" != "-" ] && echo $extra ) \
      || { echo "$N quantize failed"; continue; }
  fi
  echo "== $N $(stat -c %s $M) bytes $(date '+%T')"
  scripts/wait_idle.sh > /dev/null
  GGML_VK_FA_WG_PER_CORE=8 tools/llama.cpp-p3/build/bin/llama-bench -m $M -o jsonl -r 3 -ngl 99 -fa on -ctk q8_0 -ctv q8_0 \
      -p 0 -n 128 -d 0,16384 > $O/bench_$name.jsonl 2> $O/bench_$name.err
  python benchmarks/harness/bench_nll.py --model $M --tag p3q_${TAG}_$name --corpora code_python docs_it ui_zh > /dev/null 2>&1
  QWSE_LLAMA_BIN=local python benchmarks/harness/bench_quality.py --model $M --tag he_p3q_${TAG}_$name \
      --tasks benchmarks/tasks/humaneval_dev.py --n-predict 1024 > /dev/null 2>&1
  [ "$name" != "q4km_ref" ] && rm -rf models/experimental/$N/model.gguf
done
rm -f $F16
echo "b3 $TAG done $(date '+%F %T')"
