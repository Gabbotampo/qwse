#!/usr/bin/env bash
# Full repeatable baseline for one GGUF. Usage: scripts/run_baseline.sh <model.gguf> <tag> [ollama_model]
# Order matters: performance runs first, alone, so nothing else competes for memory bandwidth.
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
MODEL="$1"; TAG="$2"; OLLAMA_MODEL="${3:-}"
mkdir -p "results/$TAG"
sha256sum "$MODEL" > "results/$TAG/model_sha256.txt"
python benchmarks/harness/bench_quality.py --self-test > "results/$TAG/self_test.txt"
if [ -n "$OLLAMA_MODEL" ]; then
    python benchmarks/harness/bench_perf.py --ollama "$OLLAMA_MODEL" --repeats 3 --tag "$TAG"
fi
# Pinned reference config (used for every weight variant) + Ollama-like auto offload + CPU only.
python benchmarks/harness/bench_perf.py --model "$MODEL" --repeats 3 --tag "$TAG" \
    --config ngl=99,ctx=32768 --config ngl=auto,ctx=32768 --config ngl=0,ctx=4096,dev=none,threads=8
python benchmarks/harness/bench_quality.py --model "$MODEL" --tag "$TAG"
python benchmarks/harness/bench_lang.py --model "$MODEL" --tag "$TAG"
echo "baseline $TAG done"
