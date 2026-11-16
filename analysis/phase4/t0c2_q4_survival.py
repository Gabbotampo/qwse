"""Phase 4 T0-c2 (authorised 2026-11-16): do donor weight deltas survive re-quantisation? Read-only.

For sampled routed experts (fixed below), with the base expert taken from the local GGUF (Huihui abliterated
Q4_K_M) and the delta from official BF16 checkpoints read by HTTP byte range (cap 3 GB in total, nothing stored):

  W_b  = dequant(base GGUF expert)                 (Q4_K for gate/up; Q4_K or Q6_K for down, as in the file)
  D    = W_donor - W_Qwen3.6_official              (AgentWorld official, and collinzrj stage-2 GRPO)
  W'   = W_b + lambda * D,  lambda in {0.5, 1.0}
  R    = dequant(quantise(W', T)) - W_b            (the change that actually lands in the file)
quantise = llama.cpp's own ggml_quantize_chunk (libggml-base.so of the fork), no imatrix (the base used one).
T = the base tensor's type, and, for comparison, Q6_K and Q8_0.

Reported per matrix: cos(R, lambda D); retention = <R, lambda D> / ||lambda D||^2; error = ||R - lambda D|| / ||lambda D||.
lambda = 0 control: R0 = dequant(quantise(W_b)) - W_b (the re-quantisation drift) and whether the bytes come back
identical. Output proxy on GAUSSIAN probes (not real activations): cos between f(W_b + R) - f(W_b) and
f(W_b + lambda D) - f(W_b).

THIS MEASURES WHETHER A WEIGHT DIFFERENCE SURVIVES QUANTISATION. It says nothing about whether a capability
transfers; that needs a variant measured on DEV.

  python analysis/phase4/t0c2_q4_survival.py
"""
from __future__ import annotations

import ctypes
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "phase4"))
from qwse_p4.matcher import ExpertSource  # noqa: E402
from qwse_p4.tensorio import HubReader  # noqa: E402

ARCH = ROOT / "analysis/phase4/architectures"
BASE = ROOT / "models/candidates/huihui-qwen3.6-35b-a3b-abliterated/Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf"
LIB = ROOT / "tools/llama.cpp-p3/build/bin/libggml-base.so"
OUT = ROOT / "analysis/phase4/t0c2_q4_survival"
CAP = 3_000_000_000
LAYERS = [2, 10, 19, 29, 38]
EXPERTS = lambda L: [(L * 37) % 256, (L * 37 + 64) % 256, (L * 37 + 128) % 256, (L * 37 + 192) % 256]  # noqa: E731
LAMBDAS = (0.5, 1.0)
DONORS = {"agentworld": "Qwen__Qwen-AgentWorld-35B-A3B", "collinzrj": "collinzrj__qwen3.6-35b-a3b-stage2-grpo"}
GGML = {"Q4_K": (12, 256, 144), "Q5_K": (13, 256, 176), "Q6_K": (14, 256, 210), "Q8_0": (8, 32, 34)}

lib = ctypes.CDLL(str(LIB))
lib.ggml_quantize_chunk.restype = ctypes.c_size_t
lib.ggml_quantize_chunk.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int64, ctypes.c_int64,
                                    ctypes.c_int64, ctypes.c_void_p]


