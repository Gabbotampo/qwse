"""T1-a build pipeline: frozen spec -> plan -> build -> acceptance (Phase 4, 2026-11-24).

Drives the FROZEN tools of t1a-spec-v2 without changing them:
  - phase4/specs/t1a_spec_v2.json (checked against FROZEN_t1-spec-v2.sha256 before use);
  - phase4/qwse_p4/gguf_patch.py (sha256 pinned by the spec) for the build and its own verify();
  - phase4/qwse_p4/gguf_patch_sources.py for the donor / reference matrices (synthetic sources in the tests).

What this module adds is the acceptance of t1a-spec-v2 §5 / json "acceptance", which gguf_patch does not compute:
  all : gguf_patch.verify ok; every unchanged tensor == base_identity (sha256 and type); every rewritten tensor of the
        target type; output bytes == expected bytes (also recomputed from the header layout).
  C8  : per sampled expert and matrix, drift ||deq(out) - deq(base)|| / ||deq(base)|| <= 0.01.
  T1a : per sampled expert and matrix, out bytes == Q(deq(base) + lam * (donor - reference)) recomputed
        independently (sha256 equal); landed change R = deq(out) - deq(base) against lam*D:
        retention <R, lam D> / ||lam D||^2 in [0.99, 1.01]; cos(R, lam D) >= 0.94 (lam 0.5) / 0.98 (lam 1.0).
  Sampled experts: (37*L + 16*k) mod E, k = 0..15 (the spec's fixed indices; deduplicated when E < 256).

`plan` reads only GGUF headers (tensor names, types, dims, offsets): no tensor data, no hash of the base.
`build` on a real base (> 1 GiB) is refused by gguf_patch unless allow_real=True, which needs the owner's
authorisation (C8 / T1-a are not authorised as of 2026-11-24).

  python t1_pipeline.py check-spec                 # frozen spec, tool and identity record (read-only)
  python t1_pipeline.py plan CONFIG [--base PATH]  # header-only plan: tensors, types, expected bytes
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "phase4"))
from qwse_p4 import gguf_patch as gp  # noqa: E402  (frozen; used as is)

SPEC_JSON = ROOT / "phase4/specs/t1a_spec_v2.json"
FROZEN_SPEC = ROOT / "FROZEN_t1-spec-v2.sha256"
COS_MIN = {0.5: 0.94, 1.0: 0.98}
DRIFT_MAX = 0.01
RETENTION = (0.99, 1.01)
N_SAMPLED = 16


class AcceptanceError(Exception):
    pass


# --------------------------------------------------------------------------------------------- spec
def load_spec(path=SPEC_JSON, frozen=FROZEN_SPEC):
    """The frozen spec, after checking its sha256 against the freeze manifest."""
    path = Path(path)
    want = None
    for line in Path(frozen).read_text().splitlines():
        if line and not line.startswith("#") and line.split()[1] == str(path.relative_to(ROOT)):
            want = line.split()[0]
    got = hashlib.sha256(path.read_bytes()).hexdigest()
    if want is None or got != want:
        raise AcceptanceError(f"{path} sha256 {got} does not match {frozen} ({want})")
    return json.loads(path.read_text())


def check_tool(spec):
    got = gp.sha256_file(ROOT / spec["tools"]["patch"]["path"])
    if got != spec["tools"]["patch"]["sha256"]:
        raise AcceptanceError(f"gguf_patch.py sha256 {got} != spec {spec['tools']['patch']['sha256']}")
    return got


def sampled(layer, n_experts, k=N_SAMPLED):
    """The spec's fixed sample: (37*L + 16*k) mod E, k = 0..15, first occurrences only."""
    out = []
    for i in range(k):
        e = (37 * layer + 16 * i) % n_experts
        if e not in out:
            out.append(e)
    return out


