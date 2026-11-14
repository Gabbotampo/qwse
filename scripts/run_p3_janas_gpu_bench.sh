#!/usr/bin/env bash
# Phase 3: how Janas should use this machine's Renoir iGPU for the Qwen3.6-35B-A3B candidate (2026-11-14).
# Janas already reads prompts on the GPU ("fast prompt") and writes replies on the CPU by default; on pre-RDNA2 AMD
# GPUs RADV splits fma(), so Janas emulates a single-rounding fma in float64 (exact, slower; issue #48, 2026.10.30.1).
# Configurations, agent-like shape (4096-token prompt, 128 generated), 2 rounds each:
#   auto | prompt on CPU only | reply on GPU too | JANAS_GPU_XFMA=0 (driver fma, 1-ulp differences: not exact)
#   scripts/run_p3_janas_gpu_bench.sh <model.jns>
set -uo pipefail
cd "$(dirname "$0")/.."
M=$1
B=~/janas/bin/x86_64-linux/janas-bench
O=results/p3_janas; mkdir -p $O
run() { local name=$1; shift; echo "== $name $(date '+%T')"; "$@" > $O/$name.txt 2>&1; tail -15 $O/$name.txt; }
COMMON=(--prompt 4096 --gen 128 --ctx 32768 --rounds 2 --no-npu)
run auto        $B $M "${COMMON[@]}"
run prompt_cpu  $B $M "${COMMON[@]}" --prompt-on cpu
run reply_gpu   $B $M "${COMMON[@]}" --reply-on gpu
run xfma_off    env JANAS_GPU_XFMA=0 $B $M "${COMMON[@]}"
awk '{print FILENAME": "$0}' /sys/class/drm/card1/device/mem_info_gtt_total > /dev/null 2>&1
echo "janas gpu bench done $(date '+%F %T')"
