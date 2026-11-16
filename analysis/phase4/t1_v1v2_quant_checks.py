"""Phase 4 T1 preparation, verifications V1 and V2 (authorised 2026-11-16, read-only, under one hour).

V1  Re-encoding drift. For sampled routed experts of the base GGUF (Huihui Q4_K_M, local, read-only), the
    dequantised weights W_b are re-encoded in memory to Q8_0 (and, for reference, Q6_K) and decoded again:
      drift = ||deq(Q(W_b)) - W_b|| / ||W_b||,
    with the output change on Gaussian probes (cos and relative error of the expert output). This is what the
    C8 control would change in the unmodified values of a band converted to Q8_0.
V2  Delta survival in the band. As T0-c2 (analysis/phase4/t0c2_q4_survival.py), but on layers 30-39, 4 experts
    each, AgentWorld only, lambda 0.5 and 1.0, gate, up and down reported SEPARATELY (no matrix is used to stand
    for another):
      W' = W_b + lambda * D,  D = W_AgentWorld - W_Qwen3.6 (official BF16),
      R  = deq(Q(W')) - deq(Q(W_b))   (for the base's own type: R = deq(Q(W')) - W_b),
      retention = <R, lambda D> / ||lambda D||^2, cos(R, lambda D), error ||R - lambda D|| / ||lambda D||.
    The drift of V1 is also compared with ||lambda D||, to show whether re-encoding noise is small next to the
    transplanted change.

Sources: base experts from the local GGUF; AgentWorld from the local BF16 download (revision 60d2b043, read
only); official Qwen3.6 by HTTP byte range (revision 345d467b), nothing stored. No model file is written; the only
output is analysis/phase4/t1_v1v2_quant_checks/report.json.

THESE ARE WEIGHT-LEVEL MEASUREMENTS ON GAUSSIAN PROBES, NOT EVIDENCE THAT A CAPABILITY TRANSFERS.

  python analysis/phase4/t1_v1v2_quant_checks.py
"""
from __future__ import annotations

import ctypes
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "phase4"))
from qwse_p4.matcher import ExpertSource  # noqa: E402
from qwse_p4.tensorio import HubReader, LocalReader  # noqa: E402

BASE = ROOT / "models/candidates/huihui-qwen3.6-35b-a3b-abliterated/Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf"
AW = Path("$QWSE_DATA/QWSE/hf/Qwen__Qwen-AgentWorld-35B-A3B/60d2b0434a53d2e62a7c00a489586815d94ebffb")
REF = ROOT / "analysis/phase4/architectures/Qwen__Qwen3.6-35B-A3B.arch.json"
LIB = ROOT / "tools/llama.cpp-p3/build/bin/libggml-base.so"
OUT = ROOT / "analysis/phase4/t1_v1v2_quant_checks"
CAP = 3_000_000_000                       # network bytes (official slices)
DEADLINE = 50 * 60                         # the authorisation allows under one hour in total
LAYERS = list(range(30, 40))
EXPERTS = lambda L: [(L * 37) % 256, (L * 37 + 64) % 256, (L * 37 + 128) % 256, (L * 37 + 192) % 256]  # noqa: E731
LAMBDAS = (0.5, 1.0)
GGML = {"Q4_K": (12, 256, 144), "Q6_K": (14, 256, 210), "Q8_0": (8, 32, 34)}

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


def rt(w: np.ndarray, t: str) -> np.ndarray:
    return dequant(quantise(w, t), t)


def cos(a, b):
    a, b = a.ravel().astype(np.float64), b.ravel().astype(np.float64)
    return float(a @ b / max(np.linalg.norm(a) * np.linalg.norm(b), 1e-30))


def rel(a, b):
    return float(np.linalg.norm(a - b) / max(np.linalg.norm(b), 1e-30))


def swiglu(g, u, d, x):
    h = x @ g.T
    return ((h / (1 + np.exp(-h))) * (x @ u.T)) @ d.T


