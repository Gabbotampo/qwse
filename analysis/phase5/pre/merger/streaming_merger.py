"""P5-PRE prototype: streaming per-expert merger for Qwen3.5/3.6-MoE-style safetensors (SYNTHETIC USE ONLY).

Not authorised for real weights. It reads one expert slice at a time with os.pread, never a whole tensor, and
writes the output slice by slice into a preallocated file.

Merged form, per slice (task arithmetic relative to a common parent P):
    out = base + sum_i lambda_i(family, layer, expert) * (donor_i - parent)
with optional TIES (trim + sign election + disjoint mean) or DARE (seeded drop and rescale) on the task vectors.
Fused experts: gate_up_proj [E, 2F, H], down_proj [E, H, F]. Unfused donors (experts.N.gate_proj/up_proj/down_proj)
are read as gate||up, row-concatenated in that order. When every coefficient of a tensor is zero, the base bytes
are copied unchanged, bit for bit.

Output layout: tensors in the base model's order (base files in the given order, each by data offset), with the
base's dtype and shape. Metadata (`__metadata__`): the base's, copied verbatim (unknown fields included); donor and
parent metadata are never copied. Structural fields (STRUCTURAL_META, e.g. "format") must agree across every input
that declares one, or the merge is refused; descriptive fields that differ, or exist only in other inputs, are
reported in stats["metadata"]; base fields whose names suggest values that a real merge could make stale
(OBSOLETE_HINT) are reported, never edited.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import struct
from pathlib import Path

import numpy as np

DTYPES = {"BF16": 2, "F32": 4}
STRUCTURAL_META = ("format",)              # changes how the tensors are interpreted: must agree, never guessed
OBSOLETE_HINT = re.compile(r"sha|hash|checksum|digest|crc|total_size|date|time|version|step|epoch|train|quant|merge", re.I)


# ----------------------------------------------------------------- safetensors access (header + pread ranges only)
class ST:
    def __init__(self, path):
        self.path = str(path)
        self.fd = os.open(self.path, os.O_RDONLY)
        n = struct.unpack("<Q", os.pread(self.fd, 8, 0))[0]
        self.header = json.loads(os.pread(self.fd, n, 8))
        self.base = 8 + n
        self.bytes_read = 8 + n

    def info(self, name):
        v = self.header[name]
        return v["dtype"], v["shape"], self.base + v["data_offsets"][0], self.base + v["data_offsets"][1]

    def read(self, a, b):
        self.bytes_read += b - a
        return os.pread(self.fd, b - a, a)

    def close(self):
        os.close(self.fd)


class Model:
    """One model given as a list of safetensors files; resolves fused or unfused expert slices."""

    def __init__(self, files):
        self.files = [ST(f) for f in files]
        self.loc = {n: f for f in self.files for n in f.header if n != "__metadata__"}
        metas = [f.header.get("__metadata__") for f in self.files]
        for m in metas:
            if m is not None and (not isinstance(m, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in m.items())):
                raise ValueError(f"invalid __metadata__ (must map str to str): {m!r:.80}")
        if any(m != metas[0] for m in metas):
            raise ValueError("the files of one model carry different __metadata__")
        self.metadata = metas[0] if metas else None

    def ordered_names(self):
        """Tensor names in file order: files as given, each by data offset."""
        return [n for f in self.files for n in sorted((n for n in f.header if n != "__metadata__"), key=lambda n: f.header[n]["data_offsets"][0])]

    def has(self, name):
        return name in self.loc

    def tensor_info(self, name):
        return self.loc[name].info(name)

    def expert_slice(self, prefix, comp, e):
        """BF16 bytes of expert e of `prefix.mlp.experts.{gate_up_proj|down_proj}` (fused or unfused source)."""
        fused = f"{prefix}.mlp.experts.{comp}"
        if fused in self.loc:
            dt, sh, a, b = self.tensor_info(fused)
            per = (b - a) // sh[0]
            return dt, sh[1:], self.loc[fused].read(a + e * per, a + (e + 1) * per)
        parts = ["gate_proj", "up_proj"] if comp == "gate_up_proj" else ["down_proj"]
        out, shapes, dts = b"", [], set()
        for p in parts:
            n = f"{prefix}.mlp.experts.{e}.{p}.weight"
            dt, sh, a, b = self.tensor_info(n)
            out += self.loc[n].read(a, b)
            shapes.append(sh)
            dts.add(dt)
        if len(dts) != 1:
            raise ValueError(f"mixed dtypes in {prefix} expert {e}")
        if comp == "gate_up_proj":
            if shapes[0] != shapes[1]:
                raise ValueError(f"gate/up shapes differ in {prefix} expert {e}")
            shape = [shapes[0][0] * 2, shapes[0][1]]
        else:
            shape = shapes[0]
        return dts.pop(), shape, out

    def bytes_read(self):
        return sum(f.bytes_read for f in self.files)

    def close(self):
        for f in self.files:
            f.close()


# ----------------------------------------------------------------- arithmetic
def bf16_to_f32(raw):
    u = np.frombuffer(raw, dtype=np.uint16).astype(np.uint32)
    u <<= 16                                                          # in place: no second slice-sized buffer
    return u.view(np.float32)


def f32_to_bf16(x):
    """Round to nearest even; x is not modified. Same uint32 arithmetic as (u + 0x7FFF + ((u >> 16) & 1)) >> 16."""
    u = np.ascontiguousarray(x, dtype=np.float32).view(np.uint32)
    r = u >> 16
    r &= 1
    r += u
    r += 0x7FFF
    r >>= 16
    return r.astype(np.uint16).tobytes()


def seed_for(recipe_seed, name, e, i):
    return int.from_bytes(hashlib.sha256(f"{recipe_seed}|{name}|{e}|{i}".encode()).digest()[:8], "little")


def combine(base, parent, donors, lambdas, method, density, seed_key):
    """base, parent, donors: float32 arrays (writable donor arrays are reused as scratch); returns float32."""
    if method == "task_arithmetic":
        # base + sum(l * t), same float32 order (0 + l1*t1 + l2*t2 + ..., then base +), computed in place
        acc = None
        for l, d in zip(lambdas, donors):
            t = np.subtract(d, parent, out=d) if d.flags.writeable else d - parent
            t *= l
            if acc is None:
                acc = t
                acc += 0
            else:
                acc += t
        acc += base
        return acc
    taus = [d - parent for d in donors]
    if method == "dare":
        out = base.copy()
        for k, (l, t) in enumerate(zip(lambdas, taus)):
            rng = np.random.default_rng(seed_key(k))
            keep = rng.random(t.shape) < density
            out += l * np.where(keep, t / density, 0.0).astype(np.float32)
        return out
    if method == "ties":
        trimmed = []
        for t in taus:
            k = max(1, int(round(density * t.size)))
            thr = np.partition(np.abs(t).ravel(), t.size - k)[t.size - k]
            trimmed.append(np.where(np.abs(t) >= thr, t, 0.0).astype(np.float32))
        weighted = [l * t for l, t in zip(lambdas, trimmed)]
        sign = np.sign(sum(weighted))
        agree = [np.where(np.sign(w) == sign, w, 0.0) for w in weighted]
        cnt = sum((a != 0).astype(np.float32) for a in agree)
        return base + np.where(cnt > 0, sum(agree) / np.maximum(cnt, 1), 0.0).astype(np.float32)
    raise ValueError(method)


# ----------------------------------------------------------------- merge driver
def lam(recipe, donor, family, layer, expert):
    """Coefficient lookup: expert override > layer override > family > 0."""
    d = recipe["donors"][donor]
    for key in (f"{family}@L{layer}:e{expert}", f"{family}@L{layer}", family):
        if key in d.get("lambda", {}):
            return float(d["lambda"][key])
    return 0.0


def family_of(name):
    if ".mlp.experts." in name:
        return "experts"
    for f in ("mlp.gate.weight", "shared_expert_gate", "shared_expert.", "linear_attn.", "self_attn.", "norm", "embed_tokens", "lm_head"):
        if f in name:
            return {"mlp.gate.weight": "router", "shared_expert.": "shared_expert"}.get(f, f.strip("."))
    return "other"


def metadata_plan(base, parent, donors):
    """Output metadata (the base's, verbatim) and a report; ValueError on a structural disagreement."""
    bm = base.metadata
    others = {"parent": parent.metadata, **{f"donor:{k}": d.metadata for k, d in donors.items()}}
    for key in STRUCTURAL_META:
        seen = {src: m[key] for src, m in (("base", bm), *others.items()) if m and key in m}
        if seen and ("base" not in seen or len(set(seen.values())) > 1):
            raise ValueError(f"structural metadata {key!r} incompatible across inputs: {seen}")
    keys = set(bm or {})
    report = {
        "copied_from_base": list(bm) if bm is not None else None,
        "structural_checked": [k for k in STRUCTURAL_META if bm and k in bm],
        "not_copied_absent_in_base": {s: sorted(set(m) - keys) for s, m in others.items() if m and set(m) - keys},
        "differing_from_base_not_copied": {s: sorted(k for k in m if k in keys and m[k] != bm[k]) for s, m in others.items()
                                           if m and any(k in keys and m[k] != bm[k] for k in m)},
        "possibly_obsolete_after_real_merge": sorted(k for k in keys if OBSOLETE_HINT.search(k)),
    }
    return (dict(bm) if bm is not None else None), report


def merge(recipe, base_files, parent_files, donor_files: dict, out_path):
    base, parent = Model(base_files), Model(parent_files)
    donors = {k: Model(v) for k, v in donor_files.items()}
    meta, meta_report = metadata_plan(base, parent, donors)
    header, off, plan = ({"__metadata__": meta} if meta is not None else {}), 0, []
    for n in base.ordered_names():
        dt, sh, a, b = base.tensor_info(n)
        if dt not in DTYPES:
            raise ValueError(f"unsupported dtype {dt} for {n}")
        header[n] = {"dtype": dt, "shape": sh, "data_offsets": [off, off + (b - a)]}
        plan.append((n, dt, sh, a, b, off))
        off += b - a
    hb = json.dumps(header).encode()
    hb += b" " * (-len(hb) % 8)
    out_hashes = {}
    with open(out_path, "wb") as f:
        f.write(struct.pack("<Q", len(hb)) + hb)
        f.truncate(8 + len(hb) + off)
    fd = os.open(out_path, os.O_WRONLY)
    try:
        for n, dt, sh, a, b, o in plan:
            fam = family_of(n)
            m = re.match(r"(.*)\.mlp\.experts\.(gate_up_proj|down_proj)$", n)
            layer = int(re.search(r"layers\.(\d+)\.", n).group(1)) if "layers." in n else -1
            h = hashlib.sha256()
            if m:                                                     # fused expert tensor: per expert slice
                prefix, comp = m.group(1), m.group(2)
                for e in range(sh[0]):
                    lams = [lam(recipe, k, fam, layer, e) for k in donors]
                    bdt, bsh, braw = base.expert_slice(prefix, comp, e)
                    if any(lams):
                        pdt, psh, praw = parent.expert_slice(prefix, comp, e)
                        draws = []
                        for k, dm in donors.items():
                            ddt, dsh, draw = dm.expert_slice(prefix, comp, e)
                            if (ddt, list(dsh)) != (bdt, list(bsh)) or (pdt, list(psh)) != (bdt, list(bsh)):
                                raise ValueError(f"{n} expert {e}: shape/dtype mismatch {k}: {ddt}{dsh} vs {bdt}{bsh}")
                            draws.append(bf16_to_f32(draw))
                        res = combine(bf16_to_f32(braw), bf16_to_f32(praw), draws, lams, recipe["method"],
                                      recipe.get("density", 1.0), lambda i, e=e: seed_for(recipe["seed"], n, e, i))
                        chunk = f32_to_bf16(res)
                    else:
                        chunk = braw                                  # all zero: base bytes, unchanged
                    os.pwrite(fd, chunk, 8 + len(hb) + o + e * len(braw))
                    h.update(chunk)
            else:                                                     # small tensor: whole (bounded size)
                lams = [lam(recipe, k, fam, layer, -1) for k in donors]
                braw = base.loc[n].read(a, b)
                if any(lams):
                    pdt, psh, pa, pb = parent.tensor_info(n)
                    draws = []
                    for k, dm in donors.items():
                        ddt, dsh, da, db = dm.tensor_info(n)
                        if (ddt, dsh) != (dt, sh) or (pdt, psh) != (dt, sh):
                            raise ValueError(f"{n}: shape/dtype mismatch {k}")
                        draws.append(bf16_to_f32(dm.loc[n].read(da, db)) if dt == "BF16" else np.frombuffer(dm.loc[n].read(da, db), np.float32))
                    conv = bf16_to_f32 if dt == "BF16" else (lambda r: np.frombuffer(r, np.float32))
                    res = combine(conv(braw), conv(parent.loc[n].read(pa, pb)), draws, lams, recipe["method"],
                                  recipe.get("density", 1.0), lambda i: seed_for(recipe["seed"], n, -1, i))
                    chunk = f32_to_bf16(res) if dt == "BF16" else res.astype(np.float32).tobytes()
                else:
                    chunk = braw
                os.pwrite(fd, chunk, 8 + len(hb) + o)
                h.update(chunk)
            out_hashes[n] = h.hexdigest()
    finally:
        os.close(fd)
    stats = {"bytes_read": {"base": base.bytes_read(), "parent": parent.bytes_read(), **{k: d.bytes_read() for k, d in donors.items()}},
             "metadata": meta_report, "tensor_order": [p[0] for p in plan], "donor_order": list(donors)}
    for mdl in (base, parent, *donors.values()):
        mdl.close()
    return out_hashes, stats


def recipe_hash(recipe):
    return hashlib.sha256(json.dumps(recipe, sort_keys=True).encode()).hexdigest()


def file_sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(chunk), b""):
            h.update(b)
    return h.hexdigest()


