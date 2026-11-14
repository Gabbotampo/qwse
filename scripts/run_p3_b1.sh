#!/usr/bin/env bash
# Phase 3 / B1: where does the time per generated token go? All on E16 (lam 0.15), project build
# (tools/llama.cpp, branch qwse-p2 = Ollama 0.40.14 commit + QWSE patches), Vulkan, PC idle.
# Runtime-only measurements: no weights are modified.
#   1. batch cost: pp1..pp16 (cost of verifying k tokens at once = ceiling for speculative decoding)
#   2. tg128 at context depth 0 / 4096 / 16384 with KV f16 / q8_0 / q4_0 (KV traffic share)
#   3. threads 1/2/4/8 and ngl 99 vs Ollama-like 34 (CPU share, host overhead)
#   4. flash attention on/off
#   5. per-op GPU time of one tg run (GGML_VK_PERF_LOGGER)
# Launch: systemd-run --user --unit=qwse-p3b1 --collect scripts/run_p3_b1.sh
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
M=models/experimental/e16_nemotron_lam0.15/model.gguf
O=results/p3_speed/b1
mkdir -p $O
ollama ps 2>/dev/null | awk 'NR>1{print $1}' | xargs -r -n1 ollama stop
scripts/wait_idle.sh | tee $O/idle.txt
B() { local name=$1; shift; echo "== $name: $*"; scripts/llama_tool.sh bench -m $M -o jsonl -r 5 "$@" > $O/$name.jsonl 2> $O/$name.err; tail -n 3 $O/$name.err; }
B batch -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 1,2,3,4,6,8,12,16 -n 0 -ub 512
B depth_q8 -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 128 -d 0,4096,16384
B depth_f16 -ngl 99 -fa on -ctk f16 -ctv f16 -p 0 -n 128 -d 0,4096,16384
B depth_q4 -ngl 99 -fa on -ctk q4_0 -ctv q4_0 -p 0 -n 128 -d 0,4096,16384
B threads -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 128 -t 1,2,4,8
B ngl -ngl 34,99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 128
B fa -ngl 99 -fa off,on -ctk f16 -ctv f16 -p 0 -n 128 -d 0,4096
B poll -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 128 --poll 0,50,100
GGML_VK_PREFER_HOST_MEMORY=1 scripts/llama_tool.sh bench -m $M -o jsonl -r 5 -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 128 > $O/prefer_host.jsonl 2> $O/prefer_host.err
GGML_VK_DISABLE_FUSION=1 scripts/llama_tool.sh bench -m $M -o jsonl -r 5 -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 128 > $O/no_fusion.jsonl 2> $O/no_fusion.err
GGML_VK_FORCE_MMVQ=1 scripts/llama_tool.sh bench -m $M -o jsonl -r 5 -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 128 > $O/force_mmvq.jsonl 2> $O/force_mmvq.err
GGML_VK_PERF_LOGGER=1 GGML_VK_PERF_LOGGER_FREQUENCY=64 scripts/llama_tool.sh bench -m $M -o jsonl -r 1 -ngl 99 -fa on -ctk q8_0 -ctv q8_0 -p 0 -n 64 > $O/perf_logger.jsonl 2> $O/perf_logger.err
# CPU-side memory bandwidth reference (numpy copy of 1 GiB, 8 passes)
python - <<'EOF' > $O/cpu_bandwidth.txt
import numpy as np, time
a = np.ones(2**27, dtype=np.float64); b = np.empty_like(a)
best = 0
for _ in range(8):
    t = time.perf_counter(); np.copyto(b, a); dt = time.perf_counter() - t
    best = max(best, 2 * a.nbytes / dt / 1e9)
print(f"numpy copy (1 thread) read+write GB/s best of 8: {best:.1f}")
EOF
cat $O/cpu_bandwidth.txt
echo "b1 done $(date '+%F %T')"
