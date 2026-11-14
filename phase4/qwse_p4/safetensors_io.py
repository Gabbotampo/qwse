"""Minimal safetensors writer and BF16 encoder (numpy only), the inverse of qwse_p4.tensorio.

Round-to-nearest-even BF16 encoding, NaN preserved. Header keys sorted, 8-byte aligned data, as the format
requires. Used by the graft framework to write NEW files; never opens an existing file for writing.
"""
from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

import numpy as np

NP_OF = {"F32": np.float32, "F16": np.float16, "I32": np.int32, "I64": np.int64, "I8": np.int8, "U8": np.uint8}


def f32_to_bf16(x: np.ndarray) -> np.ndarray:
    u = np.ascontiguousarray(x, dtype=np.float32).view(np.uint32)
    nan = (u & 0x7FFFFFFF) > 0x7F800000
    r = ((u + 0x7FFF + ((u >> 16) & 1)) >> 16).astype(np.uint16)
    r[nan] = ((u[nan] >> 16) | 0x40).astype(np.uint16)  # quiet NaN
    return r


def encode(x: np.ndarray, dtype: str) -> bytes:
    if dtype == "BF16":
        return f32_to_bf16(x).tobytes()
    if dtype not in NP_OF:
        raise ValueError(f"unsupported dtype {dtype}")
    return np.ascontiguousarray(x, dtype=NP_OF[dtype]).tobytes()


def write(path: Path, tensors: dict[str, tuple[str, list[int], bytes]], metadata: dict | None = None) -> str:
    """tensors: name -> (dtype, shape, raw bytes). Refuses to overwrite. Returns the file's sha256."""
    path = Path(path)
    if path.exists():
        raise FileExistsError(f"{path} exists: the graft framework never overwrites")
    header, off = {}, 0
    for k in sorted(tensors):
        dt, shape, raw = tensors[k]
        header[k] = {"dtype": dt, "shape": list(shape), "data_offsets": [off, off + len(raw)]}
        off += len(raw)
    if metadata:
        header["__metadata__"] = {str(k): str(v) for k, v in metadata.items()}
    hb = json.dumps(header, separators=(",", ":")).encode()
    hb += b" " * ((8 - len(hb) % 8) % 8)
    h = hashlib.sha256()
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "xb") as fh:
        for chunk in (struct.pack("<Q", len(hb)), hb, *(tensors[k][2] for k in sorted(tensors))):
            fh.write(chunk)
            h.update(chunk)
    return h.hexdigest()


def sha256_file(path: Path, block: int = 2**24) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while b := fh.read(block):
            h.update(b)
    return h.hexdigest()
