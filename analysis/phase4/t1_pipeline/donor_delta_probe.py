"""Size and location of a candidate donor's delta against Qwen3.6 (Phase 4, 2026-11-25), by HTTP byte ranges only
(nothing stored): for a few layers, relative norm ||W_donor - W_Q36|| / ||W_Q36|| per tensor kind (routed expert rows,
shared expert, router, attention / DeltaNet projections, norms), and cosine with the abliteration delta
(deq(base GGUF) - W_Q36) on the expert rows, to see whether the two task vectors interfere.

  python donor_delta_probe.py REPO [--revision SHA] [--layers 5 20 35] [--experts 3]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import requests

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1_pipeline as tp  # noqa: E402

from qwse_p4 import gguf_patch_sources as gs  # noqa: E402

Q36, Q36_REV = "Qwen/Qwen3.6-35B-A3B", "345d467b117d1fd5eda9b879a5988de9ae5f47a7"
OUT = HERE / "donor_probes"


def hub(repo, rev, wanted_files):
    m = requests.get(f"https://huggingface.co/api/models/{repo}/revision/{rev}?blobs=true", timeout=60).json()
    sib = {s["rfilename"]: s for s in m["siblings"]}
    idx = requests.get(f"https://huggingface.co/{repo}/resolve/{m['sha']}/model.safetensors.index.json", timeout=60).json()
    files = sorted({idx["weight_map"][n] for n in wanted_files(idx["weight_map"])})
    import t1_build                                       # transient network errors retried with back-off
    h = gs.HubRange(repo, m["sha"], {f: sib[f]["size"] for f in files}, get=t1_build.retrying_get([]))
    return m["sha"], idx["weight_map"], gs.ExpertSafetensors(h, repo)


class Unfused:
    """.matrix(L, e, m) over per-expert tensors experts.{e}.{gate,up,down}_proj.weight ([F,H] / [H,F], already in the
    GGUF row orientation); falls back to the fused layout when the checkpoint has it."""

    def __init__(self, src):
        self.src = src

    def matrix(self, L, e, m):
        n = f"model.language_model.layers.{L}.mlp.experts.{e}.{m}_proj.weight"
        if n in self.src.refs:
            return read_tensor(self.src, n).astype(np.float32)
        return self.src.matrix(L, e, m)


def read_tensor(src, name):
    r = src.refs[name]
    a, b = r.start, r.end
    raw = src.backend.read(r.file, a, b)
    return gs.decode(raw, r.dtype, r.shape).astype(np.float64)


def rel(a, b):
    return float(np.linalg.norm(a - b) / np.linalg.norm(b))


def cos(a, b):
    a, b = a.ravel(), b.ravel()
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-30))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("repo")
    ap.add_argument("--revision", default="main")
    ap.add_argument("--layers", type=int, nargs="+", default=[5, 20, 35])
    ap.add_argument("--experts", type=int, default=3)
    a = ap.parse_args(argv)
    P = "model.language_model.layers.{L}."

    def wanted(wm):
        return [n for n in wm if any(n.startswith(P.format(L=L)) for L in a.layers)]
    d_rev, d_wm, donor = hub(a.repo, a.revision, wanted)
    _, q_wm, ref = hub(Q36, Q36_REV, wanted)
    lay = tp.gp.parse(tp.ROOT / tp.load_spec()["base"]["path"])
    mm = np.memmap(tp.ROOT / tp.load_spec()["base"]["path"], dtype=np.uint8, mode="r")
    gt = {t.name: t for t in lay.tensors}
    rows = []
    for L in a.layers:
        names = sorted(n for n in d_wm if n.startswith(P.format(L=L)) and "experts" not in n)
        for n in names:
            if n not in ref.refs or n not in donor.refs:
                rows.append({"tensor": n, "missing_in": "reference" if n not in ref.refs else "donor"})
                continue
            wd, wq = read_tensor(donor, n), read_tensor(ref, n)
            rows.append({"tensor": n, "shape": list(wq.shape), "rel_delta": rel(wd, wq), "max_abs": float(np.abs(wd - wq).max())})
        for e in tp.sampled(L, 256)[:a.experts]:
            for m in ("gate", "up", "down"):
                wd, wq = Unfused(donor).matrix(L, e, m).astype(np.float64), Unfused(ref).matrix(L, e, m).astype(np.float64)
                t = gt[f"blk.{L}.{tp.gp.MATRIX[m]}.weight"]
                wb = tp._deq(lay, mm, t, e)
                rows.append({"tensor": f"L{L} expert {e} {m}", "rel_delta": rel(wd, wq),
                             "rel_abliteration": rel(wb, wq), "cos_delta_abliteration": cos(wd - wq, wb - wq)})
    OUT.mkdir(exist_ok=True)
    rec = {"donor": a.repo, "donor_revision": d_rev, "reference": Q36, "reference_revision": Q36_REV,
           "layers": a.layers, "rows": rows,
           "bytes_read": {"donor": donor.backend and sum(r["bytes"] for r in donor.backend.http_log),
                          "reference": sum(r["bytes"] for r in ref.backend.http_log)}}
    out = OUT / (a.repo.replace("/", "__") + ".json")
    out.write_text(json.dumps(rec, indent=1))
    for r in rows:
        print(json.dumps(r))
    print(json.dumps(rec["bytes_read"]))


if __name__ == "__main__":
    raise SystemExit(main())
