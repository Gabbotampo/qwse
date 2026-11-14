"""Byte-exact GGUF editor: copy a checkpoint, applying only the requested structural edits.

Rules enforced here:
  * untouched tensors are copied as their original quantized bytes (never dequantized/requantized);
  * row removal and row zeroing on K-quant tensors are byte-exact (blocks run along the input dim);
  * any edit that changes values inside blocks (e.g. removing ffn_down columns) is written in a
    caller-chosen dense type (F32/F16/Q8_0) and listed in the manifest as "requant_needed", to be
    converted to its final K-quant type with llama-quantize --tensor-type later;
  * refuses to write into models/original/ or onto its own source file.

  ed = GGUFEditor("models/working/x.gguf")
  ed.zero_ffn_neurons(1, idx)          # byte-exact ablation (gate+up block scales -> 0)
  ed.remove_ffn_neurons(1, idx, down_type=GGMLQuantizationType.F32)
  ed.drop_layers([30, 31])
  ed.write("models/experimental/e5b/model.gguf", manifest_extra={...})
"""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

import numpy as np
from gguf import GGUFReader, GGUFValueType, GGUFWriter, GGMLQuantizationType as Q
from gguf.constants import GGML_QUANT_SIZES
from gguf.quants import dequantize, quantize

ROOT = Path(__file__).resolve().parents[1]
PROTECTED = (ROOT / "models" / "original").resolve()
SKIP_KV = {"GGUF.version", "GGUF.tensor_count", "GGUF.kv_count", "general.architecture"}
# byte offset of the super-block scale(s) inside one block, per K-quant type
SCALE_FIELDS = {Q.Q4_K: [(0, 2), (2, 4)], Q.Q5_K: [(0, 2), (2, 4)], Q.Q6_K: [(208, 210)], Q.Q8_0: [(0, 2)]}


def sha256_file(path: Path, chunk: int = 1 << 24) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while b := f.read(chunk):
            h.update(b)
    return h.hexdigest()


