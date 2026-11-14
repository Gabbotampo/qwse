"""E2: layer sensitivity map. Drop ONE layer at a time (byte-exact, weight_editor.drop_layers) and measure
KL divergence vs the original on two corpora (code_python, ui_it). Each 35-layer variant is written to
checkpoints/e2_tmp/, measured, then deleted. Resumable: layers with a summary already present are skipped.

  python scripts/run_e2_layer_drop.py [--layers 0 1 2 ...] [--corpora code_python ui_it]
Output: results/e2_layer_drop/summary.json (KLD, top-1, PPL per dropped layer).
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from weight_editor.gguf_writer import GGUFEditor  # noqa: E402

SRC = ROOT / "models/working/qwen3-8b-uncensored-Q4_K_M.gguf"
TMP = ROOT / "checkpoints/e2_tmp/model.gguf"
OUT = ROOT / "results/e2_layer_drop"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--layers", type=int, nargs="*", default=list(range(36)))
    ap.add_argument("--corpora", nargs="*", default=["code_python", "ui_it"])
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    summary_f = OUT / "summary.json"
    summary = json.loads(summary_f.read_text()) if summary_f.exists() else {"corpora": args.corpora, "layers": {}}
    for l in args.layers:
        if str(l) in summary["layers"]:
            continue
        t0 = time.time()
        ed = GGUFEditor(SRC)
        ed.drop_layers([l])
        ed.write(TMP, {"experiment": "E2", "dropped_layer": l})
        tag = f"e2_layer_drop/L{l:02d}"
        p = subprocess.run([sys.executable, str(ROOT / "benchmarks/harness/bench_nll.py"), "--model", str(TMP),
                            "--tag", tag, "--corpora", *args.corpora], capture_output=True, text=True)
        TMP.unlink(missing_ok=True)
        if p.returncode != 0:
            summary["layers"][str(l)] = {"error": p.stderr[-800:]}
        else:
            run = sorted((ROOT / "results" / tag).glob("nll_*/summary.json"))[-1]
            c = json.loads(run.read_text())["corpora"]
            summary["layers"][str(l)] = {k: {"kld": v["kld_mean"]["value"], "top1": v["same_top_p"]["value"],
                                             "ppl": v["mean_ppl_q"]["value"]} for k, v in c.items()}
        summary["layers"][str(l)]["seconds"] = round(time.time() - t0, 1)
        summary_f.write_text(json.dumps(summary, indent=1))
        print(l, summary["layers"][str(l)], flush=True)
    ranked = sorted(((k, sum(x["kld"] for x in v.values() if isinstance(x, dict)) / len(args.corpora))
                     for k, v in summary["layers"].items() if "error" not in v), key=lambda t: t[1])
    summary["ranking_by_mean_kld"] = ranked
    summary_f.write_text(json.dumps(summary, indent=1))
    print("least important layers:", ranked[:10])


if __name__ == "__main__":
    main()
