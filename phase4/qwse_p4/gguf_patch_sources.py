"""Donor and reference sources for qwse_p4.gguf_patch (Phase 4, t1a-spec-v2, authorised 2026-11-17 on synthetic data).

gguf_patch.build() needs two objects with `.matrix(layer, expert, m)` -> float32 [rows, cols] in the GGUF row
orientation (gate/up [ffn, hidden], down [hidden, ffn]). This module provides them for Hugging Face safetensors
checkpoints in the fused Qwen3.5/3.6-MoE layout:

    model.language_model.layers.{L}.mlp.experts.gate_up_proj   [E, 2F, H]   gate = rows 0..F-1, up = rows F..2F-1
    model.language_model.layers.{L}.mlp.experts.down_proj      [E, H, F]

gguf_patch.py itself is frozen in t1a-spec-v1/v2 and is not changed; this module only feeds it.

Reading:
- every shard's header is parsed and validated (length bound, JSON, dtypes, offsets inside the data area and the
  file, no overlap, span = elements x dtype size); a tensor name present in two shards is refused; an index file,
  if given, must agree with the headers;
- `matrix()` reads ONLY the byte span of one expert (one row of the fused tensor), never a whole tensor or shard;
  gate and up come from one read of the gate_up row (one expert kept in cache), down from another;
- BF16/F16/F32 are decoded exactly to float32; NaN or infinite values are refused;
- every read is logged (file, byte range, bytes, sha256 of the raw bytes) and counted;
- two byte backends: `LocalFiles` (os.pread on local shards) and `HubRange` (HTTP Range on a pinned revision,
  refused unless the server answers 206 with exactly the requested length, so no shard can be downloaded by
  accident; its HTTP function is injectable, and the tests use a fake one).

`pair(donor, reference, layers)` checks, before any build, that both sources hold every needed tensor with the same
shape and dtype (or refuses), and returns them ready for gguf_patch.build(donor=..., reference=...).
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import struct
from collections import OrderedDict
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .tensorio import DTYPE, decode

PREFIX = "model.language_model.layers.{L}.mlp.experts."
FLOAT_DTYPES = ("BF16", "F16", "F32")
MAX_HEADER = 100_000_000


class SourceError(Exception):
    pass


# ------------------------------------------------------------------------------------------------ byte backends
class LocalFiles:
    """Shards in a local directory; reads exact byte ranges with os.pread."""

    def __init__(self, directory: Path):
        self.dir = Path(directory)
        self.files = sorted(p.name for p in self.dir.glob("*.safetensors"))
        if not self.files:
            raise SourceError(f"no .safetensors files in {self.dir}")

    def size(self, file: str) -> int:
        return (self.dir / file).stat().st_size

    def read(self, file: str, a: int, b: int) -> bytes:
        if a < 0 or b < a:
            raise SourceError(f"bad range {a}..{b}")
        fd = os.open(self.dir / file, os.O_RDONLY)
        try:
            out = os.pread(fd, b - a, a)
        finally:
            os.close(fd)
        if len(out) != b - a:
            raise SourceError(f"{file}: truncated read, {len(out)} of {b - a} bytes at {a}")
        return out


class HubRange:
    """Shards of a Hub repository at a pinned revision, by HTTP Range only. `get(url, headers)` must behave like a
    streamed requests.get (status_code, headers, raw.read(n), url, close()); injectable for tests.

    A response is accepted only if: status 206; `Content-Range: bytes a-(b-1)/size` exactly as requested, with the
    total equal to the declared file size; `Content-Length` = b - a; no content encoding (the bytes are read raw).
    Anything else is refused before the body is read. Network errors become SourceError. Every request is recorded
    in `http_log` (status, final URL host, Content-Range, bytes)."""

    def __init__(self, repo: str, revision: str, files: dict[str, int], get=None, base: str = "https://huggingface.co"):
        if len(revision) != 40 or any(c not in "0123456789abcdef" for c in revision):
            raise SourceError("a full 40-character lowercase hex revision is required")
        self.repo, self.rev, self.base = repo, revision, base
        self.sizes = dict(files)                       # file -> size (from the Hub tree), for bounds checks
        self.files = sorted(files)
        self.http_log: list[dict] = []
        if get is None:
            import requests

            def get(url, headers):
                return requests.get(url, headers=headers, stream=True, timeout=300)
        self._get = get

    def size(self, file: str) -> int:
        if file not in self.sizes:
            raise SourceError(f"{file}: not a declared file of {self.repo}@{self.rev}")
        return self.sizes[file]

    def read(self, file: str, a: int, b: int) -> bytes:
        size = self.size(file)
        if a < 0 or b <= a or b > size:
            raise SourceError(f"{file}: range {a}..{b} outside 0..{size} or empty")
        n = b - a
        url = f"{self.base}/{self.repo}/resolve/{self.rev}/{file}"
        try:
            r = self._get(url, {"Range": f"bytes={a}-{b - 1}", "Accept-Encoding": "identity"})
        except Exception as exc:  # noqa: BLE001 - every network failure is an explicit SourceError
            raise SourceError(f"{file}: request failed ({type(exc).__name__}: {exc})") from None
        try:
            h = {k.lower(): v for k, v in r.headers.items()}
            rec = {"file": file, "range": [a, b], "status": r.status_code, "content_range": h.get("content-range"),
                   "content_length": h.get("content-length"), "final_host": str(getattr(r, "url", url)).split("/")[2]
                   if "://" in str(getattr(r, "url", url)) else None, "bytes": 0}
            self.http_log.append(rec)
            want_cr = f"bytes {a}-{b - 1}/{size}"
            if r.status_code != 206:
                raise SourceError(f"{file}: status {r.status_code} instead of 206; nothing read")
            if h.get("content-range", "").strip() != want_cr:
                raise SourceError(f"{file}: Content-Range {h.get('content-range')!r} != {want_cr!r}; nothing read")
            if str(h.get("content-length", "")).strip() != str(n):
                raise SourceError(f"{file}: Content-Length {h.get('content-length')!r} != {n}; nothing read")
            if h.get("content-encoding", "identity").strip().lower() not in ("", "identity"):
                raise SourceError(f"{file}: content encoding {h.get('content-encoding')!r}; nothing read")
            try:
                body = r.raw.read(n)
            except Exception as exc:  # noqa: BLE001
                raise SourceError(f"{file}: reading the body failed ({type(exc).__name__}: {exc})") from None
        finally:
            close = getattr(r, "close", None)
            if close:
                close()
        if len(body) != n:
            raise SourceError(f"{file}: truncated body, {len(body)} of {n} bytes")
        rec["bytes"] = n
        return body


# ------------------------------------------------------------------------------------------------ headers
@dataclass
class Ref:
    name: str
    dtype: str
    shape: list[int]
    file: str
    start: int
    end: int

    def row(self, i: int) -> tuple[int, int, list[int]]:
        if not self.shape or self.shape[0] <= 0:
            raise SourceError(f"{self.name}: no rows (shape {self.shape})")
        if not 0 <= i < self.shape[0]:
            raise SourceError(f"{self.name}: row {i} outside 0..{self.shape[0] - 1}")
        per = (self.end - self.start) // self.shape[0]
        return self.start + i * per, self.start + (i + 1) * per, list(self.shape[1:])


def _no_duplicates(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise SourceError(f"duplicate key {k!r} in a safetensors header")
        out[k] = v
    return out


def _is_int(x) -> bool:
    return isinstance(x, int) and not isinstance(x, bool)


def parse_header(backend, file: str) -> tuple[dict[str, Ref], int]:
    """(tensors of the shard, header bytes read). Strict: integer shapes and offsets only, no duplicate keys."""
    size = backend.size(file)
    if size < 8:
        raise SourceError(f"{file}: shorter than 8 bytes")
    (n,) = struct.unpack("<Q", backend.read(file, 0, 8))
    if not 2 <= n <= MAX_HEADER or 8 + n > size:
        raise SourceError(f"{file}: implausible header length {n} (file {size} bytes)")
    try:
        h = json.loads(backend.read(file, 8, 8 + n), object_pairs_hook=_no_duplicates)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SourceError(f"{file}: malformed header JSON ({exc})") from None
    except SourceError as exc:
        raise SourceError(f"{file}: {exc}") from None
    if not isinstance(h, dict):
        raise SourceError(f"{file}: header is not an object")
    h.pop("__metadata__", None)
    data, refs, spans = 8 + n, {}, []
    for k, v in h.items():
        try:
            dt, shape, offs = v["dtype"], v["shape"], v["data_offsets"]
        except (KeyError, TypeError):
            raise SourceError(f"{file}: malformed entry for {k}") from None
        if not isinstance(shape, list) or not all(_is_int(x) for x in shape):
            raise SourceError(f"{file}: {k} shape {shape!r} is not a list of integers")
        if not isinstance(offs, list) or len(offs) != 2 or not all(_is_int(x) for x in offs):
            raise SourceError(f"{file}: {k} data_offsets {offs!r} are not two integers")
        a, b = offs
        if dt not in DTYPE:
            raise SourceError(f"{file}: {k} has unknown dtype {dt}")
        if any(x < 0 for x in shape) or not (0 <= a <= b):
            raise SourceError(f"{file}: {k} has a negative dimension or reversed offsets")
        if b - a != math.prod(shape) * DTYPE[dt][1]:              # exact integers: no overflow
            raise SourceError(f"{file}: {k} spans {b - a} bytes, shape {shape} x {dt} needs a different size")
        if data + b > size:
            raise SourceError(f"{file}: {k} ends at {data + b}, beyond the file ({size} bytes)")
        refs[k] = Ref(k, dt, shape, file, data + a, data + b)
        spans.append((a, b, k))
    spans.sort()
    for (a0, b0, k0), (a1, b1, k1) in zip(spans, spans[1:]):
        if a1 < b0:
            raise SourceError(f"{file}: {k0} and {k1} overlap")
    return refs, 8 + n


# ------------------------------------------------------------------------------------------------ source
@dataclass
class ExpertSafetensors:
    """`.matrix(L, e, m)` for gguf_patch from a fused-MoE safetensors checkpoint (local or Hub)."""
    backend: object
    label: str
    index: dict | None = None                         # parsed model.safetensors.index.json, optional
    refs: dict[str, Ref] = field(default_factory=dict)
    log: list[dict] = field(default_factory=list)
    bytes_read: int = 0                               # expert rows
    header_bytes: int = 0                             # shard headers (8-byte length + JSON)
    header_log: list[dict] = field(default_factory=list)
    max_read: int = 64 << 20                          # no single read may exceed this (one expert is ~6.3 MB)
    row_cache_bytes: int = 0                          # optional LRU of RAW rows (bytes, not decoded); 0 = off
    cache_hits: int = 0
    _cache: tuple | None = None
    _rows: OrderedDict = field(default_factory=OrderedDict)
    _rows_bytes: int = 0

    def __post_init__(self):
        for f in self.backend.files:
            refs, hb = parse_header(self.backend, f)
            self.header_bytes += hb
            self.header_log.append({"file": f, "bytes": hb})
            for k, r in refs.items():
                if k in self.refs:
                    raise SourceError(f"{self.label}: tensor {k} appears in {self.refs[k].file} and {f}")
                self.refs[k] = r
        if self.index is not None:
            wm = self.index.get("weight_map")
            if not isinstance(wm, dict):
                raise SourceError(f"{self.label}: index without weight_map")
            for k, f in wm.items():
                if k not in self.refs:
                    raise SourceError(f"{self.label}: index names {k} in {f}, absent from the headers")
                if self.refs[k].file != f:
                    raise SourceError(f"{self.label}: index puts {k} in {f}, the headers in {self.refs[k].file}")

    def _ref(self, L: int, kind: str) -> Ref:
        name = PREFIX.format(L=L) + kind
        if name not in self.refs:
            raise SourceError(f"{self.label}: missing tensor {name}")
        return self.refs[name]

    def _read_row(self, r: Ref, e: int) -> np.ndarray:
        if r.dtype not in FLOAT_DTYPES:                # refused before any byte is read
            raise SourceError(f"{self.label}: {r.name} has non-float dtype {r.dtype}")
        a, b, shape = r.row(e)
        if b - a > self.max_read:
            raise SourceError(f"{self.label}: a single read of {b - a} bytes exceeds the limit {self.max_read}")
        key = (r.name, e)
        if key in self._rows:                         # gguf_patch.build walks gate, then up, over all experts:
            raw = self._rows[key]                     # without this cache every gate_up row is read twice
            self._rows.move_to_end(key)
            self.cache_hits += 1
        else:
            raw = self.backend.read(r.file, a, b)
            self.bytes_read += len(raw)
            self.log.append({"tensor": r.name, "row": e, "file": r.file, "range": [a, b], "bytes": len(raw),
                             "sha256": hashlib.sha256(raw).hexdigest()})
            if 0 < len(raw) <= self.row_cache_bytes:
                self._rows[key] = raw
                self._rows_bytes += len(raw)
                while self._rows_bytes > self.row_cache_bytes:
                    _, old = self._rows.popitem(last=False)
                    self._rows_bytes -= len(old)
        w = decode(raw, r.dtype, shape)
        if not np.isfinite(w).all():
            raise SourceError(f"{self.label}: {r.name} expert {e} holds NaN or infinite values")
        w.setflags(write=False)                       # callers cannot alter the cached expert in place
        return w

    def shapes(self, L: int) -> dict:
        gu, dn = self._ref(L, "gate_up_proj"), self._ref(L, "down_proj")
        if len(gu.shape) != 3 or len(dn.shape) != 3 or gu.shape[1] % 2:
            raise SourceError(f"{self.label}: layer {L} expert tensors are not fused [E, 2F, H] / [E, H, F]")
        E, F2, H = gu.shape
        if dn.shape != [E, H, F2 // 2]:
            raise SourceError(f"{self.label}: layer {L} down_proj {dn.shape} does not match gate_up_proj {gu.shape}")
        return {"experts": E, "ffn": F2 // 2, "hidden": H, "dtype": (gu.dtype, dn.dtype)}

    def matrix(self, L: int, e: int, m: str) -> np.ndarray:
        if m in ("gate", "up"):
            if not (self._cache and self._cache[:2] == (L, e)):
                w = self._read_row(self._ref(L, "gate_up_proj"), e)
                f = w.shape[0] // 2
                self._cache = (L, e, w[:f], w[f:])
            return self._cache[2] if m == "gate" else self._cache[3]
        if m == "down":
            return self._read_row(self._ref(L, "down_proj"), e)
        raise SourceError(f"unknown matrix {m!r}")


def pair(donor: ExpertSafetensors, reference: ExpertSafetensors, layers, allow_dtype_mismatch: bool = False) -> dict:
    """Checks that donor and reference hold every needed tensor with equal shapes (and dtypes, unless allowed)."""
    out = {}
    for L in layers:
        sd, sr = donor.shapes(L), reference.shapes(L)
        if {k: sd[k] for k in ("experts", "ffn", "hidden")} != {k: sr[k] for k in ("experts", "ffn", "hidden")}:
            raise SourceError(f"layer {L}: donor {sd} and reference {sr} differ in shape")
        if sd["dtype"] != sr["dtype"] and not allow_dtype_mismatch:
            raise SourceError(f"layer {L}: dtype {sd['dtype']} (donor) vs {sr['dtype']} (reference)")
        out[L] = sd
    return out


def check_against_gguf(layout, sources: dict, layers) -> None:
    """The GGUF expert tensors (gguf_patch.parse layout) must match the sources: dims [H, F, E] / [F, H, E] in ggml
    order for gate/up and down."""
    t = {x.name: x for x in layout.tensors}
    for L in layers:
        s = sources[L]
        want = {"gate": (s["hidden"], s["ffn"], s["experts"]), "up": (s["hidden"], s["ffn"], s["experts"]),
                "down": (s["ffn"], s["hidden"], s["experts"])}
        for m, dims in want.items():
            name = f"blk.{L}.ffn_{m}_exps.weight"
            if name not in t:
                raise SourceError(f"GGUF has no {name}")
            if tuple(t[name].dims) != dims:
                raise SourceError(f"{name}: GGUF dims {t[name].dims} != {dims} from the sources")
