"""F2 metrics on one logical expert matrix (gate, up or down) of five models, plus aggregation.

Everything works on raw BF16 bytes held in memory; dot products and norms are accumulated in float64 over chunks, so a
1M-element matrix never needs more than a few float64 chunks at a time. Nothing here writes to disk.
"""
from __future__ import annotations

import hashlib
import math
import statistics as st

import numpy as np

CHUNK = 1 << 18                                   # elements per float64 chunk
PAIRS = [("aw", "q36"), ("aw", "base"), ("q36", "base"), ("aw", "q35i"), ("ctl_grpo", "q36")]
SEGMENT_POINTS = ["aw", "ctl_grpo", "q35i"]       # projected on the segment base -> q36


def bf16(raw: bytes) -> np.ndarray:
    """BF16 bytes -> float32 values (exact)."""
    return (np.frombuffer(raw, dtype=np.uint16).astype(np.uint32) << 16).view(np.float32)


def logical_parts(raw: bytes, component: str) -> dict:
    """Split one expert slice. gate_up_proj[e] is [1024, 2048] row-major: rows 0-511 gate, rows 512-1023 up, so gate is
    the first half of the bytes and up the second half. down_proj[e] is one matrix."""
    if component == "gate_up_proj":
        h = len(raw) // 2
        return {"gate": raw[:h], "up": raw[h:]}
    if component == "down_proj":
        return {"down": raw}
    raise ValueError(component)


def _chunks(n):
    for a in range(0, n, CHUNK):
        yield a, min(n, a + CHUNK)


def pair_metrics(x: np.ndarray, y: np.ndarray, xraw: bytes, yraw: bytes) -> dict:
    """Statistics of x against the reference y (float32 views of BF16)."""
    n = x.size
    eq = dxy = yy = xx = xy = 0.0
    within = 0
    absd = np.empty(n, dtype=np.float64)
    for a, b in _chunks(n):
        xa, ya = x[a:b].astype(np.float64), y[a:b].astype(np.float64)
        d = xa - ya
        eq += float(np.count_nonzero(x[a:b] == y[a:b]))
        dxy += float(d @ d)
        yy += float(ya @ ya)
        xx += float(xa @ xa)
        xy += float(xa @ ya)
        ad = np.abs(d)
        absd[a:b] = ad
        ref = np.abs(ya)
        ulp = np.where(ref > 0, np.exp2(np.floor(np.log2(np.where(ref > 0, ref, 1.0))) - 7), 2.0 ** -133)
        within += int(np.count_nonzero(ad <= ulp))
    q = np.quantile(absd, [0.5, 0.9, 0.99, 1.0])
    return {"bit_identical": xraw == yraw, "equal_elements": eq / n,
            "cos": xy / math.sqrt(xx * yy) if xx > 0 and yy > 0 else None,
            "rel": math.sqrt(dxy / yy) if yy > 0 else None,
            "absdiff_q": {"p50": float(q[0]), "p90": float(q[1]), "p99": float(q[2]), "max": float(q[3])},
            "within_1_bf16_ulp": within / n, "sq_diff": dxy, "sq_ref": yy}


def segment_dots(B: np.ndarray, Q: np.ndarray, X: np.ndarray) -> dict:
    """Sums for the position of X relative to the segment B -> Q: u = Q - B, w = X - B, v = X - Q."""
    uu = ww = wu = vv = 0.0
    for a, b in _chunks(B.size):
        bb, qq, xx = (z[a:b].astype(np.float64) for z in (B, Q, X))
        u, w, v = qq - bb, xx - bb, xx - qq
        uu += float(u @ u)
        ww += float(w @ w)
        wu += float(w @ u)
        vv += float(v @ v)
    return {"uu": uu, "ww": ww, "wu": wu, "vv": vv}


def geometry(d: dict) -> dict:
    """foot: projection of X on B->Q in units of |Q - B| (0 = Base, 1 = Q36); perp: distance of X from the line, in
    units of |Q - B|; cos_dev: cos(X - Q, Q - B); dist_q / dist_b: |X - Q| and |X - B| in units of |Q - B|."""
    uu, ww, wu, vv = d["uu"], d["ww"], d["wu"], d["vv"]
    if uu <= 0:
        return {"foot": None, "perp": None, "cos_dev": None, "dist_q": None, "dist_b": None}
    return {"foot": wu / uu, "perp": math.sqrt(max(ww - wu * wu / uu, 0.0) / uu),
            "cos_dev": (wu - uu) / math.sqrt(vv * uu) if vv > 0 else None,
            "dist_q": math.sqrt(vv / uu), "dist_b": math.sqrt(ww / uu)}


def matrix_record(layer, expert, part, raws: dict) -> dict:
    """raws: model -> BF16 bytes of this logical matrix. Returns the record written for one logical matrix."""
    vals = {m: bf16(r) for m, r in raws.items()}
    rec = {"layer": layer, "expert": expert, "part": part, "elements": int(vals["base"].size),
           "sha256": {m: hashlib.sha256(r).hexdigest() for m, r in raws.items()},
           "pairs": {f"{a}|{b}": pair_metrics(vals[a], vals[b], raws[a], raws[b]) for a, b in PAIRS},
           "segment": {}}
    for x in SEGMENT_POINTS:
        d = segment_dots(vals["base"], vals["q36"], vals[x])
        rec["segment"][x] = {"dots": d, **geometry(d)}
    return rec


def aggregate(records: list, key=None) -> dict:
    """Group records (by key(record) or all together); medians per pair and pooled geometry from summed dot products."""
    groups = {}
    for r in records:
        groups.setdefault(key(r) if key else "all", []).append(r)
    out = {}
    for g, rs in groups.items():
        a = {"matrices": len(rs), "pairs": {}, "segment": {}}
        for p in rs[0]["pairs"]:
            xs = [r["pairs"][p] for r in rs]
            a["pairs"][p] = {"bit_identical": sum(x["bit_identical"] for x in xs),
                             "median_equal_elements": st.median(x["equal_elements"] for x in xs),
                             "median_rel": st.median(x["rel"] for x in xs if x["rel"] is not None),
                             "pooled_rel": math.sqrt(sum(x["sq_diff"] for x in xs) / sum(x["sq_ref"] for x in xs)),
                             "median_cos": st.median(x["cos"] for x in xs if x["cos"] is not None),
                             "median_within_1_bf16_ulp": st.median(x["within_1_bf16_ulp"] for x in xs)}
        for x in rs[0]["segment"]:
            pooled = {k: sum(r["segment"][x]["dots"][k] for r in rs) for k in ("uu", "ww", "wu", "vv")}
            feet = [r["segment"][x]["foot"] for r in rs if r["segment"][x]["foot"] is not None]
            cds = [r["segment"][x]["cos_dev"] for r in rs if r["segment"][x]["cos_dev"] is not None]
            a["segment"][x] = {"pooled": geometry(pooled), "median_foot": st.median(feet) if feet else None,
                               "median_cos_dev": st.median(cds) if cds else None,
                               "foot_below_1": sum(f < 1 for f in feet), "cos_dev_negative": sum(c < 0 for c in cds)}
        out[str(g)] = a
    return out
