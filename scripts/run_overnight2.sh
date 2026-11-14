#!/usr/bin/env bash
# Overnight chain part 2 (after run_overnight.sh): E2 layer sensitivity, then E5 language ablation + control.
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
until grep -q 'overnight done' logs/overnight.log; do sleep 30; done
python scripts/run_e2_layer_drop.py
if [ -f analysis/languages/ja_ko_specific_mask.npy ]; then
  python scripts/make_e5_lang_ablation.py
  python benchmarks/harness/bench_nll.py --model models/experimental/e5_zero_jako_specific/model.gguf --tag e5_zero_jako_specific
  python scripts/make_e5_lang_ablation.py --random-control 0
  python benchmarks/harness/bench_nll.py --model models/experimental/e5_zero_jako_specific_random0/model.gguf --tag e5_zero_jako_specific_random0
  rm -f models/experimental/e5_zero_jako_specific_random0/model.gguf
fi
python tools/viz/export_viz_data.py
echo "overnight2 done"