def quantise(w: np.ndarray, t: str) -> np.ndarray:
    code, blk, nbytes = GGML[t]
    rows, n = w.shape
    src = np.ascontiguousarray(w, dtype=np.float32)
    dst = np.zeros(rows * (n // blk) * nbytes, dtype=np.uint8)
    got = lib.ggml_quantize_chunk(code, src.ctypes.data, dst.ctypes.data, 0, rows, n, None)
    assert got == dst.size, (got, dst.size)
    return dst.reshape(rows, -1)


def dequant(q: np.ndarray, t: str) -> np.ndarray:
    from gguf import GGMLQuantizationType
    from gguf.quants import dequantize
    return dequantize(q, GGMLQuantizationType[t]).astype(np.float32)


def cos(a, b):
    a, b = a.ravel().astype(np.float64), b.ravel().astype(np.float64)
    return float(a @ b / max(np.linalg.norm(a) * np.linalg.norm(b), 1e-30))


def swiglu(g, u, d, x):
    h = x @ g.T
    return ((h / (1 + np.exp(-h))) * (x @ u.T)) @ d.T


def main() -> int:
    from gguf import GGUFReader
    OUT.mkdir(parents=True, exist_ok=True)
    gg = GGUFReader(BASE, "r")
    gt = {t.name: t for t in gg.tensors}
    ref = HubReader(json.loads((ARCH / "Qwen__Qwen3.6-35B-A3B.arch.json").read_text()))
    don = {k: HubReader(json.loads((ARCH / f"{v}.arch.json").read_text())) for k, v in DONORS.items()}
    sref, sdon = ExpertSource(ref), {k: ExpertSource(r) for k, r in don.items()}
    used = lambda: ref.bytes_read + sum(r.bytes_read for r in don.values())  # noqa: E731
    probe = np.random.default_rng(0).standard_normal((64, 2048)).astype(np.float32)
    rows, t0 = [], time.time()
    # lambda = 0 control on every sampled expert: byte identity of the re-quantised base
    for L in LAYERS:
        for e in EXPERTS(L):
            if used() + 3 * 6_400_000 > CAP:
                raise SystemExit("stopping: the 3 GB cap would be exceeded")
            base, off = {}, sref.expert(L, e)
            for k in ("gate", "up", "down"):
                t = gt[f"blk.{L}.ffn_{k}_exps.weight"]
                q = np.asarray(t.data[e])
                base[k] = (t.tensor_type.name, q, dequant(q, t.tensor_type.name))
            ctrl = {}
            for k, (ty, q, wb) in base.items():
                q0 = quantise(wb, ty)
                r0 = dequant(q0, ty) - wb
                ctrl[k] = {"type": ty, "bytes_identical": bool(np.array_equal(q0, q)),
                           "blocks_identical_share": float(np.mean(np.all(q0.reshape(-1, GGML[ty][2]) ==
                                                                        q.reshape(-1, GGML[ty][2]), axis=1))),
                           "drift_rel": float(np.linalg.norm(r0) / np.linalg.norm(wb)),
                           "base_vs_official_rel": float(np.linalg.norm(wb - getattr(off, k)) / np.linalg.norm(getattr(off, k)))}
            for dn, src in sdon.items():
                dx = src.expert(L, e)
                D = {k: getattr(dx, k) - getattr(off, k) for k in ("gate", "up", "down")}
                for lam in LAMBDAS:
                    rec = {"layer": L, "expert": e, "donor": dn, "lambda": lam, "control": ctrl, "matrices": {}}
                    landed = {}
                    for k, (ty, q, wb) in base.items():
                        target = wb + lam * D[k]
                        m = {"delta_rel_to_base": float(np.linalg.norm(lam * D[k]) / np.linalg.norm(wb))}
                        for tt in dict.fromkeys([ty, "Q6_K", "Q8_0"]):
                            # for the other types the base is re-quantised too, so the change is measured
                            # against the same type's re-quantised base (otherwise the type change dominates)
                            wref = wb if tt == ty else dequant(quantise(wb, tt), tt)
                            R = dequant(quantise(target, tt), tt) - wref
                            ld = lam * D[k]
                            m[tt] = {"cos": cos(R, ld), "retention": float((R.ravel() @ ld.ravel()) / (ld.ravel() @ ld.ravel())),
                                     "error": float(np.linalg.norm(R - ld) / np.linalg.norm(ld))}
                            if tt == ty:
                                landed[k] = wb + R
                        rec["matrices"][k] = m
                    f_true = swiglu(*(base[k][2] + lam * D[k] for k in ("gate", "up", "down")), probe) - \
                        swiglu(*(base[k][2] for k in ("gate", "up", "down")), probe)
                    f_land = swiglu(landed["gate"], landed["up"], landed["down"], probe) - \
                        swiglu(*(base[k][2] for k in ("gate", "up", "down")), probe)
                    rec["output_proxy_gaussian"] = {"cos": cos(f_land, f_true),
                                                    "error": float(np.linalg.norm(f_land - f_true) / np.linalg.norm(f_true))}
                    rows.append(rec)
            print(f"layer {L} expert {e}: read {used() / 1e9:.2f} GB", flush=True)
    rep = {"date": time.strftime("%F %T"), "kind": "weight-difference survival under quantisation (not capability "
           "transfer)", "evidence_level": "P (sampled real tensors)", "bytes_read": used(),
           "seconds": round(time.time() - t0, 1), "layers": LAYERS, "experts_per_layer": 4, "lambdas": LAMBDAS,
           "quantiser": "ggml_quantize_chunk from tools/llama.cpp-p3 (no imatrix)", "rows": rows}
    (OUT / "report.json").write_text(json.dumps(rep, indent=1))
    print("bytes", rep["bytes_read"], "seconds", rep["seconds"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