OPERATION_ORDER = {
    "task_arithmetic": "per slice, float32: out = base + (0 + l1*(d1 - p) + l2*(d2 - p) + ...), donors in donor_order; then BF16 round-to-nearest-even",
    "dare": "per slice, float32: out = base; for each donor in donor_order: out += l * where(keep, (d - p) / density, 0), keep from a per (tensor, expert, donor) seed",
    "ties": "per slice, float32: trim each (d - p) to the top density fraction by |value|; elect sign of sum(l * t); mean of agreeing l * t; out = base + mean",
}


def merge_manifest(recipe, base_files, parent_files, donor_files: dict, out_path, tensor_hashes, stats):
    """Reproducibility record of one merge: recipe, coefficients, order of operations, input provenance, output hashes
    and metadata decisions. Hashing whole input files is cheap for synthetic fixtures; it must be planned for real sizes."""
    inputs = {"base": base_files, "parent": parent_files, **{f"donor:{k}": v for k, v in donor_files.items()}}
    return {"recipe": recipe, "recipe_sha256": recipe_hash(recipe), "method": recipe["method"],
            "coefficients": {k: v.get("lambda", {}) for k, v in recipe["donors"].items()},
            "operation_order": OPERATION_ORDER[recipe["method"]], "donor_order": stats["donor_order"],
            "inputs": {r: [{"path": str(p), "sha256": file_sha256(p), "bytes": os.path.getsize(p)} for p in fs] for r, fs in inputs.items()},
            "output": {"path": str(out_path), "sha256": file_sha256(out_path), "bytes": os.path.getsize(out_path),
                       "tensor_sha256": tensor_hashes, "tensor_order": stats["tensor_order"]},
            "metadata": stats["metadata"]}
