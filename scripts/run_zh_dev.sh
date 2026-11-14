#!/usr/bin/env bash
# Chinese DEV sets (zh-dev-v1, Phase 4 decision 3): tests (a)-(c) greedy without thinking, test (d) greedy with
# thinking. DEV only. Usage: scripts/run_zh_dev.sh <model.gguf|model.jns> <tag>
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
M=$1; TAG=$2
T=benchmarks/tasks/zh_dev.py
ids() { python3 -c "
import importlib.util; s=importlib.util.spec_from_file_location('z','$T'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
print(' '.join(t['id'] for t in m.TASKS if (t['subset']=='zh_reason')==($1)))"; }
python benchmarks/harness/bench_quality.py --tasks $T --self-test
python benchmarks/harness/bench_quality.py --tasks $T --model "$M" --tag "$TAG" --only $(ids False)
python benchmarks/harness/bench_quality.py --tasks $T --model "$M" --tag "$TAG" --think --n-predict 3072 --only $(ids True)
