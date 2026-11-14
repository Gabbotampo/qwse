"""Read-only, memory-bounded access to GGUF checkpoints.

Design constraints (14 GiB RAM, model 4.7 GiB quantized, ~32 GiB in fp32):
  * the file is memory-mapped read-only (numpy memmap via gguf.GGUFReader, mode 'r'): nothing is loaded
    until a tensor is touched, and pages can be dropped by the kernel at any time;
  * tensors are dequantized one at a time, optionally in row blocks, so peak memory stays at
    O(one tensor in fp32) (largest: token_embd/output, 151936 x 4096 fp32 = 2.3 GiB; use row blocks);
  * nothing in this module writes to a checkpoint. Writers will live in a separate module and will
    refuse to open anything under models/original/.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from gguf import GGUFReader, GGMLQuantizationType
from gguf.constants import GGML_QUANT_SIZES
from gguf.quants import dequantize

LAYER_RX = re.compile(r"^blk\.(\d+)\.(.+)$")


@dataclass
class TensorInfo:
    name: str
    qtype: str
    shape: tuple[int, ...]        # numpy order: (rows, cols) = (out_features, in_features) for matmuls
    n_elements: int
    n_bytes: int
    layer: int | None
    role: str

    @property
    def bits_per_weight(self) -> float:
        return 8 * self.n_bytes / self.n_elements


class GGUFModel:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.reader = GGUFReader(self.path, "r")
        self._by_name = {t.name: t for t in self.reader.tensors}

    # ---------------------------------------------------------------- metadata
    def meta(self, key: str, default=None):
        f = self.reader.fields.get(key)
        if f is None:
            return default
        try:
            return f.contents()
        except Exception:  # noqa: BLE001 - some array fields are large, return raw
            return f

    def tokens(self) -> list[str]:
        return self.meta("tokenizer.ggml.tokens")

    def token_types(self) -> list[int]:
        return self.meta("tokenizer.ggml.token_type")

    # ---------------------------------------------------------------- tensors
    def infos(self) -> list[TensorInfo]:
        out = []
        for t in self.reader.tensors:
            m = LAYER_RX.match(t.name)
            layer, role = (int(m.group(1)), m.group(2)) if m else (None, t.name)
            shape = tuple(int(x) for x in reversed(t.shape))  # GGUF stores ne[0] (fastest) first
            out.append(TensorInfo(t.name, GGMLQuantizationType(t.tensor_type).name, shape,
                                  int(t.n_elements), int(t.n_bytes), layer, role))
        return out

    def raw(self, name: str):
        return self._by_name[name]

    def dequant(self, name: str, rows: slice | None = None) -> np.ndarray:
        """Return tensor (or a block of rows) as float32 with numpy shape (rows, cols)."""
        t = self._by_name[name]
        qt = GGMLQuantizationType(t.tensor_type)
        shape = tuple(int(x) for x in reversed(t.shape))
        data = t.data  # memmap view, quantized blocks laid out row-major
        if qt in (GGMLQuantizationType.F32, GGMLQuantizationType.F16, GGMLQuantizationType.BF16):
            arr = np.asarray(data).reshape(shape)
            arr = arr[rows] if rows is not None else arr
            if qt == GGMLQuantizationType.BF16:
                return dequantize(np.ascontiguousarray(arr), qt).astype(np.float32)
            return arr.astype(np.float32)
        if len(shape) != 2:
            return dequantize(np.asarray(data), qt).reshape(shape)
        block, type_size = GGML_QUANT_SIZES[qt]
        row_bytes = shape[1] // block * type_size
        q = np.asarray(data).reshape(shape[0], row_bytes)
        if rows is not None:
            q = q[rows]
        return dequantize(np.ascontiguousarray(q), qt).reshape(q.shape[0], shape[1])

    def iter_row_blocks(self, name: str, block_rows: int = 8192):
        n = int(self._by_name[name].shape[-1])
        for start in range(0, n, block_rows):
            yield start, self.dequant(name, slice(start, min(n, start + block_rows)))


def model_summary(m: GGUFModel) -> dict:
    infos = m.infos()
    total_bytes = sum(i.n_bytes for i in infos)
    total_params = sum(i.n_elements for i in infos)
    by_role: dict[str, dict] = {}
    for i in infos:
        key = i.role
        d = by_role.setdefault(key, {"count": 0, "params": 0, "bytes": 0, "qtypes": {}, "shape": i.shape})
        d["count"] += 1
        d["params"] += i.n_elements
        d["bytes"] += i.n_bytes
        d["qtypes"][i.qtype] = d["qtypes"].get(i.qtype, 0) + 1
    return {"file_bytes": m.path.stat().st_size, "tensor_bytes": total_bytes, "params": total_params,
            "bits_per_weight": 8 * total_bytes / total_params, "n_tensors": len(infos), "by_role": by_role}
