"""E11 report: per-token KL divergence on the original's thinking traces (nll-think-v1) versus the nll-v1
corpora, for every variant measured. Output: analysis/reasoning/e11_think_kld.json + table on stdout.

  python analysis/reasoning/e11_think_kld_report.py
"""

from __future__ import annotations

import glob
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
CODE = ["code_python", "code_c", "code_cpp", "code_rust", "code_java", "code_ts", "code_bash"]
TEXT = ["docs_en", "docs_it", "ui_en", "ui_it", "ui_zh"]


def latest(tag: str, set_name: str) -> dict | None:
    best = None
    for f in sorted(glob.glob(str(ROOT / "results" / tag / "nll_*" / "summary.json"))):
        d = json.loads(Path(f).read_text())
        if d.get("set") == set_name and not d.get("make_base"):
            best = d
    return best


def kld(d: dict, names: list[str]) -> tuple[float, float]:
    k = [d["corpora"][c]["kld_mean"]["value"] for c in names if c in d["corpora"] and "kld_mean" in d["corpora"][c]]
    t = [d["corpora"][c]["same_top_p"]["value"] for c in names if c in d["corpora"] and "same_top_p" in d["corpora"][c]]
    return (float(np.mean(k)) if k else float("nan"), float(np.mean(t)) if t else float("nan"))


def main() -> None:
    tags = ["e5b_remove_dead_thr0.1", "e5c_e5b_plus_jako_off", "e5_zero_jako_specific", "e6_prune5",
            "e6c_prune5_jako_off", "e6_prune10", "e10a_e6c_gateup_q3k"]
    rows = {}
    print(f"{'variant':26s} {'KLD think':>9s} {'top1':>6s} {'KLD code':>9s} {'KLD text':>9s} {'think/code':>10s} {'max think task'}")
    for tag in tags:
        th = latest(tag, "nll-think-v1")
        v1 = latest(tag, "nll-v1")
        if not th:
            continue
        names = list(th["corpora"])
        kt, tt = kld(th, names)
        kc, _ = kld(v1, CODE) if v1 else (float("nan"), 0)
        kx, _ = kld(v1, TEXT) if v1 else (float("nan"), 0)
        per = {c: th["corpora"][c]["kld_mean"]["value"] for c in names if "kld_mean" in th["corpora"][c]}
        worst = max(per, key=per.get)
        rows[tag] = {"kld_think": kt, "top1_think": tt, "kld_code": kc, "kld_text": kx,
                     "ratio_think_code": kt / kc if kc == kc and kc > 0 else None, "per_task": per}
        r = rows[tag]["ratio_think_code"]
        print(f"{tag:26s} {kt:9.4f} {tt:6.2f} {kc:9.4f} {kx:9.4f} {r if r is None else round(r, 2)!s:>10s} {worst} {per[worst]:.4f}")
    (ROOT / "analysis" / "reasoning" / "e11_think_kld.json").write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
