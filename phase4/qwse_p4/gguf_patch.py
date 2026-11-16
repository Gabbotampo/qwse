"""qwse-gguf-patch: expert transplant written directly in GGUF space (Phase 4, T1 preparation, 2026-11-16).

For every selected routed-expert matrix (layer L, expert e, matrix m in gate/up/down):

    W' = deq(W_base) + lam * (W_donor - W_reference)        computed in float32
    stored as Q(W')                                          Q = target type, llama.cpp's ggml_quantize_chunk

A GGUF tensor holds all experts of one layer and matrix with one type, so a patched matrix is rewritten whole in
the target type. Every tensor that no operation touches is copied byte for byte. The header's key/value section
is copied verbatim (no metadata is added: provenance goes to the sidecar <out>.patch.json), the tensor-info
section is rebuilt with the new types and offsets, and the data keep their original order and alignment.

Operation modes (one entry per layer in spec["ops"]):
  delta    W' = deq(W_base) + lam * (donor - reference) on the selected experts. When only some experts are
           selected, the others must be re-encoded in the target type; that is refused unless the operation says
           "allow_reencode_unmodified": true, because re-encoding is not bit-identical.
  requant  the C8 control: W' = deq(W_base) for every expert, re-encoded in the target type (lam is ignored).
No operation at all is the I0 control: the output must be byte-identical to the base (checked by sha256).

Inputs are never written. The base file's sha256 is checked before anything else. The output is written as
<out>.partial and renamed when complete; an existing output is refused. With out=None the output is only hashed
(I0 on a large file without using disk). Optional backup: the original bytes of every rewritten tensor, so that
`rollback` rebuilds the base from a variant and checks its sha256.

Use on real checkpoints is refused unless allow_real=True (base files above 1 GiB): as of 2026-11-16 the owner
has authorised this tool only on synthetic models. Tested in phase4/tests/test_gguf_patch.py (level S).
"""
from __future__ import annotations

import ctypes
import hashlib
import json
import struct
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/llama.cpp-p3/gguf-py"))
from gguf.constants import GGML_QUANT_SIZES, GGMLQuantizationType  # noqa: E402

LIB = ROOT / "tools/llama.cpp-p3/build/bin/libggml-base.so"
REAL_LIMIT = 1 << 30
MATRIX = {"gate": "ffn_gate_exps", "up": "ffn_up_exps", "down": "ffn_down_exps"}
_SCALAR = {0: 1, 1: 1, 2: 2, 3: 2, 4: 4, 5: 4, 6: 4, 7: 1, 10: 8, 11: 8, 12: 8}


class PatchError(Exception):
    pass


# ----------------------------------------------------------------------------------------------- raw GGUF layout
@dataclass
class Tensor:
    name: str
    dims: tuple[int, ...]          # ggml order: dims[0] is the row length, the last is the expert axis
    type: int
    offset: int                    # relative to the data section
    nbytes: int


@dataclass
class Layout:
    path: Path
    kv_end: int                    # header + key/value section, copied verbatim
    alignment: int
    data_start: int
    tensors: list[Tensor] = field(default_factory=list)
    size: int = 0


def nbytes_of(dims, qtype: int) -> int:
    blk, size = GGML_QUANT_SIZES[GGMLQuantizationType(qtype)]
    n = int(np.prod(dims))
    if dims[0] % blk:
        raise PatchError(f"row length {dims[0]} not a multiple of the block size {blk}")
    return n // blk * size


