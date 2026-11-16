#!/usr/bin/env bash
# ctx32k-dev-v2 (approved 2026-11-16): self-check, prompt tokens with the base model's own GGUF tokenizer (identical
# to the official Qwen3.6 tokenizer on these prompts), refusal to run if prompt + 2048 > 32768, then the 3 items
# greedy, thinking off, n_predict 2048, context 32768. Pass: >= 2 of 3 depths.
# Usage: scripts/run_ctx32k_dev_v2.sh <model.gguf|model.jns> <tag>
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
M=$1; TAG=$2
mkdir -p results/$TAG
python3 - "$TAG" <<'PY'
import importlib.util, json, subprocess, sys, tempfile
sys.path.insert(0, "benchmarks/harness")
from bench_quality import score_exec
from common import chatml
s = importlib.util.spec_from_file_location("c", "benchmarks/tasks/ctx32k_dev_v2.py")
m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
assert m.check(score_exec), "self-check failed"
G = "models/candidates/huihui-qwen3.6-35b-a3b-abliterated/Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf"
out = {}
for t in m.TASKS:
    with tempfile.NamedTemporaryFile("w", suffix=".txt") as f:
        f.write(chatml(t["prompt"])); f.flush()
        r = subprocess.run(["tools/llama.cpp/build/bin/llama-tokenize", "-m", G, "-f", f.name, "--ids", "--log-disable",
                            "--no-bos"], capture_output=True, text=True, check=True)
    n = r.stdout.strip().splitlines()[-1].count(",") + 1
    assert n + 2048 <= 32768, (t["id"], n)
    out[t["id"]] = {"tokens_with_template": n, "chars": t["chars"], "needle_position": t["needle_position"], "seed": t["seed"]}
json.dump(out, open(f"results/{sys.argv[1]}/ctx32k_v2_tokens.json", "w"), indent=1)
print(out)
PY
python benchmarks/harness/bench_quality.py --tasks benchmarks/tasks/ctx32k_dev_v2.py --model "$M" --tag "$TAG" \
  --ctx 32768 --n-predict 2048
