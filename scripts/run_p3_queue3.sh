#!/usr/bin/env bash
# Phase 3 queue, part 3 (prepared 2026-11-12 ~17:40): combined speculative configs, LM Studio API re-check, the
# remaining runtime measurements, upstream build, E17a. Replaces the tail of run_p3_queue2.sh (stopped at R3).
# Order (2026-11-13): B5e combos, B5d 32k, LM Studio API check, agent-v1 seed 1 (E16, original), E17a, then the
# remaining runtime measurements and the upstream build.
# Launch: systemd-run --user --unit=qwse-p3q3 --collect scripts/run_p3_queue3.sh
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
M=models/experimental/e16_nemotron_lam0.15/model.gguf
D6=models/drafts/qwen3-0.6b-q8_0.gguf
DF=models/drafts/qwen3-8b-dflash-q4_k_m.gguf
export QWSE_LLAMA_BIN=p3 GGML_VK_FA_WG_PER_CORE=8
echo "== B5e combined speculative (8k) $(date '+%T')"
scripts/wait_idle.sh
EXTRA=""
[ -f "$DF" ] && EXTRA="$DF"
python benchmarks/harness/bench_spec.py --model $M --tag p3_speed/b5e_combo --ctx 8192 \
  --spec none \
  --spec "--spec-type ngram-simple" \
  --spec "-md $D6 -ngld 99 -ctkd q8_0 -ctvd q8_0 --spec-type draft-simple --spec-draft-n-max 2" \
  --spec "-md $D6 -ngld 99 -ctkd q8_0 -ctvd q8_0 --spec-type ngram-simple,draft-simple --spec-draft-n-max 2" \
  --spec "-md $D6 -ngld 99 -ctkd q8_0 -ctvd q8_0 --spec-type ngram-mod,draft-simple --spec-draft-n-max 2"
echo "== B5d 32k $(date '+%T')"; scripts/run_p3_b5d.sh
unset QWSE_LLAMA_BIN GGML_VK_FA_WG_PER_CORE
echo "== LM Studio API re-check $(date '+%T')"
scripts/check_lmstudio_api_only.sh
echo "== F agent-v1 seed 1: E16 vs original $(date '+%T')"
# same runtime for both models: project p3 build + FA patch (verified identical greedy text), no speculation
export QWSE_LLAMA_BIN=p3 GGML_VK_FA_WG_PER_CORE=8
scripts/wait_idle.sh
python benchmarks/agent/harness.py --model $M --tag agent_e16 --seed 1
python benchmarks/agent/harness.py --model models/working/qwen3-8b-uncensored-Q4_K_M.gguf --tag agent_orig --seed 1
unset QWSE_LLAMA_BIN GGML_VK_FA_WG_PER_CORE
echo "== E17a $(date '+%T')"; scripts/run_p3_e17a.sh
echo "== R3 B1 rest $(date '+%T')"
O=results/p3_speed/b1_postreboot
mkdir -p $O
scripts/wait_idle.sh
B() { local name=$1; shift; scripts/llama_tool.sh bench -m $M -o jsonl -r 3 "$@" > $O/$name.jsonl 2> $O/$name.err; }
B threads -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 128 -t 1,2,4,8
B ngl -ngl 34,99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 128
for e in GGML_VK_PREFER_HOST_MEMORY GGML_VK_DISABLE_FUSION GGML_VK_FORCE_MMVQ GGML_VK_DISABLE_MMVQ; do
  env $e=1 scripts/llama_tool.sh bench -m $M -o jsonl -r 3 -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 128 > $O/env_$e.jsonl 2> $O/env_$e.err
done
RADV_PERFTEST=nogttspillas scripts/llama_tool.sh bench -m $M -o jsonl -r 3 -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 128 > $O/radv_nogttspillas.jsonl 2> $O/radv_nogttspillas.err
GGML_VK_FA_WG_PER_CORE=16 tools/llama.cpp-p3/build/bin/llama-bench -m $M -o jsonl -r 2 -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 128 -d 0,16384,32000 > results/p3_speed/b2/wg16.jsonl 2> results/p3_speed/b2/wg16.err
GGML_VK_FA_WG_PER_CORE=2 tools/llama.cpp-p3/build/bin/llama-bench -m $M -o jsonl -r 3 -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 128 -d 0 > results/p3_speed/b2/wg2_d0_rerun.jsonl 2> /dev/null
echo "== R3b upstream llama.cpp master $(date '+%T')"
U=tools/llama.cpp-up
if [ ! -x $U/build/bin/llama-bench ]; then
  ( cd $U && cmake -B build -DCMAKE_BUILD_TYPE=Release -DGGML_VULKAN=ON -DGGML_NATIVE=ON -DLLAMA_BUILD_TESTS=OFF > /dev/null \
      && cmake --build build -j 8 --target llama-bench llama-server ) > results/p3_speed/upstream_build.log 2>&1 || echo "upstream build failed"
fi
scripts/wait_idle.sh
[ -x $U/build/bin/llama-bench ] && $U/build/bin/llama-bench -m $M -o jsonl -r 2 -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 128 \
    -d 0,4096,16384,32000 > $O/upstream_master.jsonl 2> $O/upstream_master.err
echo "queue3 done $(date '+%F %T')"
