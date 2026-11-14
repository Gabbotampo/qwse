"""qwse-expert-graft: a framework for replacing or blending experts between checkpoints, with closed-form
transforms only (no training), full backups, hashes and rollback. Prototype: tested on synthetic checkpoints.

Plan (JSON):
{
  "target": "dir with *.safetensors",            # read-only
  "output": "new dir",                            # must not exist
  "sources": {"donor": "dir", "parent": "dir"},   # read-only
  "ops": [
    {"tensor": "<name>", "rows": [3, 7],          # rows along axis 0 (experts of a fused tensor), or null = whole
     "from": "donor", "from_tensor": "<name>", "from_rows": [3, 7],
     "transform": {"kind": "replace"}             # or
                  {"kind": "interpolate", "lam": 0.3, "parent": "parent"}   # T + lam (D - P), task-vector transfer
                  {"kind": "svd", "rank": 64}                                # low-rank D (compression / denoising)
                  {"kind": "project", "left": "L.npy", "right": "R.npy"}     # L @ D @ R (dimension change)
    }
  ]
}

Rules: shapes must match after the transform, dtype is kept; unchanged shards are symlinked, changed shards are
written new; every op records sha256 of the target rows before and after; replaced rows are saved to backup.npz;
`rollback` rebuilds the original rows into a new directory and checks the hashes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from collections import defaultdict
from pathlib import Path

import numpy as np

from . import safetensors_io as sio
from .tensorio import LocalReader, header_local


class GraftError(Exception):
    pass


def rows_of(reader: LocalReader, name: str, rows: list[int] | None) -> np.ndarray:
    if name not in reader.refs:
        raise GraftError(f"tensor {name} not found")
    if rows is None:
        return reader.tensor(name)
    return np.stack([reader.rows(name, r, 1)[0] for r in rows])


def digest(x: np.ndarray, dtype: str) -> str:
    return hashlib.sha256(sio.encode(x, dtype)).hexdigest()


def transform(t: np.ndarray, d: np.ndarray, spec: dict, readers: dict, op: dict) -> np.ndarray:
    k = spec.get("kind", "replace")
    if k == "replace":
        out = d
    elif k == "interpolate":
        lam = float(spec["lam"])
        p = rows_of(readers[spec["parent"]], op["from_tensor"], op.get("from_rows"))
        if p.shape != d.shape:
            raise GraftError("parent and donor rows differ in shape")
        out = t + lam * (d - p)
    elif k == "svd":
        r = int(spec["rank"])
        def lowrank(m):
            u, s, vt = np.linalg.svd(m, full_matrices=False)
            return (u[:, :r] * s[:r]) @ vt[:r]
        out = np.stack([lowrank(m) for m in d]) if d.ndim == 3 else lowrank(d)
    elif k == "project":
        L = np.load(spec["left"]) if spec.get("left") else None
        R = np.load(spec["right"]) if spec.get("right") else None
        def proj(m):
            m = L @ m if L is not None else m
            return m @ R if R is not None else m
        out = np.stack([proj(m) for m in d]) if d.ndim == 3 else proj(d)
    else:
        raise GraftError(f"unknown transform {k}")
    if out.shape != t.shape:
        raise GraftError(f"{op['tensor']}: transformed shape {out.shape} != target {t.shape}")
    if not np.isfinite(out).all():
        raise GraftError(f"{op['tensor']}: non-finite values after {k}")
    return out.astype(np.float32)


def check(plan: dict) -> list[str]:
    """Static checks without writing anything; returns a list of problems (empty = ok)."""
    probs = []
    if Path(plan["output"]).exists():
        probs.append(f"output {plan['output']} exists")
    tgt = LocalReader(Path(plan["target"]))
    srcs = {k: LocalReader(Path(v)) for k, v in plan.get("sources", {}).items()}
    for i, op in enumerate(plan["ops"]):
        if op["tensor"] not in tgt.refs:
            probs.append(f"op {i}: target tensor {op['tensor']} missing")
            continue
        src = srcs.get(op["from"])
        if src is None:
            probs.append(f"op {i}: unknown source {op['from']}")
            continue
        ft = op.get("from_tensor", op["tensor"])
        if ft not in src.refs:
            probs.append(f"op {i}: source tensor {ft} missing")
            continue
        ts, ss = tgt.refs[op["tensor"]].shape, src.refs[ft].shape
        kind = op.get("transform", {}).get("kind", "replace")
        if kind != "project" and ts[1:] != ss[1:]:
            probs.append(f"op {i}: row shape {ts[1:]} vs source {ss[1:]} (only 'project' may change dimensions)")
        rows, frows = op.get("rows"), op.get("from_rows", op.get("rows"))
        if (rows is None) != (frows is None) or (rows and len(rows) != len(frows)):
            probs.append(f"op {i}: rows and from_rows do not pair up")
        for r in rows or []:
            if not 0 <= r < ts[0]:
                probs.append(f"op {i}: row {r} outside target {ts[0]}")
        if len(set(map(tuple, [[op['tensor'], r] for r in (rows or [-1])]))) != len(rows or [-1]):
            probs.append(f"op {i}: duplicated rows")
    return probs


def apply(plan: dict) -> dict:
    probs = check(plan)
    if probs:
        raise GraftError("; ".join(probs))
    target, out = Path(plan["target"]), Path(plan["output"])
    tgt = LocalReader(target)
    readers = {k: LocalReader(Path(v)) for k, v in plan.get("sources", {}).items()}
    new_rows: dict[str, dict] = defaultdict(dict)   # tensor -> {row|None: array}
    report = {"plan": plan, "ops": []}
    backup = {}
    for i, op in enumerate(plan["ops"]):
        ref = tgt.refs[op["tensor"]]
        t = rows_of(tgt, op["tensor"], op.get("rows"))
        d = rows_of(readers[op["from"]], op.get("from_tensor", op["tensor"]), op.get("from_rows", op.get("rows")))
        o = transform(t, d, op.get("transform", {"kind": "replace"}), readers, {**op, "from_tensor": op.get("from_tensor", op["tensor"]), "from_rows": op.get("from_rows", op.get("rows"))})
        backup[f"op{i}"] = sio.encode(t, ref.dtype)
        rows = op.get("rows")
        if rows is None:
            new_rows[op["tensor"]][None] = o
        else:
            for j, r in enumerate(rows):
                new_rows[op["tensor"]][r] = o[j]
        report["ops"].append({"i": i, "tensor": op["tensor"], "rows": rows, "dtype": ref.dtype,
                              "before_sha256": digest(t, ref.dtype), "after_sha256": digest(o, ref.dtype),
                              "rel_change": float(np.linalg.norm(o - t) / max(np.linalg.norm(t), 1e-30))})
    out.mkdir(parents=True)
    changed_files = {tgt.refs[n].file for n in new_rows}
    shards = {}
    for f in sorted(target.glob("*.safetensors")):
        if str(f) not in changed_files:
            os.symlink(f.resolve(), out / f.name)          # unchanged: read-only link, never modified
            shards[f.name] = {"status": "linked", "sha256": None}
            continue
        hdr = header_local(f)
        mm = np.memmap(f, dtype=np.uint8, mode="r")
        tensors = {}
        for name, ref in hdr.items():
            raw = bytes(mm[ref.start:ref.end])
            if name in new_rows:
                full = tgt.tensor(name)
                for r, v in new_rows[name].items():
                    if r is None:
                        full = v
                    else:
                        full[r] = v
                raw = sio.encode(full, ref.dtype)
            tensors[name] = (ref.dtype, ref.shape, raw)
        shards[f.name] = {"status": "written", "sha256": sio.write(out / f.name, tensors,
                                                                    {"qwse_graft": "see GRAFT_REPORT.json"})}
    np.savez(out / "backup.npz", **{k: np.frombuffer(v, dtype=np.uint8) for k, v in backup.items()})
    for extra in ("config.json", "tokenizer.json", "tokenizer_config.json", "generation_config.json"):
        if (target / extra).is_file():
            os.symlink((target / extra).resolve(), out / extra)
    report["shards"] = shards
    report["backup_sha256"] = sio.sha256_file(out / "backup.npz")
    (out / "GRAFT_REPORT.json").write_text(json.dumps(report, indent=1))
    return report


def rollback(graft_dir: Path, restored: Path) -> dict:
    """Rebuild the original target rows from backup.npz into a new directory and verify every hash."""
    rep = json.loads((graft_dir / "GRAFT_REPORT.json").read_text())
    bk = np.load(graft_dir / "backup.npz")
    plan = {**rep["plan"], "target": str(graft_dir), "output": str(restored), "sources": {"backup": str(graft_dir)}}
    tmp_ops = []
    g = LocalReader(graft_dir)
    for op_rep in rep["ops"]:
        raw = bk[f"op{op_rep['i']}"].tobytes()
        ref = g.refs[op_rep["tensor"]]
        shape = [len(op_rep["rows"]), *ref.shape[1:]] if op_rep["rows"] is not None else ref.shape
        from .tensorio import decode
        arr = decode(raw, ref.dtype, shape)
        if digest(arr, ref.dtype) != op_rep["before_sha256"]:
            raise GraftError(f"backup of op {op_rep['i']} does not match its recorded hash")
        tmp_ops.append((op_rep, arr))
    Path(restored).mkdir(parents=True)
    # write restored shards: start from the grafted files, put the backed-up rows back
    restored_rows = defaultdict(dict)
    for op_rep, arr in tmp_ops:
        if op_rep["rows"] is None:
            restored_rows[op_rep["tensor"]][None] = arr
        else:
            for j, r in enumerate(op_rep["rows"]):
                restored_rows[op_rep["tensor"]][r] = arr[j]
    out = {}
    for f in sorted(Path(graft_dir).glob("*.safetensors")):
        if f.is_symlink():
            os.symlink(os.readlink(f), Path(restored) / f.name)
            continue
        hdr = header_local(f)
        mm = np.memmap(f, dtype=np.uint8, mode="r")
        tensors = {}
        for name, ref in hdr.items():
            raw = bytes(mm[ref.start:ref.end])
            if name in restored_rows:
                full = g.tensor(name)
                for r, v in restored_rows[name].items():
                    full = v if r is None else full
                    if r is not None:
                        full[r] = v
                raw = sio.encode(full, ref.dtype)
            tensors[name] = (ref.dtype, ref.shape, raw)
        out[f.name] = sio.write(Path(restored) / f.name, tensors)
    return {"restored": str(restored), "shards": out}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="qwse-expert-graft")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check"); p.add_argument("plan", type=Path)
    p = sub.add_parser("apply"); p.add_argument("plan", type=Path)
    p = sub.add_parser("rollback"); p.add_argument("graft_dir", type=Path); p.add_argument("restored", type=Path)
    a = ap.parse_args(argv)
    if a.cmd == "check":
        probs = check(json.loads(a.plan.read_text()))
        print("ok" if not probs else "\n".join(probs))
        return 1 if probs else 0
    if a.cmd == "apply":
        r = apply(json.loads(a.plan.read_text()))
        print(json.dumps({o["tensor"]: o["rel_change"] for o in r["ops"]}, indent=1))
        return 0
    print(json.dumps(rollback(a.graft_dir, a.restored), indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
