#!/usr/bin/env bash
# Phase 3 / B5c: DFlash block-diffusion draft (z-lab/Qwen3-8B-DFlash-b16, MIT) for E16. Waits for qwse-p3b5b.
# Conversion with numpy (no torch), then Q4_K_M and Q8_0 of the draft, then the SPEED-DEV speculative benchmark.
# Launch: systemd-run --user --unit=qwse-p3b5c --collect scripts/run_p3_b5c.sh
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=${QWSE_LLAMA_BIN:-local}
while systemctl --user is-active -q qwse-p3b5b; do sleep 30; done
SRC=$QWSE_DATA/QWSE/downloads/z-lab__Qwen3-8B-DFlash-b16
D=models/drafts
O=results/p3_speed/b5c_dflash
mkdir -p $O
[ -f $D/qwen3-8b-dflash-bf16.gguf ] || python scripts/convert_dflash_numpy.py --src $SRC --out $D/qwen3-8b-dflash-bf16.gguf > $O/convert.log 2>&1 || { echo "convert failed"; exit 1; }
for q in Q4_K_M Q8_0; do
  f=$D/qwen3-8b-dflash-$(echo $q | tr A-Z a-z).gguf
  [ -f $f ] || scripts/llama_tool.sh quantize $D/qwen3-8b-dflash-bf16.gguf $f $q > $O/quantize_$q.log 2>&1 || { echo "quantize $q failed"; exit 1; }
done
sha256sum $D/qwen3-8b-dflash-*.gguf | tee $O/sha256.txt
M=models/experimental/e16_nemotron_lam0.15/model.gguf
scripts/wait_idle.sh
X4="-md $D/qwen3-8b-dflash-q4_k_m.gguf -ngld 99 -ctkd q8_0 -ctvd q8_0 --spec-type draft-dflash"
X8="-md $D/qwen3-8b-dflash-q8_0.gguf -ngld 99 -ctkd q8_0 -ctvd q8_0 --spec-type draft-dflash"
python benchmarks/harness/bench_spec.py --model $M --tag p3_speed/b5c_dflash --ctx 8192 \
  --spec none \
  --spec "$X4" \
  --spec "$X4 --spec-draft-n-max 3" \
  --spec "$X4 --spec-draft-n-max 5" \
  --spec "$X4 --spec-draft-n-max 8" \
  --spec "$X8 --spec-draft-n-max 5"
echo "b5c done $(date '+%F %T')"
