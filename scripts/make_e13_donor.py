"""E13: donor transfer by interpolation between two fine-tunes of the same base (closed form, no training).

  W' = P( I + lam * (D - I) )
  I = Qwen/Qwen3-8B (BF16, the parent of our model), D = donor (e.g. Lego-X/SWE-Lego-Qwen3-8B),
  P = the abliteration of our model: rows of attn_output / ffn_down projected off the refusal direction r
      (analysis/tensors/ffn_down_common_null_direction.npy), W <- W - r (r^T W); identity elsewhere.
lam = 0 rebuilds our model from BF16 (the requantisation control); lam = 1 is the abliterated donor.

Pipeline (streaming, ~1 tensor in RAM): local safetensors (QWSE_DATA SSD) -> F16 GGUF intermediate on the SSD
(16 GB, same metadata/tokenizer as our GGUF) -> llama-quantize with an imatrix and every tensor pinned to
the type it has in our Q4_K_M -> models/experimental/<name>/model.gguf. The intermediate is deleted.

  python scripts/make_e13_donor.py --donor Lego-X__SWE-Lego-Qwen3-8B --lam 0.5 --imatrix checkpoints/imatrix_e13/orig_mix.gguf
"""
from __future__ import annotations

import argparse
import json
import os
import re
import struct
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from gguf import GGMLQuantizationType as Q, GGUFReader, GGUFValueType, GGUFWriter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from weight_editor.gguf_writer import SKIP_KV, sha256_file  # noqa: E402
from weight_editor.hf_stream import gguf_to_hf  # noqa: E402

SSD = Path(os.environ.get("QWSE_E13_DIR", str(ROOT / "checkpoints" / "e13")))  # hf/ (checkpoints) and tmp/ (F16 intermediate)
OURS = ROOT / "models/working/qwen3-8b-uncensored-Q4_K_M.gguf"
WRITERS = re.compile(r"blk\.\d+\.(attn_output|ffn_down)\.weight$")


class LocalST:
    """Memory-mapped reader of a sharded safetensors checkpoint."""

    def __init__(self, d: Path):
        idx = json.loads((d / "model.safetensors.index.json").read_text())
        self.meta, self.maps = {}, {}
        for shard in sorted(set(idx["weight_map"].values())):
            with open(d / shard, "rb") as f:
                n = struct.unpack("<Q", f.read(8))[0]
                h = json.loads(f.read(n))
            mm = np.memmap(d / shard, dtype=np.uint8, mode="r")
            self.maps[shard] = mm
            for k, m in h.items():
                if k != "__metadata__":
                    self.meta[k] = (shard, m["dtype"], m["shape"], 8 + n + m["data_offsets"][0], 8 + n + m["data_offsets"][1])

    def get(self, name: str, r0: int = 0, r1: int | None = None) -> np.ndarray:
        shard, dt, shape, a, b = self.meta[name]
        es = {"BF16": 2, "F16": 2, "F32": 4}[dt]
        ncol = int(np.prod(shape[1:])) if len(shape) > 1 else 1
        r1 = shape[0] if r1 is None else r1
        raw = self.maps[shard][a + r0 * ncol * es: a + r1 * ncol * es]
        shape = [r1 - r0] + list(shape[1:])
        if dt == "BF16":
            x = (raw.view(np.uint16).astype(np.uint32) << 16).view(np.float32)
        elif dt == "F32":
            x = raw.view(np.float32).astype(np.float32)
        elif dt == "F16":
            x = raw.view(np.float16).astype(np.float32)
        else:
            raise ValueError(dt)
        return x.reshape(shape)


