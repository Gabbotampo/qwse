#!/usr/bin/env bash
# E4: activation statistics per corpus on the ORIGINAL model (measurement only), then analysis.
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
W=models/working/qwen3-8b-uncensored-Q4_K_M.gguf
mkdir -p checkpoints/imatrix logs/imatrix
for f in benchmarks/corpora/nll-v1/*.txt; do
  c=$(basename "$f" .txt)
  [ -f "checkpoints/imatrix/$c.gguf" ] && continue
  scripts/llama_tool.sh imatrix -m "$W" -f "$f" -c 1024 --chunks 8 -ngl 99 -o "checkpoints/imatrix/$c.gguf" \
      > "logs/imatrix/$c.log" 2>&1
  echo "imatrix $c done"
done
python analysis/languages/activation_by_corpus.py
echo "e4 done"
