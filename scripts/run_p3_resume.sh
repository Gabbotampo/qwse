#!/usr/bin/env bash
# Phase 3 queue after the reboot of 2026-11-12 ~11:15 (kernel 7.2.15, Ollama 0.40.16). Strictly sequential.
#  R1 A/B original vs E16 (fixed config ngl 99, ctx 32768, KV q8_0, project build) = post-reboot reference
#  R2 B2: patched FA split_k (tools/llama.cpp-p3), GGML_VK_FA_WG_PER_CORE 2/8/32, depth 0/4096/16384/32000
#  R3 rest of B1 (batch cost, threads, ngl, FA on/off, poll, Vulkan env flags, per-op profile)
#  R4 B5a n-gram, R5 B5b draft 0.6B, R6 B5c DFlash, R7 E17a (DeepSeek donor, DEV screening, agent self-test)
# Launch: systemd-run --user --unit=qwse-p3r --collect scripts/run_p3_resume.sh
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
M=models/experimental/e16_nemotron_lam0.15/model.gguf
ORIG=models/working/qwen3-8b-uncensored-Q4_K_M.gguf
ollama ps 2>/dev/null | awk 'NR>1{print $1}' | xargs -r -n1 ollama stop
scripts/wait_idle.sh
echo "== R1 A/B $(date '+%T')"
python benchmarks/harness/bench_perf.py --model $ORIG --repeats 3 --tag p3_perf_postreboot_orig --config ngl=99,ctx=32768
python benchmarks/harness/bench_perf.py --model $M --repeats 3 --tag p3_perf_postreboot_e16 --config ngl=99,ctx=32768

echo "== R2 B2 $(date '+%T')"
L=tools/llama.cpp-p3
O=results/p3_speed/b2
mkdir -p $O
if [ ! -x $L/build/bin/llama-bench ]; then
  ( cd $L && cmake -B build -DCMAKE_BUILD_TYPE=Release -DGGML_VULKAN=ON -DGGML_NATIVE=ON -DLLAMA_BUILD_TESTS=OFF > /dev/null \
      && cmake --build build -j 8 --target llama-bench llama-server llama-perplexity llama-cli ) > $O/build.log 2>&1 \
    || { echo "build failed, see $O/build.log"; exit 1; }
fi
scripts/wait_idle.sh
# stock build, same settings: the patched build at the default (2) must match it
scripts/llama_tool.sh bench -m $M -o jsonl -r 2 -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 128 -d 0,16384 > $O/stock.jsonl 2> $O/stock.err
for w in 2 8 32; do
  echo "   wg_per_core $w $(date '+%T')"
  GGML_VK_FA_WG_PER_CORE=$w $L/build/bin/llama-bench -m $M -o jsonl -r 2 -ngl 99 -fa on -ctk q8_0 -ctv q8_0 \
     -p 0 -n 128 -d 0,4096,16384,32000 > $O/wg$w.jsonl 2> $O/wg$w.err
done

echo "== B2 correctness $(date '+%T')"
scripts/check_fa_split.sh
echo "== LM Studio migration check $(date '+%T')"
scripts/check_lmstudio_pi.sh
echo "== R3 B1 rest $(date '+%T')"
O=results/p3_speed/b1_postreboot
mkdir -p $O
B() { local name=$1; shift; scripts/llama_tool.sh bench -m $M -o jsonl -r 3 "$@" > $O/$name.jsonl 2> $O/$name.err; }
B batch -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 1,2,3,4,5,6,8,12,16 -n 0
B threads -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 128 -t 1,2,4,8
B ngl -ngl 34,99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 128
B fa -ngl 99 -fa off,on -ctk f16 -ctv f16 -p 0 -n 128 -d 0,4096
B poll -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 128 --poll 0,50,100
for e in GGML_VK_PREFER_HOST_MEMORY GGML_VK_DISABLE_FUSION GGML_VK_FORCE_MMVQ GGML_VK_DISABLE_MMVQ; do
  env $e=1 scripts/llama_tool.sh bench -m $M -o jsonl -r 3 -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 128 > $O/env_$e.jsonl 2> $O/env_$e.err
done
GGML_VK_PERF_LOGGER=1 GGML_VK_PERF_LOGGER_FREQUENCY=64 scripts/llama_tool.sh bench -m $M -o jsonl -r 1 -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 64 -d 0 > $O/perf_logger_d0.jsonl 2> $O/perf_logger_d0.err
GGML_VK_PERF_LOGGER=1 GGML_VK_PERF_LOGGER_FREQUENCY=64 scripts/llama_tool.sh bench -m $M -o jsonl -r 1 -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 64 -d 16384 > $O/perf_logger_d16k.jsonl 2> $O/perf_logger_d16k.err

# web research 2026-11-12: RADV_PERFTEST=nogttspillas (reported fix for RADV + llama.cpp)
for e in nogttspillas; do
  RADV_PERFTEST=$e scripts/llama_tool.sh bench -m $M -o jsonl -r 3 -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 128 -d 0,16384 > $O/radv_$e.jsonl 2> $O/radv_$e.err
done
echo "== R3b upstream llama.cpp master $(date '+%T')"
U=tools/llama.cpp-up
if [ ! -x $U/build/bin/llama-bench ]; then
  ( cd $U && cmake -B build -DCMAKE_BUILD_TYPE=Release -DGGML_VULKAN=ON -DGGML_NATIVE=ON -DLLAMA_BUILD_TESTS=OFF > /dev/null \
      && cmake --build build -j 8 --target llama-bench llama-server ) > results/p3_speed/upstream_build.log 2>&1 || echo "upstream build failed"
fi
scripts/wait_idle.sh
[ -x $U/build/bin/llama-bench ] && $U/build/bin/llama-bench -m $M -o jsonl -r 2 -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 128 \
    -d 0,4096,16384,32000 > $O/upstream_master.jsonl 2> $O/upstream_master.err
echo "== R4..R7 $(date '+%T')"
scripts/run_p3_b5a.sh
scripts/run_p3_b5b.sh
scripts/run_p3_b5c.sh
scripts/run_p3_b5d.sh
scripts/run_p3_e17a.sh
echo "resume queue done $(date '+%F %T')"
