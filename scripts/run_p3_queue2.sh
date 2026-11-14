#!/usr/bin/env bash
# Phase 3 queue, part 2 (2026-11-12 13:50). Replaces the rest of run_p3_resume.sh, which skipped two steps that had
# been inserted while it was running (never edit a running bash script: write a new file instead).
# Launch: systemd-run --user --unit=qwse-p3q2 --collect scripts/run_p3_queue2.sh
# 14:00 restart after the llama-perplexity GPU-memory incident (check_fa_split.sh rewritten, memory-safe).
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
M=models/experimental/e16_nemotron_lam0.15/model.gguf
echo "== B2 correctness $(date '+%T')"
scripts/check_fa_split.sh
# adopt the FA patch (value 8) for the speed experiments only if it does not change the outputs beyond noise
ok=$(python3 - <<'PY'
import json
try:
    r = json.load(open("results/p3_speed/b2_correctness/greedy_long.json"))["summary"]["8"]
    good = r["identical_text"] or (r["compared_tokens"] >= 64 and r["top1_agree"] == r["compared_tokens"] and (r["max_abs_dp_top1"] or 0) < 0.02)
except Exception:
    good = False
print(1 if good else 0)
PY
)
echo "FA patch (wg 8) adopted for speed tests: $ok"
if [ "$ok" = 1 ]; then export QWSE_LLAMA_BIN=p3 GGML_VK_FA_WG_PER_CORE=8; fi
echo "== LM Studio + pi check $(date '+%T')"
scripts/check_lmstudio_pi.sh
echo "== B5a n-gram $(date '+%T')"; scripts/run_p3_b5a.sh
echo "== B5b draft 0.6B $(date '+%T')"; scripts/run_p3_b5b.sh
echo "== B5c DFlash $(date '+%T')"; scripts/run_p3_b5c.sh
echo "== B5d 32k $(date '+%T')"; scripts/run_p3_b5d.sh
unset QWSE_LLAMA_BIN GGML_VK_FA_WG_PER_CORE
echo "== R3 B1 rest $(date '+%T')"
O=results/p3_speed/b1_postreboot
mkdir -p $O
scripts/wait_idle.sh
B() { local name=$1; shift; scripts/llama_tool.sh bench -m $M -o jsonl -r 3 "$@" > $O/$name.jsonl 2> $O/$name.err; }
B threads -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 128 -t 1,2,4,8
B ngl -ngl 34,99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 128
B fa -ngl 99 -fa off,on -ctk f16 -ctv f16 -p 0 -n 128 -d 0,4096
for e in GGML_VK_PREFER_HOST_MEMORY GGML_VK_DISABLE_FUSION GGML_VK_FORCE_MMVQ GGML_VK_DISABLE_MMVQ; do
  env $e=1 scripts/llama_tool.sh bench -m $M -o jsonl -r 3 -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 128 > $O/env_$e.jsonl 2> $O/env_$e.err
done
RADV_PERFTEST=nogttspillas scripts/llama_tool.sh bench -m $M -o jsonl -r 3 -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 128 > $O/radv_nogttspillas.jsonl 2> $O/radv_nogttspillas.err
GGML_VK_PERF_LOGGER=1 GGML_VK_PERF_LOGGER_FREQUENCY=64 scripts/llama_tool.sh bench -m $M -o jsonl -r 1 -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 64 > $O/perf_logger_d0.jsonl 2> $O/perf_logger_d0.err
GGML_VK_FA_WG_PER_CORE=16 tools/llama.cpp-p3/build/bin/llama-bench -m $M -o jsonl -r 2 -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 128 -d 0,16384,32000 > results/p3_speed/b2/wg16.jsonl 2> results/p3_speed/b2/wg16.err
echo "== R3b upstream llama.cpp master $(date '+%T')"
U=tools/llama.cpp-up
if [ ! -x $U/build/bin/llama-bench ]; then
  ( cd $U && cmake -B build -DCMAKE_BUILD_TYPE=Release -DGGML_VULKAN=ON -DGGML_NATIVE=ON -DLLAMA_BUILD_TESTS=OFF > /dev/null \
      && cmake --build build -j 8 --target llama-bench llama-server ) > results/p3_speed/upstream_build.log 2>&1 || echo "upstream build failed"
fi
scripts/wait_idle.sh
[ -x $U/build/bin/llama-bench ] && $U/build/bin/llama-bench -m $M -o jsonl -r 2 -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 128 \
    -d 0,4096,16384,32000 > $O/upstream_master.jsonl 2> $O/upstream_master.err
echo "== E17a $(date '+%T')"; scripts/run_p3_e17a.sh
echo "queue2 done $(date '+%F %T')"