# --------------------------------------------------------------------------------------------- plan (header only)
def plan(base, gguf_spec):
    """Tensors to rewrite, their types before/after, and the exact output size, from the header only."""
    lay = gp.parse(Path(base))
    p = gp._plan(lay, gguf_spec)
    new = gp._new_layout(lay, p)
    end_in = lay.data_start + max(t.offset + t.nbytes for t in lay.tensors)
    trailing = Path(base).stat().st_size - end_in
    out_bytes = lay.data_start + max(t.offset + t.nbytes for t in new) + trailing
    by = {t.name: t for t in lay.tensors}
    rows = [{"name": n, "type_in": gp.GGMLQuantizationType(by[n].type).name,
             "type_out": gp.GGMLQuantizationType(q["target"]).name, "mode": q["mode"], "lam": q["lam"],
             "experts": len(q["experts"]), "bytes_in": by[n].nbytes,
             "bytes_out": gp.nbytes_of(by[n].dims, q["target"])} for n, q in sorted(p.items())]
    return {"tensors_total": len(lay.tensors), "rewritten": rows, "unchanged": len(lay.tensors) - len(rows),
            "expected_output_bytes": out_bytes}


# --------------------------------------------------------------------------------------------- acceptance
def _tensors(path):
    lay = gp.parse(Path(path))
    mm = np.memmap(path, dtype=np.uint8, mode="r")
    return lay, mm, {t.name: t for t in lay.tensors}


def _expert(lay, mm, t, e):
    per = t.nbytes // t.dims[-1]
    a = lay.data_start + t.offset + e * per
    return np.asarray(mm[a:a + per])


def _deq(lay, mm, t, e):
    return gp.decode(_expert(lay, mm, t, e), t.type, t.dims[1], t.dims[0]).astype(np.float64)


def accept(kind, base, out, man, identity, expected_bytes, donor=None, reference=None, lam=None, quantiser=None):
    """Every acceptance item of t1a-spec-v2 for one build. kind: 'C8' or 'T1a'. identity: base_identity-style list
    of {name, type, sha256}. Returns a report with 'ok' and the per-item results."""
    if kind not in ("C8", "T1a"):
        raise AcceptanceError(f"unknown kind {kind!r}")
    rep = {"kind": kind, "items": {}, "matrices": []}
    v = gp.verify(Path(base), Path(out), man)
    rep["items"]["gguf_patch.verify"] = v["ok"]
    rep["verify_problems"] = v["problems"]
    lb, mb, tb = _tensors(base)
    lo, mo, to = _tensors(out)
    changed = {r["name"] for r in man["tensors"] if r["changed"] is True}
    ident = {r["name"]: r for r in identity}
    bad_unchanged = []
    for name, t in to.items():
        if name in changed:
            continue
        sha = hashlib.sha256(bytes(mo[lo.data_start + t.offset: lo.data_start + t.offset + t.nbytes])).hexdigest()
        r = ident.get(name)
        if r is None or r["sha256"] != sha or r["type"] != gp.GGMLQuantizationType(t.type).name:
            bad_unchanged.append(name)
    rep["items"]["unchanged == base_identity"] = not bad_unchanged
    rep["unchanged_checked"], rep["unchanged_bad"] = len(to) - len(changed), bad_unchanged[:10]
    targets = {r["name"]: r["type_out"] for r in man["tensors"] if r["changed"] is True}
    rep["items"]["rewritten tensors of the target type"] = all(
        gp.GGMLQuantizationType(to[n].type).name == ty for n, ty in targets.items())
    size = Path(out).stat().st_size
    rep["items"]["output bytes == expected"] = size == expected_bytes
    rep["output_bytes"], rep["expected_bytes"] = size, expected_bytes
    q = quantiser or gp.Quantiser()
    ok_m = True
    for name in sorted(changed):
        tb_, to_ = tb[name], to[name]
        rec = next(r for r in man["tensors"] if r["name"] == name)
        layer = int(name.split(".")[1])
        m = next(k for k, v in gp.MATRIX.items() if name == f"blk.{layer}.{v}.weight")
        for e in sampled(layer, to_.dims[-1]):
            wb, wo = _deq(lb, mb, tb_, e), _deq(lo, mo, to_, e)
            row = {"tensor": name, "expert": e}
            if kind == "C8":
                row["drift"] = float(np.linalg.norm(wo - wb) / np.linalg.norm(wb))
                row["ok"] = row["drift"] <= DRIFT_MAX
            else:
                d = lam * (donor.matrix(layer, e, m).astype(np.float64) - reference.matrix(layer, e, m).astype(np.float64))
                # independent recomputation: the same float32 formula as the spec, through the spec's quantiser
                w32 = gp.decode(_expert(lb, mb, tb_, e), tb_.type, tb_.dims[1], tb_.dims[0]) + \
                    np.float32(lam) * (donor.matrix(layer, e, m) - reference.matrix(layer, e, m))
                body = q.encode(w32.astype(np.float32), to_.type)
                row["recomputed_equal"] = hashlib.sha256(body).hexdigest() == \
                    hashlib.sha256(bytes(_expert(lo, mo, to_, e))).hexdigest()
                R = wo - wb
                row["retention"] = float(R.ravel() @ d.ravel() / (d.ravel() @ d.ravel()))
                row["cos"] = float(R.ravel() @ d.ravel() / (np.linalg.norm(R) * np.linalg.norm(d)))
                row["ok"] = (row["recomputed_equal"] and RETENTION[0] <= row["retention"] <= RETENTION[1]
                             and row["cos"] >= COS_MIN[lam])
            ok_m &= row["ok"]
            rep["matrices"].append(row)
        if rec.get("lam") is not None and kind == "T1a" and abs(rec["lam"] - lam) > 0:
            ok_m = False
    rep["items"]["C8 drift <= 0.01" if kind == "C8" else "T1a recomputation, retention and cos"] = ok_m
    rep["ok"] = all(rep["items"].values())
    return rep


