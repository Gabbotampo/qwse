#!/usr/bin/env bash
# A/B overhead of the 3D viewer: the caller toggles the viewer between runs (off/on/off/on).
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
python benchmarks/harness/bench_perf.py --model models/working/qwen3-8b-uncensored-Q4_K_M.gguf --repeats 3 --tag "viz_overhead_$1" --config ngl=99,ctx=32768