def slice_imatrix(src: Path, keep: dict, dst: Path) -> Path:
    """Copy an imatrix GGUF keeping only the surviving neurons in the ffn_down entries of pruned layers."""
    r = GGUFReader(src, "r")
    w = GGUFWriter(str(dst), "imatrix")
    for key, f in r.fields.items():
        if key.startswith("GGUF.") or key == "general.architecture":
            continue
        vt = GGUFValueType(f.types[0])
        sub = GGUFValueType(f.types[-1]) if vt == GGUFValueType.ARRAY else None
        w.add_key_value(key, f.contents(), vt, sub_type=sub)
    for t in r.tensors:
        x = np.array(t.data, dtype=np.float32)
        m = re.match(r"blk\.(\d+)\.ffn_down\.weight\.(in_sum2|in_sum)$", t.name)
        if m and int(m.group(1)) in keep:
            x = x[keep[int(m.group(1))]]
        w.add_tensor(t.name, np.ascontiguousarray(x))
    w.write_header_to_file()
    w.write_kv_data_to_file()
    w.write_tensors_to_file()
    w.close()
    return dst


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--donor", required=True, help="dir name under QWSE_DATA/QWSE/hf (repo with / -> __)")
    ap.add_argument("--lam", type=float, required=True)
    ap.add_argument("--imatrix", type=Path, required=True)
    ap.add_argument("--name")
    ap.add_argument("--remove", nargs="*", default=[], type=Path,
                    help="neurons.json files ({layer: [original neuron ids]}); the union is removed from gate/up rows "
                         "and down columns BEFORE quantisation (one quantisation only)")
    ap.add_argument("--bias", help="L:alpha  add alpha * reflection direction[L] as blk.L.ffn_down.bias (E12)")
    ap.add_argument("--direction", type=Path, default=ROOT / "analysis/reasoning/reflection_direction_orig.npy")
    # Phase 3 additions
    ap.add_argument("--lam-groups", default="",
                    help="per-tensor lambda, 'regex=lam;regex=lam' on GGUF names, first match wins, else --lam "
                         "(e.g. 'blk\\.(\\d|1[01])\\.=0.1;attn_=0.2')")
    ap.add_argument("--keep-f16", type=Path, help="keep the F16 intermediate at this path (for later quantisations)")
    ap.add_argument("--ftype", default="Q4_K_M", help="llama-quantize ftype (default Q4_K_M)")
    ap.add_argument("--override", action="append", default=[],
                    help="'regex=type' replaces the pinned type of matching tensors (repeatable, first match wins)")
    ap.add_argument("--no-pins", action="store_true", help="use llama-quantize's own scheme for --ftype (no per-tensor pins)")
    args = ap.parse_args()
    groups = [(re.compile(g.split("=")[0]), float(g.split("=")[1])) for g in args.lam_groups.split(";") if g]
    overrides = [(re.compile(o.split("=")[0]), Q[o.split("=")[1].upper()]) for o in args.override]
    removed = {}
    for f in args.remove:
        for k, v in json.loads(Path(f).read_text()).items():
            removed.setdefault(int(k), set()).update(int(x) for x in v)
    keep = {l: np.setdiff1d(np.arange(12288), sorted(ix)) for l, ix in removed.items()}
    for l, kp in keep.items():
        assert len(kp) % 256 == 0, f"layer {l}: {len(kp)} neurons left, not a multiple of 256"
    bias_layer, bias_vec = None, None
    if args.bias:
        bl, ba = args.bias.split(":")
        bias_layer, bias_vec = int(bl), (np.load(args.direction)[int(bl)] * float(ba)).astype(np.float32)
    name = args.name or f"e13_{args.donor.split('__')[-1].lower()}_lam{args.lam:g}"
    I = LocalST(SSD / "hf" / "Qwen__Qwen3-8B")
    D = LocalST(SSD / "hf" / args.donor)
    r = np.load(ROOT / "analysis/tensors/ffn_down_common_null_direction.npy").astype(np.float32)
    r /= np.linalg.norm(r)
    src = GGUFReader(OURS, "r")
    tmp = SSD / "tmp" / f"{name}_f16.gguf"
    tmp.parent.mkdir(parents=True, exist_ok=True)
    w = GGUFWriter(str(tmp), "qwen3")
    for key, f in src.fields.items():
        if key in SKIP_KV or key == "general.file_type" or (keep and key == "qwen3.feed_forward_length"):
            continue
        vt = GGUFValueType(f.types[0])
        sub = GGUFValueType(f.types[-1]) if vt == GGUFValueType.ARRAY else None
        w.add_key_value(key, f.contents(), vt, sub_type=sub)
    w.add_file_type(1)  # MOSTLY_F16
    if keep:
        n_ff = [len(keep[l]) if l in keep else 12288 for l in range(36)]
        w.add_key_value("qwen3.feed_forward_length", n_ff, GGUFValueType.ARRAY, sub_type=GGUFValueType.UINT32)
    plan = []
    for t in src.tensors:
        shape = [int(x) for x in reversed(t.shape)]  # numpy order [rows, cols]
        m = re.match(r"blk\.(\d+)\.ffn_(gate|up|down)\.weight$", t.name)
        if m and int(m.group(1)) in keep:
            n = len(keep[int(m.group(1))])
            shape = [shape[0], n] if m.group(2) == "down" else [n, shape[1]]
        dtype = np.float32 if Q(t.tensor_type) == Q.F32 else np.float16
        plan.append((t.name, shape, dtype, Q(t.tensor_type)))
        w.add_tensor_info(t.name, shape, np.dtype(dtype), int(np.prod(shape)) * np.dtype(dtype).itemsize)
        if bias_layer is not None and t.name == f"blk.{bias_layer}.ffn_down.weight":
            plan.append((f"blk.{bias_layer}.ffn_down.bias", [4096], np.float32, Q.F32))
            w.add_tensor_info(plan[-1][0], [4096], np.dtype(np.float32), 4096 * 4)
    w.write_header_to_file()
    w.write_kv_data_to_file()
    w.write_ti_data_to_file()
    stats = {}
    t0 = time.time()
    for name_t, shape, dtype, _ in plan:
        if name_t.endswith("ffn_down.bias"):
            w.write_tensor_data(bias_vec)
            continue
        hf = gguf_to_hf(name_t)
        m = re.match(r"blk\.(\d+)\.ffn_(gate|up|down)\.weight$", name_t)
        sel = keep.get(int(m.group(1))) if m else None
        full = list(I.meta[hf][2])
        out = np.empty(full, dtype=dtype)
        step = 16384 if len(full) > 1 else full[0]   # row blocks keep RAM low (token_embd/output: 151936 rows)
        lam = next((v for rx, v in groups if rx.search(name_t)), args.lam)
        num = den = 0.0
        for r0 in range(0, full[0], step):
            r1 = min(full[0], r0 + step)
            wi = I.get(hf, r0, r1)
            x = wi + lam * (D.get(hf, r0, r1) - wi) if lam else wi
            out[r0:r1] = x.astype(dtype)
            num += float(((x - wi) ** 2).sum()); den += float((wi ** 2).sum())
        if sel is not None:
            out = np.ascontiguousarray(out[:, sel] if m.group(2) == "down" else out[sel])
        assert list(out.shape) == shape, (name_t, out.shape, shape)
        if WRITERS.match(name_t):   # rows = residual dimension: project the whole matrix once
            o32 = out.astype(np.float32)
            out = (o32 - np.outer(r, r @ o32)).astype(dtype)
            del o32
        w.write_tensor_data(np.ascontiguousarray(out))
        if name_t.endswith("ffn_down.weight") or name_t.endswith("attn_q.weight"):
            stats[name_t] = float(np.sqrt(num / den))
        del out
    w.close()
    print("f16 intermediate", tmp, round(time.time() - t0), "s", flush=True)
    def pinned(n: str, q: Q) -> Q:
        return next((t for rx, t in overrides if rx.search(n)), q)
    plan = [(n, s_, d_, q if q == Q.F32 else pinned(n, q)) for n, s_, d_, q in plan]
    pins = [] if args.no_pins else [f"^{re.escape(n)}$={q.name.lower()}" for n, _, _, q in plan if q not in (Q.F32,)]
    tf = SSD / "tmp" / f"{name}_types.txt"
    tf.write_text("\n".join(pins) + "\n")
    out = ROOT / "models/experimental" / name / "model.gguf"
    out.parent.mkdir(parents=True, exist_ok=True)
    imatrix = args.imatrix
    if keep:
        imatrix = slice_imatrix(args.imatrix, keep, SSD / "tmp" / f"{name}_imatrix.gguf")
    log = subprocess.run([str(ROOT / "scripts/llama_tool.sh"), "quantize", "--imatrix", str(imatrix),
                          *(["--tensor-type-file", str(tf)] if pins else []), str(tmp), str(out), args.ftype],
                         capture_output=True, text=True)
    (out.parent / "quantize.log").write_text(log.stdout + log.stderr)
    if log.returncode != 0:
        raise SystemExit("quantize failed, see quantize.log")
    got = {t.name: Q(t.tensor_type) for t in GGUFReader(out).tensors}
    bad = [] if args.no_pins else [n for n, _, _, q in plan if got.get(n) != q]
    if keep:
        (SSD / "tmp" / f"{name}_imatrix.gguf").unlink(missing_ok=True)
    if args.keep_f16:
        args.keep_f16.parent.mkdir(parents=True, exist_ok=True)
        tmp.rename(args.keep_f16)
    else:
        tmp.unlink()
    man = {"experiment": "E13", "formula": "P(I + lam (D - I))", "I": "Qwen/Qwen3-8B@b968826d", "donor": args.donor,
           "lam": args.lam, "abliteration_direction": "analysis/tensors/ffn_down_common_null_direction.npy",
           "imatrix": str(args.imatrix), "type_mismatches": bad,
           "removed_neurons_per_layer": {l: 12288 - len(k) for l, k in keep.items()}, "remove_sources": [str(f) for f in args.remove],
           "lam_groups": args.lam_groups, "ftype": args.ftype, "overrides": args.override, "no_pins": args.no_pins,
           "kept_f16": str(args.keep_f16) if args.keep_f16 else None,
           "bias": args.bias, "bias_direction": str(args.direction) if args.bias else None, "rel_change_vs_I": stats,
           "output_sha256": sha256_file(out), "file_bytes": out.stat().st_size,
           "undo": "delete the folder; originals untouched"}
    (out.parent / "MANIFEST.json").write_text(json.dumps(man, indent=1))
    print(name, "type mismatches", len(bad), man["output_sha256"])


if __name__ == "__main__":
    main()
