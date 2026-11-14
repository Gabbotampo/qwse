#!/usr/bin/env bash
# Phase 2 / E12: reflection-vs-execution direction (DEV traces) and runtime screening with control vectors.
# Also: reasoning imatrix of the original on the DEV traces (for thinking-aware pruning, E6r).
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
while systemctl --user is-active --quiet qwse-p2calib; do sleep 30; done
# rebuild with the optional ffn_down bias (no other unit is running now)
env -u LD_LIBRARY_PATH cmake --build tools/llama.cpp/build -j8 --target llama-server llama-perplexity llama-imatrix llama-qwse-hidden > logs/build_p2_e12.log 2>&1 || { echo "build failed"; exit 1; }
W=models/working/qwen3-8b-uncensored-Q4_K_M.gguf
python analysis/reasoning/reflection_direction.py --tag orig > logs/e12_direction.log 2>&1 || { echo "direction failed"; exit 1; }
# reasoning imatrix on the DEV traces (prompt + response, chat tokens parsed)
mkdir -p checkpoints/imatrix_reason
python - <<'PY'
import json, glob
parts = [json.load(open(f)) for f in sorted(glob.glob("checkpoints/calib_think/orig/*.json"))]
open("checkpoints/imatrix_reason/calib_think_orig.txt", "w").write("".join(p["prompt"] + p["response"] + "<|im_end|>\n" for p in parts))
PY
scripts/llama_tool.sh imatrix -m $W -f checkpoints/imatrix_reason/calib_think_orig.txt -c 2048 -ngl 99 -fa on --parse-special \
    -o checkpoints/imatrix_reason/orig.gguf > logs/imatrix_reason.log 2>&1 || echo "imatrix failed"
L=$(python analysis/reasoning/pick_layer.py analysis/reasoning/reflection_direction_orig.json)
echo "steering layer $L"
for a in 0.5 1.0; do
  python analysis/reasoning/make_cvec.py --dir analysis/reasoning/reflection_direction_orig.npy --layers $L --alpha $a \
      --out checkpoints/cvec/refl_l${L}_a${a}.gguf
done
IDS=$(cat benchmarks/tasks/humaneval_dev_screen_ids.txt)
python benchmarks/harness/bench_quality.py --model $W --tag e12_screen_base --tasks benchmarks/tasks/humaneval_dev.py \
    --only $IDS --think --temperature 0.6 --seed 1 --n-predict 4096
for a in 1.0 0.5; do
  python benchmarks/harness/bench_quality.py --model $W --tag e12_screen_l${L}_a${a} --tasks benchmarks/tasks/humaneval_dev.py \
      --only $IDS --think --temperature 0.6 --seed 1 --n-predict 4096 \
      --server-extra "--control-vector-scaled checkpoints/cvec/refl_l${L}_a${a}.gguf:1.0 --control-vector-layer-range $L $L"
done
echo "e12 screen done"
