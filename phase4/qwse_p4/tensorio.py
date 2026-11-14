"""Read single tensors, or slices along the first axis (one expert of a fused expert tensor), from safetensors
files without loading the checkpoint: memory-mapped locally, HTTP range requests on the Hugging Face Hub.

Only numpy and requests. BF16 is decoded by shifting into float32 (exact). Every read checks the byte span
against the header and the dtype size.
"""
from __future__ import annotations

import json
import struct
from dataclasses import dataclass
from pathlib import Path

import numpy as np

DTYPE = {"F32": (np.float32, 4), "F16": (np.float16, 2), "BF16": (None, 2), "I8": (np.int8, 1), "U8": (np.uint8, 1),
         "I32": (np.int32, 4), "I64": (np.int64, 8), "F64": (np.float64, 8)}


def bf16_to_f32(raw: np.ndarray) -> np.ndarray:
    return (raw.astype(np.uint32) << 16).view(np.float32)


def decode(buf: bytes | memoryview | np.ndarray, dtype: str, shape: list[int]) -> np.ndarray:
    if dtype not in DTYPE:
        raise ValueError(f"unsupported dtype {dtype}")
    np_t, size = DTYPE[dtype]
    a = np.frombuffer(buf, dtype=np.uint16 if dtype == "BF16" else np_t)
    if a.size != int(np.prod(shape)):
        raise ValueError(f"size mismatch: {a.size} elements for shape {shape}")
    a = bf16_to_f32(a) if dtype == "BF16" else a.astype(np.float32)
    return a.reshape(shape)


@dataclass
class TensorRef:
    name: str
    dtype: str
    shape: list[int]
    start: int  # absolute byte offset in the file
    end: int
    file: str

    def row_span(self, i: int, n: int = 1) -> tuple[int, int, list[int]]:
        """Byte span of rows [i, i+n) along axis 0 and the resulting shape."""
        if not 0 <= i < self.shape[0] or n < 1 or i + n > self.shape[0]:
            raise IndexError(f"{self.name}: rows {i}..{i + n} outside {self.shape[0]}")
        size = DTYPE[self.dtype][1]
        row = size * int(np.prod(self.shape[1:])) if len(self.shape) > 1 else size
        if (self.end - self.start) != row * self.shape[0]:
            raise ValueError(f"{self.name}: header span does not match shape and dtype")
        return self.start + i * row, self.start + (i + n) * row, [n, *self.shape[1:]]


def header_local(path: Path) -> dict[str, TensorRef]:
    with open(path, "rb") as fh:
        (n,) = struct.unpack("<Q", fh.read(8))
        h = json.loads(fh.read(n))
    h.pop("__metadata__", None)
    return {k: TensorRef(k, v["dtype"], v["shape"], 8 + n + v["data_offsets"][0], 8 + n + v["data_offsets"][1],
                         str(path)) for k, v in h.items()}


class LocalReader:
    """All *.safetensors files of a directory, memory-mapped on demand."""

    def __init__(self, directory: Path):
        self.refs: dict[str, TensorRef] = {}
        for f in sorted(Path(directory).glob("*.safetensors")):
            self.refs.update(header_local(f))
        if not self.refs:
            raise FileNotFoundError(f"no safetensors in {directory}")
        self._mm: dict[str, np.memmap] = {}

    def _map(self, file: str) -> np.memmap:
        if file not in self._mm:
            self._mm[file] = np.memmap(file, dtype=np.uint8, mode="r")
        return self._mm[file]

    def tensor(self, name: str) -> np.ndarray:
        r = self.refs[name]
        return decode(self._map(r.file)[r.start:r.end], r.dtype, r.shape)

    def rows(self, name: str, i: int, n: int = 1) -> np.ndarray:
        r = self.refs[name]
        a, b, shape = r.row_span(i, n)
        return decode(self._map(r.file)[a:b], r.dtype, shape)


class HubReader:
    """Tensors of a Hub repo at a fixed revision, fetched by byte range; headers from the inspector's JSON."""

    def __init__(self, arch_json: Path | dict, max_bytes: int = 256 * 2**20):
        d = json.loads(Path(arch_json).read_text()) if not isinstance(arch_json, dict) else arch_json
        if d.get("source") != "hf":
            raise ValueError("HubReader needs an inspector JSON of source 'hf'")
        self.repo, self.rev, self.max_bytes = d["repo"], d["revision"], max_bytes
        self.refs = {}
        for k, v in d["tensors"].items():
            if "offsets" not in v:
                raise ValueError("inspector JSON without byte offsets: re-run the inspector")
            self.refs[k] = TensorRef(k, v["dtype"], v["shape"], v["offsets"][0], v["offsets"][1], v["file"])
        self.bytes_read = 0

    def _get(self, file: str, a: int, b: int) -> bytes:
        import requests
        if b - a > self.max_bytes:
            raise ValueError(f"refusing to fetch {(b - a) / 2**20:.0f} MiB in one read (max {self.max_bytes >> 20})")
        url = f"https://huggingface.co/{self.repo}/resolve/{self.rev}/{file}"
        r = requests.get(url, headers={"Range": f"bytes={a}-{b - 1}"}, timeout=300)
        r.raise_for_status()
        if len(r.content) != b - a:
            raise IOError(f"short read: {len(r.content)} of {b - a} bytes")
        self.bytes_read += b - a
        return r.content

    def tensor(self, name: str) -> np.ndarray:
        r = self.refs[name]
        return decode(self._get(r.file, r.start, r.end), r.dtype, r.shape)

    def rows(self, name: str, i: int, n: int = 1) -> np.ndarray:
        r = self.refs[name]
        a, b, shape = r.row_span(i, n)
        return decode(self._get(r.file, a, b), r.dtype, shape)