def parse(path: Path) -> Layout:
    buf = np.memmap(path, dtype=np.uint8, mode="r")
    pos = 0

    def take(fmt):
        nonlocal pos
        n = struct.calcsize(fmt)
        v = struct.unpack_from(fmt, buf, pos)
        pos += n
        return v if len(v) > 1 else v[0]

    def string():
        nonlocal pos
        n = take("<Q")
        s = bytes(buf[pos:pos + n]).decode("utf-8")
        pos += n
        return s

    def skip(vt):
        nonlocal pos
        if vt in _SCALAR:
            pos += _SCALAR[vt]
        elif vt == 8:
            n = take("<Q")           # read first: `pos += take()` would use the position before the read
            pos += n
        elif vt == 9:
            at, n = take("<I"), take("<Q")
            if at in _SCALAR:
                pos += _SCALAR[at] * n
            else:
                for _ in range(n):
                    skip(at)
        else:
            raise PatchError(f"unknown value type {vt}")

    if bytes(buf[:4]) != b"GGUF":
        raise PatchError("not a GGUF file")
    pos = 4
    version, n_t, n_kv = take("<I"), take("<Q"), take("<Q")
    if version != 3:
        raise PatchError(f"GGUF version {version} not supported")
    align = 32
    for _ in range(n_kv):
        key, vt = string(), take("<I")
        if key == "general.alignment":
            if vt != 4:
                raise PatchError("general.alignment is not u32")
            align = take("<I")
        else:
            skip(vt)
    kv_end = pos
    ts = []
    for _ in range(n_t):
        name, nd = string(), take("<I")
        dims = tuple(take("<Q") for _ in range(nd)) if nd else ()
        dims = dims if isinstance(dims, tuple) else (dims,)
        ty, off = take("<I"), take("<Q")
        ts.append(Tensor(name, dims, ty, off, nbytes_of(dims, ty)))
    data_start = -(-pos // align) * align
    return Layout(Path(path), kv_end, align, data_start, ts, int(buf.shape[0]))


def parse_data_start_ok(lay: Layout) -> bool:
    """The data section starts at the first aligned position after the tensor infos, and every tensor ends inside
    the file."""
    return all(lay.data_start + t.offset + t.nbytes <= lay.size for t in lay.tensors)


def tensor_info_bytes(ts: list[Tensor]) -> bytes:
    out = bytearray()
    for t in ts:
        nb = t.name.encode()
        out += struct.pack("<Q", len(nb)) + nb + struct.pack("<I", len(t.dims))
        out += b"".join(struct.pack("<Q", d) for d in t.dims)
        out += struct.pack("<IQ", t.type, t.offset)
    return bytes(out)


# ----------------------------------------------------------------------------------------------- quantisation
class Quantiser:
    def __init__(self, lib: Path = LIB):
        self.path = Path(lib)
        self.lib = ctypes.CDLL(str(self.path))
        f = self.lib.ggml_quantize_chunk
        f.restype = ctypes.c_size_t
        f.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int64, ctypes.c_int64, ctypes.c_int64,
                      ctypes.c_void_p]

    def encode(self, w: np.ndarray, qtype: int) -> bytes:
        t = GGMLQuantizationType(qtype)
        if t == GGMLQuantizationType.F32:
            return np.ascontiguousarray(w, dtype=np.float32).tobytes()
        rows, n = w.shape
        src = np.ascontiguousarray(w, dtype=np.float32)
        dst = np.zeros(nbytes_of((n, rows), qtype), dtype=np.uint8)
        got = self.lib.ggml_quantize_chunk(int(t), src.ctypes.data, dst.ctypes.data, 0, rows, n, None)
        if got != dst.size:
            raise PatchError(f"quantiser wrote {got} bytes, expected {dst.size}")
        return dst.tobytes()


def decode(raw: np.ndarray, qtype: int, rows: int, cols: int) -> np.ndarray:
    from gguf.quants import dequantize
    t = GGMLQuantizationType(qtype)
    if t == GGMLQuantizationType.F32:
        return raw.view(np.float32).reshape(rows, cols).copy()
    return dequantize(raw.reshape(rows, -1), t).astype(np.float32).reshape(rows, cols)


def sha256_file(path: Path, block: int = 1 << 24) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while b := fh.read(block):
            h.update(b)
    return h.hexdigest()


