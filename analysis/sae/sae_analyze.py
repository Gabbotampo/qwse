"""Phase 3 / C: analysis of the SAE codes produced by sae_pipeline.py collect (CPU only).

  python analysis/sae/sae_analyze.py --tags orig e16 [--layers 12 20 28]

Per layer:
  1. reconstruction quality per model (FVU) on the same tokens: does the Base-trained SAE fit our models?
  2. region-selective features, on the reference model (first tag): for each region (think / code / prose of the
     answer) the features with the highest activation frequency ratio against the other regions (min support), each
     with several example contexts (decoded tokens around the top activations, from DIFFERENT texts) so that the
     meaning is not read from a single activation;
  3. paired comparison reference vs other model on identical tokens: features whose mean activation changes most
     (absolute and relative), Jaccard overlap of the active sets per token, by region.
Output: analysis/sae/report_<tags>.json and .md. Meanings are hypotheses until tested causally (steering / ablation).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "checkpoints" / "sae"
REG = {0: "prompt", 1: "think", 2: "code", 3: "prose"}
D_SAE = 65536


def load(tag: str, layer: int):
    t = np.load(OUT / tag / "tokens.npz")
    c = np.load(OUT / tag / f"codes_l{layer}.npz")
    return t, c


def dense_stats(idx: np.ndarray, val: np.ndarray, mask: np.ndarray):
    """Per feature: activation count and summed activation over the selected tokens."""
    ii = idx[mask].ravel()
    vv = val[mask].astype(np.float32).ravel()
    cnt = np.bincount(ii, minlength=D_SAE).astype(np.float64)
    tot = np.bincount(ii, weights=vv, minlength=D_SAE)
    return cnt, tot


def examples(feature: int, idx, val, tokens, text_idx, vocab, n=5, width=6):
    hits = np.argwhere(idx == feature)
    if len(hits) == 0:
        return []
    acts = val[hits[:, 0], hits[:, 1]].astype(np.float32)
    order = np.argsort(-acts)
    out, seen = [], set()
    for o in order:
        p = int(hits[o, 0])
        if int(text_idx[p]) in seen:
            continue
        seen.add(int(text_idx[p]))
        a, b = max(0, p - width), min(len(tokens), p + 3)
        ctx = "".join(vocab[int(x)] for x in tokens[a:p]) + "[[" + vocab[int(tokens[p])] + "]]" + "".join(vocab[int(x)] for x in tokens[p + 1:b])
        out.append({"act": round(float(acts[o]), 2), "text": int(text_idx[p]), "ctx": ctx.replace("\n", "\\n")})
        if len(out) >= n:
            break
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tags", nargs="+", required=True)
    ap.add_argument("--layers", nargs="+", type=int, default=[12, 20, 28])
    ap.add_argument("--top", type=int, default=15)
    ap.add_argument("--min-count", type=int, default=30)
    args = ap.parse_args()
    sys.path.insert(0, str(ROOT / "tools/llama.cpp/gguf-py"))
    from gguf import GGUFReader
    vocab = [(p if isinstance(p, str) else bytes(p).decode("utf-8", "replace")).replace("Ġ", " ").replace("Ċ", "\n")
             for p in GGUFReader(ROOT / "models/working/qwen3-8b-uncensored-Q4_K_M.gguf", "r").fields["tokenizer.ggml.tokens"].contents()]
    ref = args.tags[0]
    report = {"tags": args.tags, "layers": {}}
    md = [f"# SAE report ({', '.join(args.tags)})\n"]
    for L in args.layers:
        t0, c0 = load(ref, L)
        lab, tok, tix = t0["labels"], t0["tokens"], t0["text_idx"]
        rep = {"fvu": {}}
        for tag in args.tags:
            _, c = load(tag, L)
            rep["fvu"][tag] = round(float(c["err2"].sum() / c["var2"].sum()), 4)
        # 2. region-selective features on the reference model
        idx, val = c0["idx"], c0["val"]
        sel = {}
        stats = {r: dense_stats(idx, val, lab == r) for r in (1, 2, 3)}
        ntok = {r: int((lab == r).sum()) for r in (1, 2, 3)}
        for r in (1, 2, 3):
            cnt = stats[r][0]
            other = sum(stats[q][0] for q in (1, 2, 3) if q != r)
            n_other = sum(ntok[q] for q in (1, 2, 3) if q != r)
            f_in = cnt / max(1, ntok[r])
            f_out = (other + 1) / max(1, n_other)
            score = np.where(cnt >= args.min_count, f_in / f_out, 0)
            top = np.argsort(-score)[:args.top]
            sel[REG[r]] = [{"feature": int(f), "freq_in": round(float(f_in[f]), 4), "ratio": round(float(score[f]), 2),
                            "examples": examples(int(f), idx, val, tok, tix, vocab)} for f in top]
        rep["selective"] = sel
        rep["tokens_per_region"] = {REG[r]: ntok[r] for r in ntok}
        # 3. paired comparison
        comp = {}
        for tag in args.tags[1:]:
            _, c1 = load(tag, L)
            if len(c1["idx"]) != len(idx):
                comp[tag] = "token count differs: not paired"
                continue
            jac = []
            for r in (1, 2, 3):
                m = np.where(lab == r)[0][:20000]
                a, b = idx[m], c1["idx"][m]
                inter = np.array([len(np.intersect1d(x, y, assume_unique=True)) for x, y in zip(a, b)])
                jac.append((REG[r], round(float((inter / (2 * 50 - inter)).mean()), 4)))
            _, tot0 = dense_stats(idx, val, lab > 0)
            _, tot1 = dense_stats(c1["idx"], c1["val"], lab > 0)
            n = max(1, int((lab > 0).sum()))
            m0, m1 = tot0 / n, tot1 / n
            d = m1 - m0
            up = np.argsort(-d)[:args.top]
            down = np.argsort(d)[:args.top]
            comp[tag] = {"jaccard_by_region": jac,
                         "increased": [{"feature": int(f), "mean_ref": round(float(m0[f]), 4), "mean_other": round(float(m1[f]), 4),
                                        "examples": examples(int(f), c1["idx"], c1["val"], tok, tix, vocab, n=3)} for f in up],
                         "decreased": [{"feature": int(f), "mean_ref": round(float(m0[f]), 4), "mean_other": round(float(m1[f]), 4),
                                        "examples": examples(int(f), idx, val, tok, tix, vocab, n=3)} for f in down]}
        rep["paired"] = comp
        report["layers"][L] = rep
        md.append(f"## Layer {L}\nFVU: {rep['fvu']} · tokens: {rep['tokens_per_region']}\n")
        for region, feats in sel.items():
            md.append(f"### {region}: most selective features (hypotheses)\n")
            for f in feats[:8]:
                ex = " | ".join(e["ctx"][:70] for e in f["examples"][:3])
                md.append(f"- f{f['feature']} freq {f['freq_in']} ×{f['ratio']}: {ex}")
            md.append("")
        for tag, cc in comp.items():
            if isinstance(cc, str):
                md.append(f"{tag}: {cc}\n")
                continue
            md.append(f"### {ref} → {tag}: Jaccard {cc['jaccard_by_region']}\n")
            for kind in ("increased", "decreased"):
                md.append(f"**{kind}**: " + ", ".join(f"f{f['feature']} ({f['mean_ref']}→{f['mean_other']})" for f in cc[kind][:10]))
            md.append("")
    name = "_".join(args.tags)
    (ROOT / f"analysis/sae/report_{name}.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
    (ROOT / f"analysis/sae/report_{name}.md").write_text("\n".join(md))
    print("\n".join(md[:60]))


if __name__ == "__main__":
    main()
