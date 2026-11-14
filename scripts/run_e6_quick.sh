#!/usr/bin/env bash
# E6 first signal: build e6_prune10 now (CPU), measure KLD on 6 corpora once E5c has freed the GPU.
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
nice -n 10 python scripts/make_e6_prune.py --frac 0.10
until grep -q 'e5c done' logs/e5c.log; do sleep 20; done
python benchmarks/harness/bench_nll.py --model models/experimental/e6_prune10/model.gguf --tag e6_prune10 \
    --corpora code_python code_c code_rust docs_en ui_en ui_it
echo "e6 quick done"