# ----------------------------------------------------------------------------------------------- plan
def _plan(lay: Layout, spec: dict) -> dict[str, dict]:
    """tensor name -> {op, matrix, layer, target, experts}; validates the spec against the file."""
    names = {t.name: t for t in lay.tensors}
    plan = {}
    for op in spec.get("ops", []):
        mode = op.get("mode")
        if mode not in ("delta", "requant"):
            raise PatchError(f"unknown mode {mode!r}")
        L, target = int(op["layer"]), GGMLQuantizationType[op["target_type"]]
        for m in op.get("matrices", ("gate", "up", "down")):
            name = f"blk.{L}.{MATRIX[m]}.weight"
            if name not in names:
                raise PatchError(f"{name} not in the base file")
            if name in plan:
                raise PatchError(f"{name} appears in two operations")
            t = names[name]
            n_exp = t.dims[-1]
            ex = op.get("experts", "all")
            sel = list(range(n_exp)) if ex == "all" else sorted({int(e) for e in ex})
            if any(e < 0 or e >= n_exp for e in sel):
                raise PatchError(f"{name}: expert index outside 0..{n_exp - 1}")
            if mode == "requant" and len(sel) != n_exp:
                raise PatchError("requant (C8) applies to every expert of a matrix")
            if len(sel) != n_exp and not op.get("allow_reencode_unmodified", False):
                raise PatchError(f"{name}: {n_exp - len(sel)} unselected experts would be re-encoded (not "
                                 "bit-identical); set allow_reencode_unmodified only with the owner's approval")
            if mode == "delta" and "lam" not in op:
                raise PatchError("delta needs lam")
            plan[name] = {"mode": mode, "matrix": m, "layer": L, "target": int(target), "experts": sel,
                          "lam": float(op.get("lam", 0.0))}
    return plan


