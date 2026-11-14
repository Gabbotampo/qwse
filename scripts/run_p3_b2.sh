#!/usr/bin/env bash
# Phase 3 / B2: flash-attention split_k on the 7-CU iGPU (runtime only). Waits for qwse-p3b1.
# 1. builds the patched llama.cpp (branch qwse-p3, GGML_VK_FA_WG_PER_CORE) in tools/llama.cpp-p3/build
#    (separate dir: the main build used by the other queues is untouched)
# 2. tg128 at depth 0 / 4096 / 16384, KV q8_0, for GGML_VK_FA_WG_PER_CORE = 2 (upstream) 4 8 16 32
# 3. then the n-gram speculative benchmark (B5a) with the stock build
# Launch: systemd-run --user --unit=qwse-p3b2 --collect scripts/run_p3_b2.sh
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
while systemctl --user is-active -q qwse-p3b1; do sleep 30; done
L=tools/llama.cpp-p3
O=results/p3_speed/b2
mkdir -p $O
( cd $L && cmake -B build -DCMAKE_BUILD_TYPE=Release -DGGML_VULKAN=ON -DGGML_NATIVE=ON -DLLAMA_BUILD_TESTS=OFF \
    -DLLAMA_CURL=OFF > /dev/null && cmake --build build -j 8 --target llama-bench llama-server llama-perplexity ) > $O/build.log 2>&1 \
  || { echo "build failed, see $O/build.log"; exit 1; }
echo "build ok $(date '+%T')"
M=models/experimental/e16_nemotron_lam0.15/model.gguf
ollama ps 2>/dev/null | awk 'NR>1{print $1}' | xargs -r -n1 ollama stop
scripts/wait_idle.sh
for w in 2 4 8 16 32; do
  echo "== wg_per_core $w"
  GGML_VK_FA_WG_PER_CORE=$w $L/build/bin/llama-bench -m $M -o jsonl -r 3 -ngl 99 -fa on -ctk q8_0 -ctv q8_0 \
     -p 0 -n 128 -d 0,4096,16384 > $O/wg$w.jsonl 2> $O/wg$w.err
  tail -n 2 $O/wg$w.err
done
echo "b2 done $(date '+%F %T')"
exec scripts/run_p3_b5a.sh
