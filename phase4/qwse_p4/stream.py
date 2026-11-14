"""qwse-stream: one-pass, tensor-at-a-time rebuild of a large safetensors MoE checkpoint into a NEW directory.

Operations (all closed-form, no training):
- expert pruning: keep a per-layer set of experts (uniform count per layer, as HF configs and llama.cpp need);
  fused tensors (experts.gate_up_proj [E,2F,H], experts.down_proj [E,H,F]) and the router (mlp.gate.weight [E,H])
  are sliced along axis 0; per-expert tensor layouts (experts.<e>.*) are renamed to the compact index;
- expert-level interpolation with a donor of the same lineage: W = T + lam_e (D - T) for each kept expert
  (lam per layer and expert; 0 = keep the target), router rows and shared tensors with their own lam;
- everything else is copied byte for byte.

Safety: sources are opened read-only (memory-mapped); the output directory must not exist; each output shard is
written through a streaming writer whose header is computed first, so no shard is ever held in RAM; sha256 of every
output file; `verify` re-reads the output and checks names, shapes, dtypes and sampled rows against the sources.
`plan` (dry run) lists the work and the disk space needed against the free space measured now.

  python -m qwse_p4.stream plan  spec.json
  python -m qwse_p4.stream run   spec.json
  python -m qwse_p4.stream verify spec.json

spec.json:
{ "target": "dir", "donor": "dir or null", "output": "new dir",
  "keep": {"<layer>": [expert ids...]} | null,       # null = no pruning
  "lam_expert": 0.0 | {"<layer>": {"<expert>": lam}}, "lam_router": 0.0, "lam_shared": 0.0,
  "include_mtp": false,                               # MTP layer experts: kept whole unless true
  "max_chunk_mib": 256, "margin": 0.05 }
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import struct
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from . import safetensors_io as sio
from .tensorio import DTYPE, TensorRef, decode, header_local

FUSED = re.compile(r"^(?P<pre>.*\.layers\.(?P<L>\d+)\.mlp\.)experts\.(?P<kind>gate_up_proj|down_proj)$")
PEREXP = re.compile(r"^(?P<pre>.*\.layers\.(?P<L>\d+)\.mlp\.)experts\.(?P<e>\d+)\.(?P<rest>.+)$")
ROUTER = re.compile(r"^(?P<pre>.*\.layers\.(?P<L>\d+)\.mlp\.)gate\.weight$")
MTP = re.compile(r"(^|\.)mtp\.")


class StreamError(Exception):
    pass


# ---------------------------------------------------------------- streaming writer

class StreamWriter:
    """Writes a safetensors file whose tensor list is known in advance; data arrive tensor by tensor."""

    def __init__(self, path: Path, specs: list[tuple[str, str, list[int]]], metadata: dict | None = None):
        if Path(path).exists():
            raise FileExistsError(path)
        self.path, self.specs = Path(path), sorted(specs)
        header, off = {}, 0
        self.expect = {}
        for name, dt, shape in self.specs:
            n = DTYPE[dt][1] * int(np.prod(shape))
            header[name] = {"dtype": dt, "shape": list(shape), "data_offsets": [off, off + n]}
            self.expect[name] = n
            off += n
        if metadata:
            header["__metadata__"] = {k: str(v) for k, v in metadata.items()}
        hb = json.dumps(header, separators=(",", ":")).encode()
        hb += b" " * ((8 - len(hb) % 8) % 8)
        self.fh = open(self.path, "xb")
        self.sha = hashlib.sha256()
        self._w(struct.pack("<Q", len(hb)) + hb)
        self.order = [s[0] for s in self.specs]
        self.i, self.cur, self.written = 0, None, 0

    def _w(self, b: bytes):
        self.fh.write(b)
        self.sha.update(b)

    def begin(self, name: str):
        if self.cur is not None:
            raise StreamError(f"{self.cur} not finished")
        if self.i >= len(self.order) or self.order[self.i] != name:
            raise StreamError(f"expected {self.order[self.i] if self.i < len(self.order) else 'end'}, got {name}")
        self.cur, self.written = name, 0

    def write(self, b: bytes):
        self.written += len(b)
        if self.written > self.expect[self.cur]:
            raise StreamError(f"{self.cur}: more bytes than its shape")
        self._w(b)

    def end(self):
        if self.written != self.expect[self.cur]:
            raise StreamError(f"{self.cur}: wrote {self.written} of {self.expect[self.cur]} bytes")
        self.cur, self.i = None, self.i + 1

    def abort(self):
        """Close and mark an unfinished file (kept for inspection, never mistaken for a result)."""
        if not self.fh.closed:
            self.fh.close()
            self.path.rename(self.path.with_suffix(self.path.suffix + ".partial"))

    def close(self) -> str:
        if self.i != len(self.order):
            raise StreamError(f"{len(self.order) - self.i} tensors missing")
        self.fh.close()
        return self.sha.hexdigest()


# ---------------------------------------------------------------- planning

@dataclass
class Item:
    out_name: str
    src: TensorRef
    out_shape: list[int]
    kind: str                       # copy | rows | merge_rows | merge_whole
    rows: list[int] | None = None   # source rows (experts) to keep, in output order
    layer: int | None = None
    donor: TensorRef | None = None
    lam: float | dict | None = None


@dataclass
class Plan:
    spec: dict
    shards: dict[str, list[Item]] = field(default_factory=dict)
    problems: list[str] = field(default_factory=list)
    n_experts_out: int | None = None
    n_experts_in: dict = field(default_factory=dict)   # layer -> experts in the target


def _refs(d: Path) -> dict[str, TensorRef]:
    refs = {}
    files = sorted(Path(d).glob("*.safetensors"))
    if not files:
        raise StreamError(f"no safetensors in {d}")
    for f in files:
        refs.update(header_local(f))
    return refs


def _lam_for(spec, L, e):
    le = spec.get("lam_expert", 0.0)
    if isinstance(le, dict):
        return float(le.get(str(L), {}).get(str(e), 0.0))
    return float(le)


def make_plan(spec: dict) -> Plan:
    p = Plan(spec)
    tgt = _refs(Path(spec["target"]))
    don = _refs(Path(spec["donor"])) if spec.get("donor") else None
    keep = {int(k): sorted(set(v)) for k, v in (spec.get("keep") or {}).items()}
    if keep:
        counts = {len(v) for v in keep.values()}
        if len(counts) != 1:
            p.problems.append(f"non-uniform expert counts per layer {sorted(counts)}: configs need one count")
        p.n_experts_out = counts.pop() if len(counts) == 1 else None
    for name, ref in tgt.items():
        mtp = bool(MTP.search(name))
        m_f, m_e, m_r = FUSED.match(name), PEREXP.match(name), ROUTER.match(name)
        L = int((m_f or m_e or m_r).group("L")) if (m_f or m_e or m_r) else None
        prune = keep and L is not None and not (mtp and not spec.get("include_mtp")) and L in keep
        if m_r and not mtp:
            p.n_experts_in[L] = ref.shape[0]
        if keep and L is not None and L not in keep and not mtp and (m_f or m_r or m_e):
            p.problems.append(f"layer {L} has experts but no keep list")
        dref = don.get(name) if don else None
        if don is not None and dref is None:
            p.problems.append(f"donor lacks {name}")
        if dref is not None and (dref.shape != ref.shape or dref.dtype != ref.dtype):
            p.problems.append(f"{name}: donor {dref.dtype}{dref.shape} vs target {ref.dtype}{ref.shape}")
            dref = None
        if m_e and prune:
            e = int(m_e.group("e"))
            if e not in keep[L]:
                continue
            new = f"{m_e.group('pre')}experts.{keep[L].index(e)}.{m_e.group('rest')}"
            lam = _lam_for(spec, L, e) if dref is not None else 0.0
            it = Item(new, ref, ref.shape, "merge_whole" if lam else "copy", None, L, dref, lam)
        elif (m_f or m_r) and (prune or dref is not None):
            rows = keep[L] if prune else list(range(ref.shape[0]))
            if prune and max(rows) >= ref.shape[0]:
                p.problems.append(f"{name}: expert {max(rows)} >= {ref.shape[0]}")
                continue
            lam = ({e: _lam_for(spec, L, e) for e in rows} if m_f else float(spec.get("lam_router", 0.0)))
            if dref is None or not (any(lam.values()) if isinstance(lam, dict) else lam):
                it = Item(name, ref, [len(rows), *ref.shape[1:]], "rows", rows, L)
            else:
                it = Item(name, ref, [len(rows), *ref.shape[1:]], "merge_rows", rows, L, dref, lam)
        else:
            lam = float(spec.get("lam_shared", 0.0)) if dref is not None else 0.0
            it = Item(name, ref, ref.shape, "merge_whole" if lam else "copy", None, L, dref, lam)
        p.shards.setdefault(Path(ref.file).name, []).append(it)
    return p


def out_bytes(p: Plan) -> int:
    return sum(DTYPE[i.src.dtype][1] * int(np.prod(i.out_shape)) for its in p.shards.values() for i in its)


def describe(p: Plan) -> dict:
    out = Path(p.spec["output"])
    probe = out.parent if not out.exists() else out
    while not probe.exists():
        probe = probe.parent
    free = shutil.disk_usage(probe).free
    need = out_bytes(p)
    margin = float(p.spec.get("margin", 0.05))
    kinds = {}
    for its in p.shards.values():
        for i in its:
            kinds[i.kind] = kinds.get(i.kind, 0) + 1
    src_bytes = sum(i.src.end - i.src.start for its in p.shards.values() for i in its)
    return {"output": str(out), "output_exists": out.exists(), "shards": len(p.shards), "tensors_by_kind": kinds,
            "source_bytes": src_bytes, "output_bytes": need, "free_bytes_now": free,
            "space_ok": need * (1 + margin) < free, "n_experts_out": p.n_experts_out, "problems": p.problems}


# ---------------------------------------------------------------- execution

class Source:
    def __init__(self):
        self.mm = {}

    def raw(self, ref: TensorRef, a: int | None = None, b: int | None = None) -> np.ndarray:
        if ref.file not in self.mm:
            self.mm[ref.file] = np.memmap(ref.file, dtype=np.uint8, mode="r")
        return self.mm[ref.file][ref.start if a is None else a: ref.end if b is None else b]


def _row_bytes(ref: TensorRef) -> int:
    return DTYPE[ref.dtype][1] * int(np.prod(ref.shape[1:]))


def _merge(t_raw, d_raw, dtype, shape, lam):
    t, d = decode(bytes(t_raw), dtype, shape), decode(bytes(d_raw), dtype, shape)
    return sio.encode(t + lam * (d - t), dtype)


def write_item(w: StreamWriter, it: Item, src: Source, chunk: int):
    w.begin(it.out_name)
    if it.kind == "copy":
        for a in range(it.src.start, it.src.end, chunk):
            w.write(bytes(src.raw(it.src, a, min(a + chunk, it.src.end))))
    elif it.kind == "merge_whole":
        w.write(_merge(src.raw(it.src), src.raw(it.donor), it.src.dtype, it.src.shape, float(it.lam)))
    else:
        rb = _row_bytes(it.src)
        per = max(1, chunk // rb)
        for j in range(0, len(it.rows), per):
            blk = it.rows[j:j + per]
            for e in blk:
                a = it.src.start + e * rb
                if it.kind == "rows":
                    w.write(bytes(src.raw(it.src, a, a + rb)))
                    continue
                lam = it.lam[e] if isinstance(it.lam, dict) else it.lam
                if not lam:
                    w.write(bytes(src.raw(it.src, a, a + rb)))
                    continue
                da = it.donor.start + e * rb
                w.write(_merge(src.raw(it.src, a, a + rb), src.raw(it.donor, da, da + rb), it.src.dtype,
                               it.src.shape[1:], float(lam)))
    w.end()


SHA_CACHE = Path.home() / ".cache/qwse/sha256_cache.json"


def source_sha256(path: Path) -> str:
    """sha256 of a source file, cached by (real path, size, mtime) so a 72 GB checkpoint is hashed once."""
    st = Path(path).stat()
    key = f"{Path(path).resolve()}|{st.st_size}|{st.st_mtime_ns}"
    try:
        cache = json.loads(SHA_CACHE.read_text())
    except (OSError, ValueError):
        cache = {}
    if key not in cache:
        cache[key] = sio.sha256_file(Path(path))
        SHA_CACHE.parent.mkdir(parents=True, exist_ok=True)
        tmp = SHA_CACHE.with_suffix(".tmp")
        tmp.write_text(json.dumps(cache, indent=0))
        tmp.replace(SHA_CACHE)
    return cache[key]


def _spec_id(spec: dict) -> str:
    return hashlib.sha256(json.dumps({k: v for k, v in spec.items() if k != "resume"}, sort_keys=True).encode()).hexdigest()


def run(spec: dict) -> dict:
    """Build the output. With spec["resume"] = true an interrupted run of the SAME spec continues: shards already
    completed (recorded in STREAM_PROGRESS.json with their sha256, and still matching) are kept, partial ones are
    rebuilt. Anything else in an existing output directory is an error."""
    p = make_plan(spec)
    info = describe(p)
    if p.problems:
        raise StreamError("; ".join(p.problems[:10]))
    out = Path(spec["output"])
    prog_f = out / "STREAM_PROGRESS.json"
    done: dict[str, str] = {}
    if out.exists():
        if not spec.get("resume") or not prog_f.is_file():
            raise StreamError(f"{out} exists (set \"resume\": true to continue an interrupted run of this spec)")
        prog = json.loads(prog_f.read_text())
        if prog["spec_id"] != _spec_id(spec):
            raise StreamError("the existing output was made from a different spec: refusing to mix them")
        for shard, sha in prog["done"].items():
            if (out / shard).is_file() and sio.sha256_file(out / shard) == sha:
                done[shard] = sha
        for f in list(out.glob("*.partial")) + [out / "FAILED"]:
            if f.exists():
                f.rename(f.with_name(f.name + f".stale{len(list(out.glob(f.name + '.stale*')))}"))
        for shard in p.shards:
            if shard not in done and (out / shard).exists():
                (out / shard).rename(out / (shard + ".unverified"))
    else:
        need = info["output_bytes"] * (1 + float(spec.get("margin", 0.05)))
        if need >= info["free_bytes_now"]:
            raise StreamError(f"need {need / 2**30:.1f} GiB, free {info['free_bytes_now'] / 2**30:.1f}")
        out.mkdir(parents=True)
    sources = {}
    for d in filter(None, [spec.get("target"), spec.get("donor")]):
        for f in sorted(Path(d).glob("*.safetensors")):
            sources[str(f)] = source_sha256(f)
    prog = {"spec_id": _spec_id(spec), "sources_sha256": sources, "done": done}
    prog_f.write_text(json.dumps(prog, indent=1))
    src = Source()
    chunk = int(spec.get("max_chunk_mib", 256)) * 2**20
    for shard, items in sorted(p.shards.items()):
        if shard in done:
            continue
        w = StreamWriter(out / shard, [(i.out_name, i.src.dtype, i.out_shape) for i in items],
                         {"qwse_stream": "see STREAM_MANIFEST.json"})
        try:
            for it in sorted(items, key=lambda i: i.out_name):
                write_item(w, it, src, chunk)
            done[shard] = w.close()
        except BaseException:
            w.abort()
            (out / "FAILED").write_text(f"interrupted while writing {shard}; resume with the same spec\n")
            raise
        prog["done"] = done
        tmp = prog_f.with_suffix(".tmp")
        tmp.write_text(json.dumps(prog, indent=1))
        tmp.replace(prog_f)                       # progress is updated atomically after each shard
    tgt = Path(spec["target"])
    _write_config(tgt, out, p.n_experts_out)
    for extra in ("tokenizer.json", "tokenizer_config.json", "chat_template.jinja", "generation_config.json",
                  "preprocessor_config.json", "processor_config.json", "LICENSE"):
        if (tgt / extra).is_file() and not (out / extra).exists():
            shutil.copy2(tgt / extra, out / extra)
    man = {"spec": {k: v for k, v in spec.items() if k != "resume"}, "spec_id": _spec_id(spec), "plan": info,
           "sources_sha256": sources, "files_sha256": done,
           "expert_map": {str(L): v for L, v in (spec.get("keep") or {}).items()},
           "removed": {str(L): sorted(set(range(p.n_experts_in.get(int(L), 0))) - set(v))
                       for L, v in (spec.get("keep") or {}).items()}}
    (out / "STREAM_MANIFEST.json").write_text(json.dumps(man, indent=1))
    return man


def _write_config(tgt: Path, out: Path, n_exp: int | None):
    if not (tgt / "config.json").is_file():
        return
    cfg = json.loads((tgt / "config.json").read_text())
    if n_exp is not None:
        for c in (cfg, cfg.get("text_config", {})):
            for k in ("num_experts", "num_local_experts", "n_routed_experts"):
                if k in c:
                    if c.get("num_experts_per_tok", 0) > n_exp:
                        raise StreamError("fewer experts kept than experts per token")
                    c[k] = n_exp
    (out / "config.json").write_text(json.dumps(cfg, indent=2))


def verify(spec: dict, samples: int = 3, seed: int = 0) -> dict:
    """Re-read the output: every planned tensor present with the planned shape and dtype, file hashes as recorded,
    and for sampled rows the bytes (copy/rows) or values (merges) equal to what the sources give."""
    p = make_plan(spec)
    out = Path(spec["output"])
    man = json.loads((out / "STREAM_MANIFEST.json").read_text())
    rng = np.random.default_rng(seed)
    src = Source()
    bad = []
    for shard, items in p.shards.items():
        f = out / shard
        if sio.sha256_file(f) != man["files_sha256"][shard]:
            bad.append(f"{shard}: sha256 differs from the manifest")
        hdr = header_local(f)
        mm = np.memmap(f, dtype=np.uint8, mode="r")
        for it in items:
            r = hdr.get(it.out_name)
            if r is None or r.shape != it.out_shape or r.dtype != it.src.dtype:
                bad.append(f"{it.out_name}: missing or wrong shape/dtype")
                continue
            if it.kind in ("rows", "merge_rows"):
                rb = _row_bytes(it.src)
                for j in rng.choice(len(it.rows), size=min(samples, len(it.rows)), replace=False):
                    e = it.rows[j]
                    got = bytes(mm[r.start + j * rb: r.start + (j + 1) * rb])
                    a = it.src.start + e * rb
                    lam = (it.lam[e] if isinstance(it.lam, dict) else it.lam) if it.kind == "merge_rows" else 0
                    want = bytes(src.raw(it.src, a, a + rb)) if not lam else _merge(
                        src.raw(it.src, a, a + rb), src.raw(it.donor, it.donor.start + e * rb, it.donor.start + (e + 1) * rb),
                        it.src.dtype, it.src.shape[1:], float(lam))
                    if got != want:
                        bad.append(f"{it.out_name}: row {j} (source expert {e}) differs")
            elif it.kind == "copy" and (r.end - r.start) <= 64 * 2**20:
                if bytes(mm[r.start:r.end]) != bytes(src.raw(it.src)):
                    bad.append(f"{it.out_name}: copy differs")
    return {"ok": not bad, "problems": bad}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="qwse-stream")
    ap.add_argument("cmd", choices=["plan", "run", "verify"])
    ap.add_argument("spec", type=Path)
    a = ap.parse_args(argv)
    spec = json.loads(a.spec.read_text())
    if a.cmd == "plan":
        print(json.dumps(describe(make_plan(spec)), indent=1))
        return 0
    if a.cmd == "run":
        m = run(spec)
        print(json.dumps(m["files_sha256"], indent=1))
        return 0
    r = verify(spec)
    print(json.dumps(r, indent=1))
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
