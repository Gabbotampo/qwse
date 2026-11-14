#!/usr/bin/env bash
# Run a tool of the project llama.cpp build (commit 39febd2ad): scripts/llama_tool.sh perplexity -m ... 
# Same commit as Ollama 0.40.14, verified bit-identical outputs (results/validation/local_build_equivalence.json).
set -euo pipefail
unset LD_LIBRARY_PATH
TOOL="$1"; shift
exec "$(cd "$(dirname "$0")/.." && pwd)/tools/llama.cpp/build/bin/llama-$TOOL" "$@"
