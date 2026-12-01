"""Phase 6C, RegMean with diagonal Gram matrices, in GGUF space (docs/phase6/PHASE6_PLAN.md).

RegMean merges linear layers by minimising sum_i ||X_i W - X_i W_i||^2, giving W = (sum_i G_i)^-1 sum_i G_i W_i with
G_i = X_i^T X_i over the layer's inputs. With only the diagonal of G_i (one value per input channel, which is exactly
what an importance matrix stores: mean squared activation per column) this becomes, per input column j,
    W[:, j] = (g_A[j] W_A[:, j] + g_B[j] W_B[:, j]) / (g_A[j] + g_B[j]).
Each model's g is normalised to mean 1 over the columns of the tensor, so the merge is a 50/50 average reweighted per
channel by where each model puts its activations (the two importance matrices come from different calibration runs).

A = E18 (template: every other tensor is copied byte for byte), B = the abliterated base. Both GGUFs come from the
same converter and recipe (same tensor names, shapes and types are checked); each merged tensor is decoded from both,
merged and quantised back to A's type with the merged importance matrix. Default scope: attention, DeltaNet and
shared-expert projections (routers, norms and routed experts are not touched).

  python analysis/phase6/regmean_build.py A.gguf A_imatrix.gguf B.gguf B_imatrix.gguf OUT_DIR [--regex PATTERN]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "analysis/phase4/t1_pipeline"))
import swe_layout_check as sl  # noqa: E402

gp = sl.gp
from gguf import GGUFReader  # noqa: E402

DEFAULT = r"^blk\.\d+\.(attn_(q|k|v|qkv|gate|output)|ssm_(out|alpha|beta)|ffn_(gate|up|down)_shexp)\.weight$"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("a"); ap.add_argument("ia"); ap.add_argument("b"); ap.add_argument("ib"); ap.add_argument("out_dir")
    ap.add_argument("--regex", default=DEFAULT)
    x = ap.parse_args(argv)
    A, B = Path(x.a), Path(x.b)
    la, lb = gp.parse(A), gp.parse(B)
    ta, tb = {t.name: t for t in la.tensors}, {t.name: t for t in lb.tensors}
    ia = {t.name: t for t in GGUFReader(x.ia).tensors}
    ib = {t.name: t for t in GGUFReader(x.ib).tensors}
    pat = re.compile(x.regex)
    names = [n for n in ta if pat.match(n)]
    for n in names:
        if n not in tb or tb[n].type != ta[n].type or list(tb[n].dims) != list(ta[n].dims):
            raise SystemExit(f"{n}: B differs in presence, type or shape")
    out_dir = Path(x.out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "model.gguf"
    if out.exists():
        raise SystemExit(f"{out} exists")
    part = Path(str(out) + ".partial")
    shutil.copyfile(A, part)
    fd = os.open(part, os.O_RDWR)
    ma, mb = np.memmap(A, dtype=np.uint8, mode="r"), np.memmap(B, dtype=np.uint8, mode="r")
    q = sl.IQuantiser()
    recs, t0 = [], time.time()
    try:
        for i, n in enumerate(names):
            t, u = ta[n], tb[n]
            rows, cols = t.dims[1], t.dims[0]
            wa = gp.decode(np.asarray(ma[la.data_start + t.offset: la.data_start + t.offset + t.nbytes]), t.type, rows, cols)
            wb = gp.decode(np.asarray(mb[lb.data_start + u.offset: lb.data_start + u.offset + u.nbytes]), u.type, rows, cols)
            ga, gb = sl.imatrix(ia, n), sl.imatrix(ib, n)
            if ga is None or gb is None or ga.size != cols or gb.size != cols:
                recs.append({"tensor": n, "skipped": "no importance matrix for both models"}); continue
            ga = ga / max(float(ga.mean()), 1e-30); gb = gb / max(float(gb.mean()), 1e-30)
            w = (wa * ga[None, :] + wb * gb[None, :]) / np.maximum(ga + gb, 1e-30)[None, :]
            body = q.encode_i(w.astype(np.float32), t.type, (ga + gb) / 2)
            if len(body) != t.nbytes:
                raise SystemExit(f"{n}: size changed")
            if os.pwrite(fd, body, la.data_start + t.offset) != len(body):
                raise SystemExit("short write")
            dab = wa - wb
            recs.append({"tensor": n, "type": gp.GGMLQuantizationType(t.type).name,
                         "rel_diff_A_B": float(np.linalg.norm(dab) / (np.linalg.norm(wa) + 1e-30)),
                         "share_of_A": float(np.mean(ga / (ga + gb))), "sha256": hashlib.sha256(body).hexdigest()})
            if i % 20 == 0:
                print(json.dumps({"done": i + 1, "of": len(names), "elapsed_s": round(time.time() - t0)}), flush=True)
    finally:
        os.fsync(fd); os.close(fd)
    os.rename(part, out)
    changed = {r["tensor"] for r in recs if "sha256" in r}
    lo, mo = gp.parse(out), np.memmap(out, dtype=np.uint8, mode="r")
    same = all(hashlib.sha256(bytes(mo[lo.data_start + t.offset: lo.data_start + t.offset + t.nbytes])).digest()
               == hashlib.sha256(bytes(ma[la.data_start + t.offset: la.data_start + t.offset + t.nbytes])).digest()
               for t in lo.tensors if t.name not in changed)
    man = {"variant": "RegMean-diag", "A": str(A), "A_sha256": gp.sha256_file(A), "B": str(B), "B_sha256": gp.sha256_file(B),
           "imatrix_A": x.ia, "imatrix_A_sha256": gp.sha256_file(Path(x.ia)), "imatrix_B": x.ib,
           "imatrix_B_sha256": gp.sha256_file(Path(x.ib)), "regex": x.regex, "tensors_merged": len(changed),
           "unchanged_tensors_byte_identical": same, "quantiser_lib_sha256": gp.sha256_file(q.path),
           "output_sha256": gp.sha256_file(out), "seconds": round(time.time() - t0), "tensors": recs}
    (out_dir / "model.gguf.build.json").write_text(json.dumps(man, indent=1))
    print(json.dumps({k: v for k, v in man.items() if k != "tensors"}, indent=1))
    return 0 if same else 1


if __name__ == "__main__":
    raise SystemExit(main())
