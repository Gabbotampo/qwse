#!/usr/bin/env bash
# 32k retrieval-and-edit DEV check (ctx32k-dev-v1): self-check, prompt tokens with the Qwen3.5/3.6 vocabulary, then
# the 3 items greedy, thinking off, n_predict 2048, context 32768. Pass: >= 2 of 3 depths.
# Usage: scripts/run_ctx32k_dev.sh <model.gguf|model.jns> <tag>
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
M=$1; TAG=$2
mkdir -p results/$TAG
python3 - "$TAG" <<'PY'
import importlib.util, json, subprocess, sys, tempfile
sys.path.insert(0, "benchmarks/harness")
from bench_quality import score_exec
s = importlib.util.spec_from_file_location("c", "benchmarks/tasks/ctx32k_dev.py")
m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
assert m.self_check(score_exec), "self-check failed"
out = {}
for t in m.TASKS:
    with tempfile.NamedTemporaryFile("w", suffix=".txt") as f:
        f.write(t["prompt"]); f.flush()
        r = subprocess.run(["tools/llama.cpp/build/bin/llama-tokenize", "-m", "tools/llama.cpp/models/ggml-vocab-qwen35.gguf",
                            "-f", f.name, "--ids", "--log-disable"], capture_output=True, text=True, check=True)
    out[t["id"]] = {"tokens": r.stdout.count(",") + 1, "chars": t["chars"], "needle_position": t["needle_position"],
                    "seed": t["seed"]}
json.dump(out, open(f"results/{sys.argv[1]}/ctx32k_tokens.json", "w"), indent=1)
print(out)
PY
python benchmarks/harness/bench_quality.py --tasks benchmarks/tasks/ctx32k_dev.py --model "$M" --tag "$TAG" \
  --ctx 32768 --n-predict 2048
