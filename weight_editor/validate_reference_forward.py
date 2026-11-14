"""Validate weight_editor.reference_forward against the real runtime (Ollama's llama-server build).

1. llama-server tokenizes a prompt and greedily generates N tokens, returning the top-k probabilities
   at every generated step (n_probs).
2. The numpy reference runs teacher-forced on prompt + generated tokens and computes its own softmax at
   the same positions.
3. Report: top-1 agreement, |p_ref - p_server| on the server's top tokens, NLL of the generated tokens.

llama-server runs with a q8_0 KV cache, flash attention and fp16 GPU math, so small probability
differences are expected; top-1 disagreements must be rare and only on near-ties.

  python weight_editor/validate_reference_forward.py [--n 24]
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "benchmarks" / "harness"))
from common import LlamaServer, chatml  # noqa: E402
from weight_editor.reference_forward import Qwen3Reference  # noqa: E402

MODEL = ROOT / "models" / "working" / "qwen3-8b-uncensored-Q4_K_M.gguf"
PROMPT = chatml("Write a Python function that returns the n-th Fibonacci number iteratively.")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=24)
    ap.add_argument("--model", type=Path, default=MODEL)
    args = ap.parse_args()
    with LlamaServer(args.model, ngl="99", ctx=4096) as srv:
        toks = requests.post(f"{srv.url}/tokenize", json={"content": PROMPT, "parse_special": True}, timeout=30).json()["tokens"]
        d = srv.complete(toks, args.n, ignore_eos=True, n_probs=5)
    steps = d["completion_probabilities"]
    gen = [s["id"] for s in steps]
    seq = np.array(toks + gen)
    ref = Qwen3Reference(args.model)
    t0 = time.time()
    hidden = ref.forward_hidden(seq[:-1])
    lg = ref.logits(hidden[len(toks) - 1:])
    elapsed = time.time() - t0
    lg -= lg.max(-1, keepdims=True)
    p = np.exp(lg)
    p /= p.sum(-1, keepdims=True)
    agree, diffs, nll_ref = 0, [], []
    for i, s in enumerate(steps):
        top_ref = int(p[i].argmax())
        agree += top_ref == s["id"]
        for t in s["top_logprobs"]:
            diffs.append(abs(float(p[i, t["id"]]) - float(np.exp(t["logprob"]))))
        nll_ref.append(-float(np.log(p[i, s["id"]])))
    report = {"prompt_tokens": len(toks), "generated": len(gen), "top1_agreement": agree / len(steps),
              "mean_abs_prob_diff_on_server_top5": float(np.mean(diffs)), "max_abs_prob_diff": float(np.max(diffs)),
              "ref_mean_nll_of_server_greedy_tokens": float(np.mean(nll_ref)),
              "reference_seconds": elapsed, "server_text": d["content"]}
    out = ROOT / "results" / "validation" / "reference_forward.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
