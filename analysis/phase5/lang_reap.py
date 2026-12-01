"""Phase 5 part B: language-aware expert removal on the part A finalist (docs/phase5/PHASE5_PARTB_PLAN.md).

  python analysis/phase5/lang_reap.py capture GGUF OUTDIR          # calib-lang-v1, full text and halves A/B
  python analysis/phase5/lang_reap.py select CAPDIR LANGDIR KEEP OUT  # candidates (rule a-e) + random control
  python analysis/phase5/lang_reap.py ppl GGUF TAG                  # PPL screen on lang-dev-v1 + nll-v1 it/en/zh/code

Statistics come from routing captures on E18 (part A's capture for the protected corpora, this script's for the
languages). The finalist's keep-list (KEEP: a part A selection json, or "all") restricts the candidates to experts it
still has; E18's routing is used as a proxy for the finalist's (the finalist is E18 minus experts).
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "phase4"))
sys.path.insert(0, str(ROOT / "analysis/phase5"))
from qwse_p4 import moe_capture, reap  # noqa: E402
import reap_e18  # noqa: E402

LANG_DIR = ROOT / "analysis/phase5/corpora/calib-lang-v1"
DEV_DIR = ROOT / "analysis/phase5/corpora/lang-dev-v1"
NLL_DIR = ROOT / "benchmarks/corpora/nll-v1"
CAND = ["ja", "ko", "ar", "he", "hi", "th"]
CONTROL = ["de", "fr", "es", "pt"]
PROTECTED_LANG, PROTECTED_TASK = ["it", "en", "zh"], ["code", "tools"]
MIN_SHARE, PROTECT_RATIO, TOP_GENERALIST, CAP = 0.6, 0.5, 0.10, 32   # rule (a), (b)-(c), (e); per-layer cap 12.5 %
N_EXPERTS = 256


def capture(gguf: Path, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    env = {k: v for k, v in os.environ.items() if k != "LD_LIBRARY_PATH"}
    for lang in CAND + CONTROL:
        for part in ("A", "B"):
            rec_path = out / f"{lang}.{part}.npz"
            if rec_path.exists():
                continue
            parts = []
            for n, ch in enumerate(reap_e18.chunks((LANG_DIR / f"{lang}.{part}.txt").read_text())):
                txt, moe = out / f"_{lang}{part}_{n}.txt", out / f"_{lang}{part}_{n}.moe"
                txt.write_text(ch)
                cmd = [str(moe_capture.TOOL), "-m", str(gguf), "-ngl", "0", "-dev", "none", "--no-repack", "-c", "32768",
                       "-b", "2048", "-ub", "2048", "-t", "8", "-f", str(txt), "-o", str(moe)]
                r = subprocess.run(cmd, env=env, capture_output=True, text=True)
                if r.returncode != 0:
                    raise SystemExit(f"capture failed on {txt.name}: {r.stderr[-800:]}")
                cap = moe_capture.read_capture(moe)
                parts.append(cap); moe.unlink(); txt.unlink()
                print(json.dumps({"lang": lang, "half": part, "chunk": n, "tokens": cap["n_tokens"]}), flush=True)
            layers = sorted(parts[0]["layers"])
            rec = {"meta": json.dumps({"corpus": f"{lang}.{part}", "gguf": str(gguf)})}
            for L in layers:
                for key in ("ids", "w", "norm"):
                    rec[f"layer{L}_{key}"] = np.concatenate([p["layers"][L][key] for p in parts])
            np.savez_compressed(rec_path, **rec)


def _load(path: Path) -> dict:
    z = np.load(path)
    return {k: z[k] for k in z.files}


def rule(per: dict[str, np.ndarray], langs: dict[str, str], kept: np.ndarray) -> tuple[np.ndarray, dict]:
    """per: corpus -> saliency x frequency (one layer). langs: candidate-language corpus names in `per`.
    Returns the experts passing (a)-(c) and (e), ordered by non-priority share, and their shares."""
    names = sorted(per)
    S = np.stack([per[n] for n in names])
    N = S / np.maximum(S.sum(axis=1, keepdims=True), 1e-30)          # each corpus on its own scale
    share = N / np.maximum(N.sum(axis=0, keepdims=True), 1e-30)
    s_np = sum(share[names.index(c)] for c in langs.values())
    ok = s_np >= MIN_SHARE                                              # (a)
    for p in PROTECTED_LANG + PROTECTED_TASK:                            # (b), (c)
        r = N[names.index(p)]
        ok &= r <= PROTECT_RATIO * np.median(r[kept])
    # (e) load-bearing for what is kept: total over the protected corpora (a strong specialist of a candidate language
    # would otherwise look like a generalist)
    total = sum(N[names.index(p)] for p in PROTECTED_LANG + PROTECTED_TASK)
    top = np.argsort(-total[kept])[: int(np.ceil(TOP_GENERALIST * len(kept)))]
    ok[kept[top]] = False                                               # (e)
    mask = np.zeros(len(ok), bool); mask[kept] = True
    ok &= mask
    idx = np.nonzero(ok)[0]
    return idx[np.argsort(-s_np[idx])], {"s_np": s_np}


def select(cap_main: Path, cap_lang: Path, keep: str, out: Path) -> None:
    prot = {n: _load(cap_main / f"{n}.npz") for n in PROTECTED_LANG + PROTECTED_TASK}
    halves = {h: {f"{l}": _load(cap_lang / f"{l}.{h}.npz") for l in CAND + CONTROL} for h in ("A", "B")}
    keep_map = None if keep == "all" else json.loads(Path(keep).read_text())["keep"]
    sc = {h: reap.corpus_scores({**prot, **halves[h]}, N_EXPERTS) for h in ("A", "B")}
    rng = np.random.default_rng(0)
    remove, control, report = {}, {}, {}
    for L in sorted(sc["A"]):
        kept = np.arange(N_EXPERTS) if keep_map is None else np.array(sorted(keep_map[str(L)]))
        langs = {c: c for c in CAND}
        a, _ = rule(sc["A"][L], langs, kept)
        b, info = rule(sc["B"][L], langs, kept)
        stable = [e for e in a if e in set(b.tolist())][:CAP]           # (d) both halves, then the cap
        remove[str(L)] = sorted(int(e) for e in stable)
        pool = np.setdiff1d(kept, np.array(stable, dtype=int))
        control[str(L)] = sorted(int(e) for e in rng.choice(pool, size=len(stable), replace=False)) if stable else []
        report[str(L)] = {"half_A": int(len(a)), "half_B": int(len(b)), "removed": len(stable)}
    for tag, rm in (("lang", remove), ("ctl", control)):
        keep_out = {}
        for L in remove:
            kept = list(range(N_EXPERTS)) if keep_map is None else sorted(keep_map[L])
            keep_out[L] = [e for e in kept if e not in set(rm[L])]
        (out / f"{tag}.json").write_text(json.dumps({"keep": keep_out, "removed": rm, "report": report,
                                                     "rule": {"min_share": MIN_SHARE, "protect_ratio": PROTECT_RATIO,
                                                              "top_generalist": TOP_GENERALIST, "cap": CAP,
                                                              "base_keep": keep}}, indent=0))
    n = [v["removed"] for v in report.values()]
    print(json.dumps({"removed_total": int(sum(n)), "per_layer_min": min(n), "per_layer_max": max(n),
                      "layers_with_removals": int(sum(x > 0 for x in n))}))


def ppl(gguf: Path, tag: str) -> None:
    """PPL on the same tokens for every model compared (paired): lang-dev-v1 (10 languages) and nll-v1 it/en/zh/code."""
    tool = ROOT / "tools/llama.cpp-p3/build/bin/llama-perplexity"
    texts = {l: DEV_DIR / f"{l}.txt" for l in CAND + CONTROL}
    texts.update({"it": NLL_DIR / "docs_it.txt", "en": NLL_DIR / "docs_en.txt", "zh": NLL_DIR / "ui_zh.txt",
                  "code": NLL_DIR / "code_python.txt"})
    env = {k: v for k, v in os.environ.items() if k != "LD_LIBRARY_PATH"}
    res = {}
    for name, f in texts.items():
        if not f.is_file():
            res[name] = None; continue
        r = subprocess.run([str(tool), "-m", str(gguf), "-f", str(f), "-c", "1024", "-b", "1024", "--chunks", "3",
                            "-ngl", "0", "-dev", "none", "--no-repack", "-t", "8"], env=env, capture_output=True, text=True)
        m = re.search(r"Final estimate: PPL = ([\d.]+)", r.stdout + r.stderr)
        res[name] = float(m.group(1)) if m else None
        print(json.dumps({"tag": tag, "corpus": name, "ppl": res[name]}), flush=True)
    out = ROOT / "results/phase5_ppl"; out.mkdir(parents=True, exist_ok=True)
    (out / f"{tag}.json").write_text(json.dumps({"tag": tag, "gguf": str(gguf), "ppl": res}, indent=1))


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "capture":
        capture(Path(sys.argv[2]), Path(sys.argv[3]))
    elif c == "select":
        select(Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4], Path(sys.argv[5]))
    elif c == "ppl":
        ppl(Path(sys.argv[2]), sys.argv[3])
