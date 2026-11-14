"""Phase 3 / B5: speculative decoding benchmark (runtime only, weights untouched).

Fixed SPEED-DEV workload (no coding-v1/v2 or HumanEval held-out prompts, so tuning the runtime on it does not
touch the test sets):
  edit    2 x "apply a small change to this 171-line file and print the whole file" (copy-heavy, like an agent's
          write_file), no thinking, 1024 tokens
  fresh   3 x HumanEval DEV prompts, no thinking, 384 tokens
  think   2 x calib-think DEV prompts, thinking on, 768 tokens
  explain 1 x summary of the same file, no thinking, 256 tokens
Greedy decoding: speculative decoding must give the SAME text as the baseline (lossless check, recorded).
Reports per workload: generated tokens, generation time, tok/s, drafted / accepted tokens.

  QWSE_LLAMA_BIN=local python benchmarks/harness/bench_spec.py --model M --tag t --spec "none" \
      --spec "--spec-type ngram-simple" --spec "--spec-type ngram-mod --spec-ngram-mod-n-max 3"
"""
from __future__ import annotations

import argparse
import re
import shlex
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tasks"))
from common import ROOT, LlamaServer, chatml, environment_info, write_json  # noqa: E402

SRC = (ROOT / "benchmarks/prompts/perf_long_context.txt").read_text()


def workload() -> list[dict]:
    import calib_think_prompts as ct
    import humaneval_common as he
    dev = he.build("dev")
    w = []
    for i, change in enumerate([
            "Rename the method `_split_chunks` to `_split_into_chunks` everywhere (definition and all calls).",
            "Add a module-level constant `DEFAULT_WIDTH = 70` and use it as the default of every `width` parameter."]):
        w.append({"name": f"edit{i}", "kind": "edit", "n": 1024, "prompt": chatml(
            f"{change} Print the complete updated file in one ```python block, with no other text.\n\n```python\n{SRC}\n```")})
    for t in dev[:3]:
        w.append({"name": t["id"], "kind": "fresh", "n": 384, "prompt": chatml(t["prompt"])})
    for pid, text in ct.PROMPTS[:2]:
        w.append({"name": pid, "kind": "think", "n": 768, "prompt": chatml(text, think=True)})
    w.append({"name": "explain", "kind": "explain", "n": 256,
              "prompt": chatml("Summarise what the following code does, then list possible bugs.\n\n" + SRC)})
    return w


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", type=Path, required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--spec", action="append", required=True, help="extra llama-server args; 'none' = no speculation")
    ap.add_argument("--ctx", type=int, default=32768)
    ap.add_argument("--temperature", type=float, default=0.0)
    args = ap.parse_args()
    out_dir = ROOT / "results" / args.tag
    W = workload()
    ref_text: dict[str, str] = {}
    summary = {"model": str(args.model), "env": environment_info(), "temperature": args.temperature, "configs": []}
    for spec in args.spec:
        extra = [] if spec == "none" else shlex.split(spec)
        try:
            cfg = run_config(args, spec, extra, W, ref_text)
        except Exception as exc:  # noqa: BLE001 - e.g. the draft does not fit in the GTT: record and go on
            cfg = {"spec": spec, "error": f"{type(exc).__name__}: {exc}"}
            print("==", spec, "FAILED", cfg["error"], flush=True)
        summary["configs"].append(cfg)
        write_json(out_dir / "summary.json", summary)


def run_config(args, spec, extra, W, ref_text) -> dict:
    if True:
        with LlamaServer(args.model, ngl="99", ctx=args.ctx, extra=extra) as srv:
            srv.complete(chatml("Hi"), 8)
            log_off = srv.log_path.stat().st_size
            rows = []
            for job in W:
                t0 = time.perf_counter()
                d = srv.complete(job["prompt"], job["n"], temperature=args.temperature, seed=42)
                wall = time.perf_counter() - t0
                tm = d.get("timings", {})
                text = d.get("content", "")
                # speculative stats printed by llama-server when the slot is released
                with open(srv.log_path, errors="replace") as fh:
                    fh.seek(log_off)
                    new = fh.read()
                log_off += len(new.encode())
                acc = re.findall(r"draft acceptance = ([\d.]+) \(\s*(\d+) accepted /\s*(\d+) generated\), mean len =\s*([\d.]+)", new)
                spc = re.findall(r"statistics .*", new)
                same = None
                if spec == args.spec[0]:
                    ref_text[job["name"]] = text
                elif job["name"] in ref_text:
                    same = text == ref_text[job["name"]]
                ref = ref_text.get(job["name"], text)
                first_diff = next((i for i, (a, b) in enumerate(zip(ref, text)) if a != b), None)
                rows.append({"name": job["name"], "kind": job["kind"], "n_gen": tm.get("predicted_n"),
                             "gen_ms": tm.get("predicted_ms"), "tok_s": tm.get("predicted_per_second"),
                             "prompt_n": tm.get("prompt_n"), "prompt_ms": tm.get("prompt_ms"), "wall_s": round(wall, 2),
                             "draft_n": tm.get("draft_n"), "draft_accepted": tm.get("draft_n_accepted"),
                             "same_as_first_config": same, "first_diff_char": first_diff, "chars": len(text),
                             "text": text,
                             "server_acceptance": acc[-1] if acc else None, "server_spec_stats": spc[-1] if spc else None})
                print(spec, job["name"], rows[-1]["n_gen"], round(rows[-1]["tok_s"] or 0, 2), rows[-1]["draft_n"],
                      rows[-1]["draft_accepted"], same, flush=True)
            mem = srv.process_memory()
        kinds = {}
        for k in sorted({r["kind"] for r in rows}):
            rs = [r for r in rows if r["kind"] == k]
            n = sum(r["n_gen"] or 0 for r in rs)
            ms = sum(r["gen_ms"] or 0 for r in rs)
            kinds[k] = {"tokens": n, "gen_s": round(ms / 1000, 1), "tok_s": round(n / ms * 1000, 3) if ms else None,
                        "drafted": sum(r["draft_n"] or 0 for r in rs), "accepted": sum(r["draft_accepted"] or 0 for r in rs)}
        n = sum(r["n_gen"] or 0 for r in rows)
        ms = sum(r["gen_ms"] or 0 for r in rows)
        cfg = {"spec": spec, "rows": rows, "by_kind": kinds, "total_tokens": n, "total_gen_s": round(ms / 1000, 1),
               "tok_s": round(n / ms * 1000, 3), "median_row_tok_s": statistics.median(r["tok_s"] or 0 for r in rows),
               "lossless": all(r["same_as_first_config"] in (None, True) for r in rows), "memory": mem}
        print("==", spec, cfg["tok_s"], kinds, "lossless", cfg["lossless"], flush=True)
        return cfg


if __name__ == "__main__":
    main()
