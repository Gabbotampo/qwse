#!/usr/bin/env bash
# Phase 3 / B2 correctness: does GGML_VK_FA_WG_PER_CORE change the model's outputs? (runtime only)
# Memory-safe version (2026-11-12 14:00): the first version ran llama-perplexity at 16k context, whose all-position
# logits buffer (~10 GB) exhausted the shared GPU memory and crashed LM Studio. Now: the standard benchmark server
# config (ctx 32768, KV q8_0, ngl 99), a ~28k-token prompt, 192 greedy tokens with the top-10 probabilities of every
# generated token; values 2 (= upstream) / 8 / 32 compared token by token.
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
O=results/p3_speed/b2_correctness
mkdir -p $O
cat benchmarks/corpora/nll-v1/code_{python,cpp,rust,java,c,ts}.txt > $O/long_code.txt
scripts/wait_idle.sh
QWSE_LLAMA_BIN=p3 python - <<'PY'
import json, math, os, sys
sys.path.insert(0, "benchmarks/harness")
from common import LlamaServer, chatml
src = open("results/p3_speed/b2_correctness/long_code.txt").read()[:90000]
prompt = chatml("Here is a large code base. Summarise its main components, then point out three possible bugs.\n\n" + src)
out = {}
for w in ("2", "8", "32"):
    os.environ["GGML_VK_FA_WG_PER_CORE"] = w
    with LlamaServer("models/experimental/e16_nemotron_lam0.15/model.gguf", ngl="99", ctx=32768) as srv:
        d = srv.complete(prompt, 192, temperature=0.0, seed=42, n_probs=10)
        probs = [{t["token"]: t["prob"] for t in p.get("top_probs", p.get("probs", []))} for p in d.get("completion_probabilities", [])]
        out[w] = {"text": d["content"], "prompt_n": d["timings"]["prompt_n"], "tok_s": d["timings"]["predicted_per_second"],
                  "probs": probs, "memory": srv.process_memory()}
ref = out["2"]
res = {}
for w, r in out.items():
    t = r["text"]
    same = t == ref["text"]
    div = next((i for i, (a, b) in enumerate(zip(ref["text"], t)) if a != b), None)
    # paired comparison on the common prefix (identical context): top-1 agreement and |dp| on the reference top-1
    n = agree = 0
    dps = []
    for a, b in zip(ref["probs"], r["probs"]):
        if not a or not b:
            continue
        ta, tb = max(a, key=a.get), max(b, key=b.get)
        n += 1
        agree += ta == tb
        dps.append(abs(a[ta] - b.get(ta, 0.0)))
        if ta != tb:
            break
    res[w] = {"prompt_tokens": r["prompt_n"], "gen_tok_s": round(r["tok_s"], 3), "identical_text": same,
              "first_diff_char": div, "compared_tokens": n, "top1_agree": agree,
              "max_abs_dp_top1": round(max(dps), 5) if dps else None,
              "mean_abs_dp_top1": round(sum(dps) / len(dps), 6) if dps else None}
    print(f"wg{w}: {res[w]}", flush=True)
json.dump({"summary": res, "raw": {w: {k: v for k, v in r.items() if k != "probs"} for w, r in out.items()}},
          open("results/p3_speed/b2_correctness/greedy_long.json", "w"), indent=1)
PY
