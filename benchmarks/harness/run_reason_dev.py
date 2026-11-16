"""reason-dev-v1 runner (v2): the budget-controlled protocol of REASONING_EFFICIENCY_TRANSFER.md §9-§10, written
2026-11-16 before the first model run (the generator, metrics and items are frozen in FROZEN_reason-dev-v1.sha256;
this runner is frozen separately in FROZEN_reason-dev-runner-v1.sha256 before the base baseline).

Per problem (48, DEV split only) and seed (1, 2):
  trace    thinking on, temperature 0.6, top_k 20, top_p 0.95, at most MAX_THINK + MAX_ANSWER = 4352 tokens
  budgets  b in (512, 1024, 2048, 4096). If the trace closed `</think>` within b thinking tokens, its own answer is
           scored ("natural"). Otherwise the thinking is cut after its first b tokens, `\\n</think>\\n\\n` is
           appended and the answer is generated greedily, at most MAX_ANSWER tokens ("cut").
  scored   reason_dev.correct on the answer; a trace without `</think>` is unclosed and wrong at its natural end.
Token counts use reason_metrics.count_tokens' tokenizer (the base model's own GGUF, llama-tokenize, no BOS). The
cut prefix is decoded from those token ids with the GGUF's byte-level vocabulary; the round trip is checked on every
prompt before the run.

Parameters fixed here, not in the frozen protocol text: the answer after a cut is greedy (temperature 0) and uses
the trace's seed; the trace may use up to 4352 tokens so that a trace closing near 4096 still has room to answer.

v2 (2026-11-16 22:20): Janas's raw /v1/completions returns only the text after `</think>`; the reasoning is dropped
(src/server/chat_out.c, text_choice). v1 therefore measured the answer as if it were the thinking, and its run is
invalid. v2 takes the trace from /v1/chat/completions (the model's own chat template, identical to `chatml` with
`<think>\n` opened, reasoning on, max_completion_tokens counting the reasoning), which returns `reasoning_content`
and `content` apart, and rebuilds the trace as `<think>\n{reasoning}\n</think>\n\n{content}`. Closed = an
answer was written or the reply stopped by itself. The cut answers stay raw continuations (/v1/completions) of
`chatml(prompt, think=True) + "<think>\n" + prefix + "\n</think>\n\n"`, whose text is the answer.

Results are written after every attempt (results/<tag>/reason_dev.json) and a rerun resumes. HELD-OUT IS NEVER RUN
BY THIS SCRIPT.

  python benchmarks/harness/run_reason_dev.py --model model.jns --tag NAME [--ctx 32768]
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "benchmarks/harness"))
sys.path.insert(0, str(ROOT / "tools/llama.cpp-p3/gguf-py"))
import reason_metrics as rm  # noqa: E402
from common import LlamaServer, chatml, environment_info, system_snapshot  # noqa: E402

SEEDS = (1, 2)
TRACE = {"temperature": 0.6, "top_k": 20, "top_p": 0.95}


def load(name: str, path: str):
    s = importlib.util.spec_from_file_location(name, ROOT / path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def token_ids(text: str) -> list[int]:
    if not text:
        return []
    with tempfile.NamedTemporaryFile("w", suffix=".txt") as fh:
        fh.write(text)
        fh.flush()
        out = subprocess.run([str(rm.TOKENIZE), "-m", str(rm.VOCAB), "-f", fh.name, "--ids", "--log-disable", "--no-bos"],
                             capture_output=True, text=True, check=True).stdout.strip().splitlines()[-1]
    return json.loads(out)


class Detok:
    """Byte-level BPE decoding with the GGUF's own token strings (GPT-2 byte-to-unicode mapping)."""

    def __init__(self, gguf: Path):
        from gguf import GGUFReader
        f = GGUFReader(gguf, "r").fields["tokenizer.ggml.tokens"]
        self.tokens = [bytes(f.parts[i]).decode("utf-8") for i in f.data]
        bs = list(range(33, 127)) + list(range(161, 173)) + list(range(174, 256))
        cs, n = bs[:], 0
        for b in range(256):
            if b not in bs:
                bs.append(b)
                cs.append(256 + n)
                n += 1
        self.byte = {chr(c): b for b, c in zip(bs, cs)}

    def __call__(self, ids: list[int]) -> str:
        out = bytearray()
        for i in ids:
            t = self.tokens[i]
            out += bytes(self.byte[c] for c in t) if all(c in self.byte for c in t) else t.encode()
        return out.decode("utf-8", errors="ignore")


def chat_trace(srv, prompt: str, seed: int, timeout: int = 3600) -> dict:
    """One thinking trace through Janas's chat route, which keeps the reasoning apart from the answer."""
    import requests
    req = {"model": "qwse", "messages": [{"role": "user", "content": prompt}],
           "max_completion_tokens": rm.MAX_THINK + rm.MAX_ANSWER, "seed": seed, **TRACE,
           "chat_template_kwargs": {"enable_thinking": True}}
    t0 = time.perf_counter()
    r = requests.post(f"{srv.url}/v1/chat/completions", json=req, timeout=timeout)
    r.raise_for_status()
    wall = time.perf_counter() - t0
    d = r.json()
    ch, u = d["choices"][0], d.get("usage", {})
    msg = ch.get("message", {})
    think, answer = msg.get("reasoning_content") or "", msg.get("content") or ""
    closed = bool(answer.strip()) or ch.get("finish_reason") == "stop"
    j = u.get("janas", {})
    out_s = j.get("output_seconds") or max(wall - (j.get("input_seconds") or 0.0), 1e-9)
    n = u.get("completion_tokens", 0)
    return {"content": f"<think>\n{think}" + (f"\n</think>\n\n{answer}" if closed else ""), "think": think,
            "answer": answer, "closed": closed, "finish_reason": ch.get("finish_reason"),
            "timings": {"predicted_n": n, "predicted_ms": out_s * 1000, "predicted_per_second": n / out_s,
                        "prompt_n": u.get("prompt_tokens", 0), "prompt_ms": (j.get("input_seconds") or 0) * 1000,
                        "wall_s": wall}}