def _new_layout(lay: Layout, plan: dict) -> list[Tensor]:
    """Same names, dims and data order; new types, sizes and offsets (alignment as in the base)."""
    new = []
    for t in lay.tensors:
        ty = plan[t.name]["target"] if t.name in plan else t.type
        new.append(Tensor(t.name, t.dims, ty, 0, nbytes_of(t.dims, ty)))
    off = 0
    for i in sorted(range(len(lay.tensors)), key=lambda i: lay.tensors[i].offset):
        off = -(-off // lay.alignment) * lay.alignment
        new[i].offset = off
        off += new[i].nbytes
    return new


class _Sink:
    """File (written as .partial) or hash only."""

    def __init__(self, out: Path | None):
        self.h = hashlib.sha256()
        self.n = 0
        self.out, self.fh = out, None
        if out is not None:
            self.tmp = out.with_name(out.name + ".partial")
            if out.exists() or self.tmp.exists():
                raise PatchError(f"{out} or its .partial exists")
            self.fh = open(self.tmp, "xb")

    def write(self, b) -> None:
        b = bytes(b)
        self.h.update(b)
        self.n += len(b)
        if self.fh:
            self.fh.write(b)

    def close(self, ok: bool) -> None:
        if self.fh:
            self.fh.close()
            if ok:
                self.tmp.rename(self.out)
            else:
                self.tmp.rename(self.tmp.with_name(self.tmp.name + ".failed"))


# ----------------------------------------------------------------------------------------------- build
def build(spec: dict, out: Path | None, donor=None, reference=None, backup_dir: Path | None = None,
          quantiser: Quantiser | None = None, allow_real: bool = False, restore: dict | None = None) -> dict:
    """donor / reference: objects with .matrix(layer, expert, 'gate'|'up'|'down') -> float32 [rows, cols], in the
    GGUF row orientation (gate/up [ffn, hidden], down [hidden, ffn]). restore: {tensor: (type, raw bytes)} (rollback).
    Returns the manifest, also written to <out>.patch.json when out is given."""
    base = Path(spec["base"])
    if base.stat().st_size > REAL_LIMIT and not allow_real:
        raise PatchError("base file above 1 GiB: real checkpoints need the owner's authorisation (allow_real)")
    got = sha256_file(base)
    if got != spec["base_sha256"]:
        raise PatchError(f"base sha256 {got} differs from the expected {spec['base_sha256']}")
    lay = parse(base)
    if [t.offset for t in _new_layout(lay, {})] != [t.offset for t in lay.tensors] or \
            parse_data_start_ok(lay) is False:
        raise PatchError("the base's data layout does not follow its own alignment: byte identity of untouched "
                         "tensors could not be guaranteed")
    plan = _plan(lay, spec)
    if plan and any(p["mode"] == "delta" for p in plan.values()) and (donor is None or reference is None):
        raise PatchError("delta operations need donor and reference sources")
    restore = restore or {}
    new = _new_layout(lay, {**plan, **{k: {"target": v[0]} for k, v in restore.items()}})
    q = quantiser or (Quantiser() if plan else None)
    src = np.memmap(base, dtype=np.uint8, mode="r")
    if backup_dir is not None:
        backup_dir = Path(backup_dir)
        backup_dir.mkdir(parents=True, exist_ok=False)
    man = {"tool": "qwse_p4.gguf_patch", "tool_sha256": sha256_file(Path(__file__)),
           "quantiser_lib": str(q.path) if q else None, "quantiser_lib_sha256": sha256_file(q.path) if q else None,
           "spec": spec, "spec_sha256": hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest(),
           "base_sha256": got, "sources": spec.get("sources"), "tensors": [], "backup": None}
    sink = _Sink(out)
    ok = False
    try:
        sink.write(src[:lay.kv_end])
        sink.write(tensor_info_bytes(new))
        sink.write(b"\0" * (lay.data_start - lay.kv_end - len(tensor_info_bytes(lay.tensors))))
        pos = 0
        order = sorted(range(len(new)), key=lambda i: new[i].offset)
        for i in order:
            t0, t1 = lay.tensors[i], new[i]
            sink.write(b"\0" * (t1.offset - pos))
            pos = t1.offset
            raw = src[lay.data_start + t0.offset: lay.data_start + t0.offset + t0.nbytes]
            rec = {"name": t0.name, "type_in": GGMLQuantizationType(t0.type).name,
                   "type_out": GGMLQuantizationType(t1.type).name, "changed": False}
            h = hashlib.sha256()
            if t0.name in restore:
                body = restore[t0.name][1]
                sink.write(body)
                h.update(body)
                rec["changed"] = "restored"
            elif t0.name not in plan:
                for a in range(0, t0.nbytes, 1 << 26):
                    chunk = raw[a:a + (1 << 26)]
                    sink.write(chunk)
                    h.update(bytes(chunk))
            else:
                p = plan[t0.name]
                if backup_dir is not None:
                    (backup_dir / f"{t0.name}.bin").write_bytes(bytes(raw))
                cols, rows, n_exp = t0.dims[0], t0.dims[1], t0.dims[-1]
                per_in = t0.nbytes // n_exp
                sel = set(p["experts"])
                rec.update({"changed": True, "mode": p["mode"], "lam": p["lam"], "experts_selected": len(sel),
                            "experts": []})
                for e in range(n_exp):
                    rin = raw[e * per_in:(e + 1) * per_in]
                    w = decode(np.asarray(rin), t0.type, rows, cols)
                    if p["mode"] == "delta" and e in sel:
                        w = w + p["lam"] * (donor.matrix(p["layer"], e, p["matrix"]) -
                                            reference.matrix(p["layer"], e, p["matrix"]))
                    body = q.encode(w, t1.type)
                    sink.write(body)
                    h.update(body)
                    rec["experts"].append({"e": e, "selected": e in sel,
                                           "sha256_in": hashlib.sha256(bytes(rin)).hexdigest(),
                                           "sha256_out": hashlib.sha256(body).hexdigest()})
            rec["sha256_out"] = h.hexdigest()
            man["tensors"].append(rec)
            pos += t1.nbytes
        end_in = lay.data_start + max(t.offset + t.nbytes for t in lay.tensors)
        sink.write(src[end_in:])                                       # trailing padding of the base, if any
        ok = True
    finally:
        sink.close(ok)
    man["output"] = str(out) if out else None
    man["output_sha256"], man["output_bytes"] = sink.h.hexdigest(), sink.n
    man["identical_to_base"] = man["output_sha256"] == got
    if backup_dir is not None:
        man["backup"] = {"dir": str(backup_dir), "files": {r["name"]: sha256_file(backup_dir / f"{r['name']}.bin")
                                                           for r in man["tensors"] if r["changed"] is True}}
    if out is not None:
        Path(str(out) + ".patch.json").write_text(json.dumps(man, indent=1))
    return man


def rollback(variant_manifest: dict, out: Path | None) -> dict:
    """Rebuild the base from a variant's base file and its backup, and check the base sha256. (The base file is
    never modified by build; this proves the backup alone suffices if the base were lost: the restore runs against
    the variant's layout through the same writer.)"""
    b = variant_manifest["backup"]
    if not b:
        raise PatchError("the variant was built without a backup")
    restore = {}
    for r in variant_manifest["tensors"]:
        if r["changed"] is True:
            p = Path(b["dir"]) / f"{r['name']}.bin"
            if sha256_file(p) != b["files"][r["name"]]:
                raise PatchError(f"backup {p} does not match its recorded sha256")
            restore[r["name"]] = (int(GGMLQuantizationType[r["type_in"]]), p.read_bytes())
    variant = Path(variant_manifest["output"])
    spec = {"base": str(variant), "base_sha256": variant_manifest["output_sha256"], "ops": []}
    man = build(spec, out, restore=restore, allow_real=False)
    man["rollback_matches_base"] = man["output_sha256"] == variant_manifest["base_sha256"]
    return man


def verify(base: Path, out: Path, man: dict) -> dict:
    """Independent re-read of base and output: header key/value bytes identical, tensor list identical, every
    unchanged tensor byte-identical, every changed tensor of the target type with the recorded per-expert hashes,
    and the output sha256 as recorded."""
    lb, lo = parse(base), parse(out)
    sb, so = np.memmap(base, dtype=np.uint8, mode="r"), np.memmap(out, dtype=np.uint8, mode="r")
    problems = []
    if bytes(sb[:lb.kv_end]) != bytes(so[:lo.kv_end]):
        problems.append("header key/value section differs")
    if [(t.name, t.dims) for t in lb.tensors] != [(t.name, t.dims) for t in lo.tensors]:
        problems.append("tensor list differs")
    recs = {r["name"]: r for r in man["tensors"]}
    for a, b in zip(lb.tensors, lo.tensors):
        ra = sb[lb.data_start + a.offset: lb.data_start + a.offset + a.nbytes]
        rb = so[lo.data_start + b.offset: lo.data_start + b.offset + b.nbytes]
        if b.offset % lo.alignment:
            problems.append(f"{b.name}: offset not aligned")
        r = recs[a.name]
        if not r["changed"]:
            if a.type != b.type or not np.array_equal(ra, rb):
                problems.append(f"{a.name}: unchanged tensor differs")
            continue
        if GGMLQuantizationType(b.type).name != r["type_out"]:
            problems.append(f"{a.name}: type {GGMLQuantizationType(b.type).name} != {r['type_out']}")
        if r["changed"] == "restored":
            if hashlib.sha256(bytes(rb)).hexdigest() != r["sha256_out"]:
                problems.append(f"{a.name}: restored tensor differs from the manifest")
            continue
        per = b.nbytes // b.dims[-1]
        for x in r["experts"]:
            if hashlib.sha256(bytes(rb[x["e"] * per:(x["e"] + 1) * per])).hexdigest() != x["sha256_out"]:
                problems.append(f"{a.name}: expert {x['e']} differs from the manifest")
                break
    if sha256_file(out) != man["output_sha256"]:
        problems.append("output sha256 differs from the manifest")
    return {"ok": not problems, "problems": problems}