def main() -> int:
    from gguf import GGUFReader
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    gg = GGUFReader(BASE, "r")
    gt = {t.name: t for t in gg.tensors}
    ref = HubReader(json.loads(REF.read_text()))
    sref, saw = ExpertSource(ref), ExpertSource(LocalReader(AW))
    probe = np.random.default_rng(0).standard_normal((64, 2048)).astype(np.float32)
    rows = []
    for L in LAYERS:
        for e in EXPERTS(L):
            if time.time() - t0 > DEADLINE:
                raise SystemExit("stopping: the time limit would be exceeded")
            if ref.bytes_read + 6_400_000 > CAP:
                raise SystemExit("stopping: the 3 GB cap would be exceeded")
            off, aw = sref.expert(L, e), saw.expert(L, e)
            base = {}
            for k in ("gate", "up", "down"):
                t = gt[f"blk.{L}.ffn_{k}_exps.weight"]
                base[k] = (t.tensor_type.name, dequant(np.asarray(t.data[e]), t.tensor_type.name))
            rec = {"layer": L, "expert": e,
                   "official_sha256": hashlib.sha256(b"".join(np.ascontiguousarray(getattr(off, k)).tobytes()
                                                              for k in ("gate", "up", "down"))).hexdigest(),
                   "v1": {}, "v2": {}}
            # V1: re-encoding drift of the unmodified values
            w8 = {}
            for k, (ty, wb) in base.items():
                m = {"base_type": ty}
                for tt in ("Q8_0", "Q6_K"):
                    wq = rt(wb, tt)
                    m[tt] = {"drift_rel": rel(wq, wb), "cos": cos(wq, wb)}
                    if tt == "Q8_0":
                        w8[k] = wq
                m["base_vs_official_rel"] = rel(wb, getattr(off, k))
                rec["v1"][k] = m
            fb = swiglu(base["gate"][1], base["up"][1], base["down"][1], probe)
            f8 = swiglu(w8["gate"], w8["up"], w8["down"], probe)
            rec["v1"]["output_q8_0"] = {"cos": cos(f8, fb), "error": rel(f8, fb)}
            # V2: delta survival, per matrix, per target type
            D = {k: getattr(aw, k) - getattr(off, k) for k in ("gate", "up", "down")}
            for lam in LAMBDAS:
                v2, landed = {}, {}
                for k, (ty, wb) in base.items():
                    ld = lam * D[k]
                    m = {"base_type": ty, "delta_rel_to_base": rel(wb + ld, wb),
                         "q8_0_drift_over_delta": float(np.linalg.norm(w8[k] - wb) / np.linalg.norm(ld))}
                    for tt in dict.fromkeys([ty, "Q6_K", "Q8_0"]):
                        wref = wb if tt == ty else rt(wb, tt)
                        R = rt(wb + ld, tt) - wref
                        m[tt] = {"retention": float((R.ravel() @ ld.ravel()) / (ld.ravel() @ ld.ravel())),
                                 "cos": cos(R, ld), "error": rel(R, ld)}
                        if tt == "Q8_0":
                            landed[k] = rt(wb + ld, tt)
                    v2[k] = m
                f_true = swiglu(*(base[k][1] + lam * D[k] for k in ("gate", "up", "down")), probe) - fb
                f_q8 = swiglu(landed["gate"], landed["up"], landed["down"], probe) - f8
                v2["output_q8_0"] = {"cos": cos(f_q8, f_true), "error": rel(f_q8, f_true)}
                rec["v2"][str(lam)] = v2
            rows.append(rec)
            print(f"layer {L} expert {e}: {time.time() - t0:.0f} s, network {ref.bytes_read / 1e9:.2f} GB", flush=True)
    rep = {"date": time.strftime("%F %T"), "kind": "V1 re-encoding drift and V2 delta survival (weight level, "
           "Gaussian probes; not capability transfer)", "evidence_level": "P (sampled real tensors)",
           "network_bytes": ref.bytes_read, "seconds": round(time.time() - t0, 1), "layers": LAYERS,
           "experts_per_layer": 4, "lambdas": LAMBDAS, "quantiser": "ggml_quantize_chunk, tools/llama.cpp-p3, no "
           "imatrix", "rows": rows}
    (OUT / "report.json").write_text(json.dumps(rep, indent=1))
    print("network bytes", rep["network_bytes"], "seconds", rep["seconds"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