def score_attempt(srv, rd, item: dict, seed: int, detok) -> dict:
    head = chatml(item["prompt"], think=True) + "<think>\n"
    d = srv.chat_trace(item["prompt"], seed) if hasattr(srv, "chat_trace") else chat_trace(srv, item["prompt"], seed)
    think, answer, closed = d["think"], d["answer"], d["closed"]
    ids = token_ids(think)
    rec = {"id": item["id"], "area": item["area"], "tier": item["tier"], "seed": seed, "closed": closed,
           "think_tokens": len(ids), "answer_tokens": rm.count_tokens(answer), "natural_correct": closed and
           rd.correct(item, answer), "repetition_8": rm.repetition_rate(ids), "trace": d["content"], "finish_reason": d["finish_reason"],
           "trace_timings": d["timings"], "budgets": {}}
    for b in rm.BUDGETS:
        if closed and len(ids) <= b:
            rec["budgets"][str(b)] = {"source": "natural", "correct": rec["natural_correct"],
                                      "premature": (not rec["natural_correct"]) and len(ids) < 0.1 * b}
            continue
        prefix = detok(ids[:b])
        a = srv.complete(head + prefix + "\n</think>\n\n", rm.MAX_ANSWER, temperature=0.0, seed=seed)
        ok = rd.correct(item, a["content"])
        rec["budgets"][str(b)] = {"source": "cut", "correct": ok, "answer": a["content"],
                                  "premature": False,
                                  "timings": a["timings"]}
    return rec


def summarise(items: list[dict], recs: list[dict]) -> dict:
    by = {(r["id"], r["seed"]): r for r in recs}
    out = {"attempts": len(recs), "problems": len(items), "unclosed": sum(not r["closed"] for r in recs)}
    for b in rm.BUDGETS:
        s = {i["id"]: sum(by[(i["id"], sd)]["budgets"][str(b)]["correct"] for sd in SEEDS if (i["id"], sd) in by)
             for i in items}
        cells = {}
        for i in items:
            c = cells.setdefault(f"{i['area']}/{i['tier']}", [0, 0])
            c[0] += s[i["id"]]
            c[1] += 2
        out[f"acc@{b}"] = {"successes": sum(s.values()), "of": 2 * len(items), "per_problem": s, "cells": cells,
                           "premature": sum(by[k]["budgets"][str(b)]["premature"] for k in by)}
    solved = [r for r in recs if r["natural_correct"]]
    out["median_think_tokens_natural_correct"] = statistics.median(r["think_tokens"] for r in solved) if solved else None
    out["median_think_tokens_all"] = statistics.median(r["think_tokens"] for r in recs) if recs else None
    tps = [r["trace_timings"]["predicted_per_second"] for r in recs if r["trace_timings"].get("predicted_per_second")]
    out["mean_decode_tps"] = statistics.mean(tps) if tps else None
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--ctx", type=int, default=32768)
    a = ap.parse_args()
    rd = load("reason_dev", "benchmarks/tasks/reason_dev.py")
    man = load("reason_dev_manifest", "benchmarks/tasks/reason_dev_manifest.py")
    items = rd.build(rd.DEV_SEED)
    assert rd.items_sha256(items) == man.DEV_ITEMS_SHA256, "DEV items differ from the freeze"
    detok = Detok(rm.VOCAB)
    for it in items:                                     # the cut relies on an exact token round trip
        assert detok(token_ids(it["prompt"])) == it["prompt"], ("round trip", it["id"])
    out_dir = ROOT / "results" / a.tag
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "reason_dev.json"
    state = json.loads(path.read_text()) if path.exists() else {
        "task_set": "reason-dev-v1 (DEV)", "runner": "v2", "items_sha256": man.DEV_ITEMS_SHA256, "model": a.model, "trace": TRACE,
        "seeds": SEEDS, "budgets": rm.BUDGETS, "env": environment_info(), "started": system_snapshot(), "records": []}
    done = {(r["id"], r["seed"]) for r in state["records"]}
    if not a.model.endswith(".jns"):
        raise SystemExit("v2 reads the reasoning through Janas's chat route: a .jns model is required")
    with LlamaServer(Path(a.model), ctx=a.ctx, log_path=out_dir / "server.log") as srv:
        state.setdefault("load_seconds", srv.load_seconds)
        for it in items:
            for sd in SEEDS:
                if (it["id"], sd) in done:
                    continue
                t0 = time.time()
                r = score_attempt(srv, rd, it, sd, detok)
                r["wall_s"] = round(time.time() - t0, 1)
                state["records"].append(r)
                state["summary"] = summarise(items, state["records"])
                path.write_text(json.dumps(state, indent=1, ensure_ascii=False))
                print(f"{it['id']:16s} seed {sd}  think {r['think_tokens']:5d}  closed {r['closed']!s:5s}  "
                      + " ".join(f"{b}:{int(v['correct'])}" for b, v in r["budgets"].items())
                      + f"  {r['wall_s']:.0f}s", flush=True)
    s = state["summary"]
    print(json.dumps({k: (v["successes"] if isinstance(v, dict) and "successes" in v else v)
                      for k, v in s.items()}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
