"""Throughput / memory / load-time benchmark.

Runs fixed prompts with ignore_eos so every run generates exactly the same number of tokens.
Each configuration starts a fresh llama-server (Ollama's bundled build) so load time is measured too.

Examples:
  python benchmarks/harness/bench_perf.py --model models/working/qwen3-8b-uncensored-Q4_K_M.gguf \
      --config ngl=auto,ctx=32768 --config ngl=0,ctx=4096 --tag baseline
  python benchmarks/harness/bench_perf.py --ollama qwen3-8b-uncensored-32k --tag baseline
"""

from __future__ import annotations

import argparse
import statistics
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import OLLAMA_URL, ROOT, LlamaServer, chatml, environment_info, ollama_stop_all, system_snapshot, write_json  # noqa: E402

SHORT_PROMPT = chatml("Write a C function that reverses a string in place.")
LONG_FILE = ROOT / "benchmarks" / "prompts" / "perf_long_context.txt"


def long_prompt() -> str:
    return chatml("Summarise what the following code does, then list possible bugs.\n\n" + LONG_FILE.read_text())


CASES = [
    {"name": "short_prompt_gen256", "prompt": SHORT_PROMPT, "n_predict": 256},
    {"name": "long_prompt_gen128", "prompt": None, "n_predict": 128},
]


def parse_config(text: str) -> dict:
    cfg = {"ngl": "auto", "ctx": 32768, "threads": None, "dev": None}
    for part in text.split(","):
        k, v = part.split("=")
        cfg[k] = v if k in ("ngl", "dev") else int(v)
    return cfg


def run_server_config(model: Path, cfg: dict, repeats: int) -> dict:
    extra = ["-t", str(cfg["threads"])] if cfg.get("threads") else []
    if cfg.get("dev"):
        extra += ["--device", cfg["dev"]]
    with LlamaServer(model, ngl=cfg["ngl"], ctx=cfg["ctx"], extra=extra) as srv:
        out = {"config": cfg, "load_seconds": srv.load_seconds, "idle": srv.idle_snapshot,
               "after_load": srv.loaded_snapshot, "memory_after_load": srv.process_memory(), "cases": {}}
        srv.complete(chatml("Hi"), 8)  # warm-up, excluded from results
        for case in CASES:
            prompt = case["prompt"] or long_prompt()
            runs = []
            for _ in range(repeats):
                d = srv.complete(prompt, case["n_predict"], ignore_eos=True)
                t = d["timings"]
                runs.append({"prompt_n": t["prompt_n"], "prompt_tps": t["prompt_per_second"],
                             "gen_n": t["predicted_n"], "gen_tps": t["predicted_per_second"]})
            out["cases"][case["name"]] = {
                "runs": runs,
                "gen_tps_median": statistics.median(r["gen_tps"] for r in runs),
                "prompt_tps_median": statistics.median(r["prompt_tps"] for r in runs),
            }
        out["memory_peak_after_runs"] = srv.process_memory()
        out["log"] = str(srv.log_path.relative_to(ROOT))
        out["log_offload_lines"] = [l.strip() for l in srv.log_path.read_text().splitlines()
                                    if any(s in l for s in ("offload", "buffer size", "KV buffer", "n_threads", "system_info"))]
    return out


def run_ollama(model: str, repeats: int) -> dict:
    ollama_stop_all()
    idle = system_snapshot()
    out = {"ollama_model": model, "idle": idle, "cases": {}}
    t0 = time.perf_counter()
    first = requests.post(f"{OLLAMA_URL}/api/generate", json={
        "model": model, "prompt": chatml("Hi"), "raw": True, "stream": False,
        "options": {"num_predict": 8, "temperature": 0}}, timeout=900).json()
    out["first_request_wall_seconds"] = time.perf_counter() - t0
    out["load_duration_seconds"] = first["load_duration"] / 1e9
    ps = requests.get(f"{OLLAMA_URL}/api/ps", timeout=5).json()
    out["ollama_ps"] = ps
    for case in CASES:
        prompt = case["prompt"] or long_prompt()
        runs = []
        for _ in range(repeats):
            d = requests.post(f"{OLLAMA_URL}/api/generate", json={
                "model": model, "prompt": prompt, "raw": True, "stream": False,
                "options": {"num_predict": case["n_predict"], "temperature": 0, "seed": 42}},
                timeout=1800).json()
            runs.append({"prompt_n": d["prompt_eval_count"],
                         "prompt_tps": d["prompt_eval_count"] / d["prompt_eval_duration"] * 1e9,
                         "gen_n": d["eval_count"], "gen_tps": d["eval_count"] / d["eval_duration"] * 1e9})
        out["cases"][case["name"]] = {
            "runs": runs, "gen_tps_median": statistics.median(r["gen_tps"] for r in runs),
            "prompt_tps_median": statistics.median(r["prompt_tps"] for r in runs)}
    out["after_runs"] = system_snapshot()
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", type=Path)
    ap.add_argument("--config", action="append", default=[])
    ap.add_argument("--ollama")
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--tag", required=True)
    args = ap.parse_args()

    result = {"tag": args.tag, "env": environment_info(), "started": system_snapshot(), "results": []}
    if args.ollama:
        r = run_ollama(args.ollama, args.repeats)
        result["results"].append(r)
        print("ollama", {k: round(v["gen_tps_median"], 2) for k, v in r["cases"].items()}, flush=True)
    for text in args.config:
        cfg = parse_config(text)
        r = run_server_config(args.model, cfg, args.repeats)
        r["model"] = str(args.model)
        result["results"].append(r)
        print(text, "load", round(r["load_seconds"], 1), "s",
              {k: (round(v["gen_tps_median"], 2), round(v["prompt_tps_median"], 1)) for k, v in r["cases"].items()},
              "rss_GiB", round(r["memory_peak_after_runs"]["rss"] / 2**30, 2), flush=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    path = ROOT / "results" / args.tag / f"perf_{stamp}.json"
    write_json(path, result)
    print("saved", path)


if __name__ == "__main__":
    main()