class GGUFEditor:
    def __init__(self, src: str | Path):
        self.src = Path(src).resolve()
        self.r = GGUFReader(self.src, "r")
        self.arch = self.r.fields["general.architecture"].contents()
        # name -> dict(data=np.ndarray, qtype=Q, byte_rows=bool) ; insertion order = output order
        self.tensors: dict[str, dict] = {}
        for t in self.r.tensors:
            self.tensors[t.name] = {"data": t.data, "qtype": Q(t.tensor_type), "src": t.name}
        self.kv_override: dict[str, tuple] = {}
        self.log: list[dict] = []

    # ---------------------------------------------------------------- helpers
    def meta(self, key: str):
        if key in self.kv_override:
            return self.kv_override[key][0]
        return self.r.fields[key].contents()

    def n_layer(self) -> int:
        return int(self.meta(f"{self.arch}.block_count"))

    def _rows(self, name: str) -> np.ndarray:
        d = self.tensors[name]["data"]
        return np.asarray(d)

    def _dense(self, name: str) -> np.ndarray:
        e = self.tensors[name]
        q = e["qtype"]
        raw = np.ascontiguousarray(np.asarray(e["data"]))
        if q == Q.F32:
            return raw.astype(np.float32)
        return dequantize(raw, q).reshape(raw.shape[0], -1).astype(np.float32)

    def _per_layer(self, key: str) -> list[int]:
        v = self.meta(key)
        return list(v) if isinstance(v, list) else [int(v)] * self.n_layer()

    def _set_kv(self, key: str, value, vtype: GGUFValueType, sub=None):
        self.kv_override[key] = (value, vtype, sub)

    # ---------------------------------------------------------------- byte-exact edits
    def zero_rows(self, name: str, rows: np.ndarray) -> None:
        """Zero whole rows by zeroing the super-block scales: exact, the tensor keeps its type and size."""
        e = self.tensors[name]
        q = e["qtype"]
        data = np.array(np.asarray(e["data"]), copy=True)  # (n_rows, row_bytes) uint8 for quantized types
        if q == Q.F32 or q == Q.F16:
            data[rows] = 0
        else:
            block, size = GGML_QUANT_SIZES[q]
            blocks = data.reshape(data.shape[0], -1, size)
            for a, b in SCALE_FIELDS[q]:
                blocks[rows, :, a:b] = 0
        e["data"] = data
        self.log.append({"op": "zero_rows", "tensor": name, "n_rows": int(len(rows)), "exact": True})

    def keep_rows(self, name: str, keep: np.ndarray) -> None:
        e = self.tensors[name]
        e["data"] = np.ascontiguousarray(np.asarray(e["data"])[keep])
        self.log.append({"op": "keep_rows", "tensor": name, "n_keep": int(len(keep)), "exact": True})

    def zero_ffn_neurons(self, layer: int, idx: np.ndarray) -> None:
        """Ablate FFN neurons: gate row = 0 gives silu(0) = 0, up row = 0 for safety. Size unchanged."""
        for role in ("ffn_gate", "ffn_up"):
            self.zero_rows(f"blk.{layer}.{role}.weight", np.asarray(idx))

    def remove_ffn_neurons(self, layer: int, idx: np.ndarray, down_type: Q = Q.F32) -> None:
        """Remove neurons: gate/up rows byte-exact, ffn_down columns -> dense down_type (requant later)."""
        key = f"{self.arch}.feed_forward_length"
        n_ff = self._per_layer(key)
        keep = np.setdiff1d(np.arange(n_ff[layer]), np.asarray(idx))
        if len(keep) % 256:
            raise ValueError(f"layer {layer}: {len(keep)} neurons left, must be a multiple of 256 (K-quant blocks)")
        for role in ("ffn_gate", "ffn_up"):
            self.keep_rows(f"blk.{layer}.{role}.weight", keep)
        name = f"blk.{layer}.ffn_down.weight"
        orig_q = self.tensors[name]["qtype"]
        w = self._dense(name)[:, keep]
        self.tensors[name]["data"] = w if down_type == Q.F32 else quantize(w, down_type)
        self.tensors[name]["qtype"] = down_type
        self.tensors[name]["requant_to"] = orig_q.name
        n_ff[layer] = len(keep)
        self._set_kv(key, n_ff, GGUFValueType.ARRAY, GGUFValueType.UINT32)
        self.log.append({"op": "remove_ffn_neurons", "layer": layer, "removed": int(len(idx)), "left": int(len(keep)),
                         "down_written_as": down_type.name, "down_original": orig_q.name})

    def drop_layers(self, layers: list[int]) -> None:
        n = self.n_layer()
        drop = set(layers)
        keep = [l for l in range(n) if l not in drop]
        new = {}
        for name, e in self.tensors.items():
            if name.startswith("blk."):
                l = int(name.split(".")[1])
                if l in drop:
                    continue
                name = f"blk.{keep.index(l)}." + name.split(".", 2)[2]
            new[name] = e
        self.tensors = new
        for key in list(self.r.fields) + list(self.kv_override):
            if key.startswith(f"{self.arch}.") and isinstance(self.meta(key), list) and len(self.meta(key)) == n:
                self._set_kv(key, [v for i, v in enumerate(self.meta(key)) if i not in drop],
                             GGUFValueType.ARRAY, GGUFValueType.UINT32)
        self._set_kv(f"{self.arch}.block_count", len(keep), GGUFValueType.UINT32)
        self.log.append({"op": "drop_layers", "layers": sorted(drop), "left": len(keep), "exact": True})

    # ---------------------------------------------------------------- output
    def add_ffn_down_bias(self, layer: int, vec: np.ndarray) -> None:
        """Add (or add to) blk.<layer>.ffn_down.bias, F32 [n_embd]: a constant vector written to the residual
        after the FFN of that layer, i.e. a baked steering vector. Needs the QWSE runtime (qwen3 loads the
        bias only on branch qwse-p2, commit d18ef2556); stock llama.cpp/Ollama reject the extra tensor."""
        name = f"blk.{layer}.ffn_down.bias"
        vec = np.asarray(vec, dtype=np.float32).reshape(-1)
        if name in self.tensors:
            self.tensors[name]["data"] = np.asarray(self.tensors[name]["data"], np.float32) + vec
        else:
            items, after = list(self.tensors.items()), f"blk.{layer}.ffn_down.weight"
            pos = next(i for i, (n, _) in enumerate(items) if n == after) + 1
            items.insert(pos, (name, {"data": vec, "qtype": Q.F32, "src": None}))
            self.tensors = dict(items)
        self.log.append({"op": "add_ffn_down_bias", "layer": layer, "norm": float(np.linalg.norm(vec))})

    def write(self, dst: str | Path, manifest_extra: dict | None = None) -> dict:
        dst = Path(dst).resolve()
        if PROTECTED in dst.parents or dst == self.src:
            raise PermissionError(f"refusing to write to {dst}")
        dst.parent.mkdir(parents=True, exist_ok=True)
        t0 = time.time()
        w = GGUFWriter(dst, self.arch)
        done = set()
        for key, f in self.r.fields.items():
            if key in SKIP_KV:
                continue
            if key in self.kv_override:
                val, vt, sub = self.kv_override[key]
                w.add_key_value(key, val, vt, sub_type=sub)
            else:
                vt = GGUFValueType(f.types[0])
                sub = GGUFValueType(f.types[-1]) if vt == GGUFValueType.ARRAY else None
                w.add_key_value(key, f.contents(), vt, sub_type=sub)
            done.add(key)
        for key, (val, vt, sub) in self.kv_override.items():
            if key not in done:
                w.add_key_value(key, val, vt, sub_type=sub)
        for name, e in self.tensors.items():
            data = np.asarray(e["data"])
            if e["qtype"] in (Q.F32, Q.F16):
                w.add_tensor(name, np.ascontiguousarray(data))
            else:
                w.add_tensor(name, np.ascontiguousarray(data), raw_dtype=e["qtype"])
        w.write_header_to_file()
        w.write_kv_data_to_file()
        w.write_tensors_to_file()
        w.close()
        manifest = {"source": str(self.src), "source_sha256": None, "output": str(dst),
                    "output_sha256": sha256_file(dst), "ops": self.log,
                    "requant_needed": {n: e["requant_to"] for n, e in self.tensors.items() if "requant_to" in e},
                    "seconds": round(time.time() - t0, 1), "created": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                    **(manifest_extra or {})}
        (dst.parent / "MANIFEST.json").write_text(json.dumps(manifest, indent=1))
        return manifest
