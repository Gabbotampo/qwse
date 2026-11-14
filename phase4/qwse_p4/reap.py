"""REAP expert selection (Lasby et al., arXiv:2510.13999) from QWSE routing records, with protected corpora.

Saliency of expert e in layer L on corpus c (REAP): mean over the tokens of c that route to e of g_e(x) * ||f_e(x)||
(gate weight times output norm). Usage frequency enters through the per-corpus aggregation below.

Selection for a pruning ratio r = fraction of experts REMOVED per layer (r = 0.2 keeps 80 %; uniform per layer,
as configs require):
  score_e = max over corpora c of  w_c * S_c(e) * f_c(e)        (f_c = frequency of e on c, w_c = corpus weight)
  i.e. an expert survives if it matters to ANY corpus; protected corpora (Italian, English, Chinese, code,
  reasoning, tools) can additionally pin their top experts: the `protect_top` experts of each protected corpus by
  S_c * f_c are never removed. Rare-but-strong experts are kept because S_c is a mean over routed tokens.
Then the n_keep = round(E * (1 - r)) highest scores are kept.

Analysis only: the output is a keep-list for `qwse_p4.stream`; nothing is modified here.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .router import layer_stats


def corpus_scores(records: dict[str, dict], n_experts: int) -> dict[int, dict[str, np.ndarray]]:
    """records: corpus name -> routing record (one corpus per record, with layer*_norm). Returns
    layer -> corpus -> contribution (REAP saliency x frequency) per expert."""
    out: dict[int, dict[str, np.ndarray]] = {}
    for name, rec in records.items():
        for key in rec:
            if not (key.startswith("layer") and key.endswith("_ids")):
                continue
            L = int(key[len("layer"):-len("_ids")])
            if f"layer{L}_norm" not in rec:
                raise ValueError(f"{name}: layer {L} has no output norms (capture with llama-qwse-moe)")
            st = layer_stats(rec[key], rec[f"layer{L}_w"], n_experts, rec[f"layer{L}_norm"])
            out.setdefault(L, {})[name] = st.reap * st.freq
    return out


def select(scores: dict[int, dict[str, np.ndarray]], ratio: float, protect: list[str] | None = None,
           protect_top: int = 8, weights: dict[str, float] | None = None, min_keep: int | None = None) -> dict:
    if not 0 <= ratio < 1:
        raise ValueError("ratio in [0, 1)")
    protect = protect or []
    keep, report, scores_out = {}, {}, {}
    for L, per in sorted(scores.items()):
        names = sorted(per)
        missing = [p for p in protect if p not in per]
        if missing:
            raise ValueError(f"layer {L}: protected corpora without data {missing}")
        E = len(next(iter(per.values())))
        n_keep = max(int(round(E * (1 - ratio))), min_keep or 0)
        M = np.stack([per[n] * (weights or {}).get(n, 1.0) for n in names])
        M = M / np.maximum(M.sum(axis=1, keepdims=True), 1e-30)   # each corpus on its own scale
        score = M.max(axis=0)
        pinned = set()
        for p in protect:
            pinned |= set(np.argsort(-per[p])[:protect_top].tolist())
        if len(pinned) > n_keep:
            raise ValueError(f"layer {L}: {len(pinned)} pinned experts > {n_keep} kept: lower protect_top")
        order = [e for e in np.argsort(-score).tolist() if e not in pinned]
        chosen = sorted(pinned | set(order[: n_keep - len(pinned)]))
        keep[str(L)] = chosen
        removed = sorted(set(range(E)) - set(chosen))
        report[str(L)] = {"kept": len(chosen), "removed": len(removed), "pinned": sorted(int(e) for e in pinned),
                          "removed_ids": removed,
                          "lost_share": {n: float(M[i, removed].sum()) for i, n in enumerate(names)}}
        scores_out[str(L)] = {"combined": [round(float(x), 8) for x in score],
                              "per_corpus_raw": {n: [round(float(x), 8) for x in per[n]] for n in names}}
    return {"removed_fraction": ratio, "kept_fraction": 1 - ratio, "keep": keep, "report": report,
            "protect": protect, "protect_top": protect_top, "weights": weights or {}, "scores": scores_out,
            "note": "removed_fraction = share of routed experts REMOVED per layer"}


def compare(a: dict, b: dict) -> dict:
    """Overlap of two selections (e.g. Q4_K_M-based vs BF16-based, or before vs after a merge), per layer."""
    out = {}
    for L in sorted(set(a["keep"]) & set(b["keep"]), key=int):
        x, y = set(a["keep"][L]), set(b["keep"][L])
        out[L] = {"jaccard": len(x & y) / len(x | y), "only_a": sorted(x - y), "only_b": sorted(y - x)}
    j = [v["jaccard"] for v in out.values()]
    return {"mean_jaccard": float(np.mean(j)) if j else None, "layers": out}


def stream_spec(selection: dict, target: str, output: str, donor: str | None = None, lam: float = 0.0) -> dict:
    return {"target": target, "donor": donor, "output": output, "keep": selection["keep"],
            "lam_expert": lam, "lam_router": lam if donor else 0.0, "lam_shared": 0.0, "include_mtp": False}


def save(selection: dict, path: Path) -> None:
    Path(path).write_text(json.dumps(selection, indent=1))
