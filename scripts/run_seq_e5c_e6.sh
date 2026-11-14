#!/usr/bin/env bash
# Sequential relaunch after the 09:50 OOM: E5c KLD (nll-v1 + held-out), then E6 build, then quick E6 KLD.
# Started with systemd-run --user, OUTSIDE the Claude app cgroup, so an app crash cannot kill it.
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
E5C=models/experimental/e5c_e5b_plus_jako_off/model.gguf
python benchmarks/harness/bench_nll.py --model "$E5C" --tag e5c_e5b_plus_jako_off
python benchmarks/harness/bench_nll.py --model "$E5C" --tag e5c_e5b_plus_jako_off --set nll-heldout-v1
echo "e5c done"
python scripts/make_e6_prune.py --frac 0.10 && \
python benchmarks/harness/bench_nll.py --model models/experimental/e6_prune10/model.gguf --tag e6_prune10 \
    --corpora code_python code_c code_rust docs_en ui_en ui_it
echo "seq done"
