#!/usr/bin/env bash
# Heavy read-only analyses, run sequentially and never together with benchmarks.
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
python weight_editor/validate_reference_forward.py --n 24
python analysis/tensors/tensor_stats.py models/working/qwen3-8b-uncensored-Q4_K_M.gguf
python analysis/tensors/abliteration_probe.py models/working/qwen3-8b-uncensored-Q4_K_M.gguf
echo "analysis done"