def build_and_accept(kind, gguf_spec, out, identity, expected_bytes, donor=None, reference=None, lam=None,
                     allow_real=False, quantiser=None):
    """gguf_patch.build (frozen) then accept(); writes <out>.acceptance.json next to <out>.patch.json."""
    man = gp.build(gguf_spec, Path(out), donor=donor, reference=reference, allow_real=allow_real, quantiser=quantiser)
    rep = accept(kind, gguf_spec["base"], out, man, identity, expected_bytes, donor, reference, lam, quantiser)
    Path(str(out) + ".acceptance.json").write_text(json.dumps(rep, indent=1))
    return man, rep


# --------------------------------------------------------------------------------------------- CLI
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check-spec")
    p = sub.add_parser("plan")
    p.add_argument("config")
    p.add_argument("--base")
    a = ap.parse_args(argv)
    spec = load_spec()
    if a.cmd == "check-spec":
        ident = json.loads((ROOT / spec["base"]["identity_record"]).read_text())
        print(json.dumps({"spec": spec["version"], "tool_sha256": check_tool(spec), "configs": sorted(spec["configs"]),
                          "identity_tensors": len(ident["tensor_sha256"])}, indent=1))
        return 0
    cfg = spec["configs"][a.config]
    base = Path(a.base) if a.base else ROOT / cfg["gguf_patch_spec"]["base"]
    rep = plan(base, cfg["gguf_patch_spec"])
    rep["config"], rep["spec_expected_gguf_bytes"] = a.config, cfg.get("expected_gguf_bytes")
    if rep["spec_expected_gguf_bytes"] is not None:
        rep["matches_spec"] = rep["expected_output_bytes"] == rep["spec_expected_gguf_bytes"]
    print(json.dumps({k: v for k, v in rep.items() if k != "rewritten"} | {"rewritten": len(rep["rewritten"])}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
