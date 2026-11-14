"""Teacher-forced NLL / KL-divergence on the frozen nll-v1 corpora (llama-perplexity, local build).

  # once, on the reference model: perplexity + saves base logits for every corpus (~17 GB, ~30 min)
  python benchmarks/harness/bench_nll.py --model models/working/X.gguf --tag baseline --make-base
  # any variant: perplexity + KL divergence / top-token agreement against the saved base logits
  python benchmarks/harness/bench_nll.py --model models/experimental/E/model.gguf --tag E [--corpora code_python ui_ja]

Fixed settings: -c 1024 -b 1024 --chunks 8 (8192 tokens per corpus, the second half of each chunk is
scored), -ngl 99, flash attention, default f16 KV cache (no KV quantisation noise in this metric).
KL divergence is the primary pruning metric: it is paired on identical tokens, so it is far more
sensitive than comparing two perplexities.
CAUTION (measured in e0_sanity_selfkld): llama-perplexity stores base logits compressed to 16 bit, so its
"Mean PPL(base)" and "ln(PPL(Q)/PPL(base))" are biased (+2.5 % on code_python for an identical model).
Compare mean_ppl_q with the baseline run's ppl instead, and rely on kld_mean / same_top_p / rms_dp
(identical model: KLD ~ -3e-6, same top 100 %, dp 0).
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, ollama_stop_all, write_json  # noqa: E402

CORPORA_DIR = ROOT / "benchmarks" / "corpora" / "nll-v1"
BASE_DIR = ROOT / "checkpoints" / "kld_base"
TOOL = ROOT / "scripts" / "llama_tool.sh"
ARGS = ["-c", "1024", "-b", "1024", "--chunks", "8", "-ngl", "99", "-fa", "on"]

PATTERNS = {
    "ppl": r"Final estimate: PPL = ([\d.]+) \+/- ([\d.]+)",
    "mean_ppl_q": r"Mean PPL\(Q\)\s*:\s*([\d.]+)\s*±\s*([\d.]+)",
    "mean_ppl_base": r"Mean PPL\(base\)\s*:\s*([\d.]+)\s*±\s*([\d.]+)",
    "ln_ppl_ratio": r"Mean ln\(PPL\(Q\)/PPL\(base\)\)\s*:\s*([-\d.]+)\s*±\s*([\d.]+)",
    "kld_mean": r"Mean\s+KLD:\s*([-\d.]+)\s*±\s*([\d.]+)",
    "kld_p99": r"99\.0%\s+KLD:\s*([-\d.]+)",
    "kld_max": r"Maximum KLD:\s*([-\d.]+)",
    "same_top_p": r"Same top p:\s*([\d.]+)\s*±\s*([\d.]+)",
    "mean_dp": r"Mean\s+Δp:\s*([-\d.]+)\s*±\s*([\d.]+)",
    "rms_dp": r"RMS Δp\s*:\s*([\d.]+)\s*±\s*([\d.]+)",
}


def parse(log: str) -> dict:
    out = {}
    for key, rx in PATTERNS.items():
        m = re.search(rx, log)
        if m:
            vals = [float(g) for g in m.groups()]
            out[key] = vals[0] if len(vals) == 1 else {"value": vals[0], "err": vals[1]}
    return out


def run(model: Path, corpus: str, make_base: bool, log_dir: Path, corpora_dir: Path = CORPORA_DIR,
        base_dir: Path = BASE_DIR, args: list[str] = ARGS) -> dict:
    base = base_dir / f"{corpus}.kld"
    cmd = [str(TOOL), "perplexity", "-m", str(model), "-f", str(corpora_dir / f"{corpus}.txt"), *args]
    if make_base:
        base_dir.mkdir(parents=True, exist_ok=True)
        cmd += ["--kl-divergence-base", str(base)]
    else:
        if not base.exists():
            raise FileNotFoundError(f"missing base logits {base}: run --make-base on the reference model first")
        cmd += ["--kl-divergence-base", str(base), "--kl-divergence"]
    t0 = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True, env={"QWSE": "1", "PATH": "/usr/bin:/bin", "HOME": str(Path.home())})
    log = p.stdout + p.stderr
    (log_dir / f"{corpus}.log").write_text(log)
    if p.returncode != 0:
        raise RuntimeError(f"llama-perplexity failed on {corpus}, see {log_dir / (corpus + '.log')}")
    return {"seconds": round(time.time() - t0, 1), **parse(log)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", type=Path, required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--make-base", action="store_true")
    ap.add_argument("--corpora", nargs="*")
    ap.add_argument("--set", default="nll-v1", help="corpus set under benchmarks/corpora/ (e.g. nll-heldout-v1)")
    args = ap.parse_args()
    corpora_dir = CORPORA_DIR.parent / args.set
    base_dir = BASE_DIR if args.set == "nll-v1" else BASE_DIR / args.set
    manifest = json.loads((corpora_dir / "manifest.json").read_text())
    corpora = args.corpora or list(manifest["corpora"])
    ollama_stop_all()
    stamp = time.strftime("%Y%m%d-%H%M%S")
    out_dir = ROOT / "results" / args.tag / f"nll_{stamp}"
    out_dir.mkdir(parents=True, exist_ok=True)
    set_args = manifest.get("args", ARGS)  # a corpus set may fix its own settings (e.g. nll-think-v1)
    res = {"tag": args.tag, "model": str(args.model), "set": manifest["set"], "settings": set_args,
           "make_base": args.make_base, "corpora": {}}
    for c in corpora:
        r = run(args.model, c, args.make_base, out_dir, corpora_dir, base_dir, set_args)
        res["corpora"][c] = r
        kld = r.get("kld_mean", {}).get("value") if isinstance(r.get("kld_mean"), dict) else None
        top = r.get("same_top_p", {}).get("value") if isinstance(r.get("same_top_p"), dict) else None
        print(f"{c:12s} ppl={r.get('ppl', r.get('mean_ppl_q'))} kld={kld} same_top={top} ({r['seconds']}s)", flush=True)
        write_json(out_dir / "summary.json", res)
    print("saved", out_dir)


if __name__ == "__main__":
    main()
