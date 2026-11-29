"""Layout and quantiser check for the Logics-SWE abliteration merge (2026-11-25): for sampled residual-writer tensors
of the donor GGUF, (1) cos(W_SWE HF BF16, deq(GGUF tensor)) in the same orientation (a column permutation by the
converter would show as low cos); (2) whether quantising W_SWE with the donor's imatrix through ggml_quantize_chunk
reproduces the GGUF bytes exactly.

  python swe_layout_check.py
"""
from __future__ import annotations

import ctypes
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import donor_delta_probe as dp  # noqa: E402
import t1_pipeline as tp  # noqa: E402

gp = tp.gp
from gguf import GGUFReader  # noqa: E402

SWE = "Logics-MLLM/Logics-SWE-Qwen3.6-35B-A3B"
D = tp.ROOT / "models/candidates/logics-swe-qwen3.6-35b-a3b"
GGUF = D / "Logics-SWE-Qwen3.6-35B-A3B.i1-Q4_K_M.gguf"
IMAT = D / "imatrix.gguf"
HFNAME = {"ssm_out": "linear_attn.out_proj.weight", "attn_output": "self_attn.o_proj.weight",
          "ffn_down_shexp": "mlp.shared_expert.down_proj.weight"}


class IQuantiser(gp.Quantiser):
    """gguf_patch.Quantiser with an importance matrix (one float per column), as llama-quantize passes it."""

    def encode_i(self, w, qtype, imat):
        rows, n = w.shape
        src = np.ascontiguousarray(w, dtype=np.float32)
        dst = np.zeros(gp.nbytes_of((n, rows), qtype), dtype=np.uint8)
        im = None if imat is None else np.ascontiguousarray(imat, dtype=np.float32)
        got = self.lib.ggml_quantize_chunk(int(qtype), src.ctypes.data, dst.ctypes.data, 0, rows, n,
                                           None if im is None else im.ctypes.data)
        if got != dst.size:
            raise gp.PatchError(f"quantiser wrote {got}, expected {dst.size}")
        return dst.tobytes()


def imatrix(reader_tensors, name, expert=None):
    s2 = reader_tensors.get(f"{name}.in_sum2")
    c = reader_tensors.get(f"{name}.counts")
    if s2 is None:
        return None
    s2, c = np.asarray(s2.data, dtype=np.float32), np.asarray(c.data, dtype=np.float32)
    if expert is not None:
        return s2.reshape(-1, s2.shape[-1])[expert] / max(float(c.reshape(-1)[expert]), 1.0)
    return s2.reshape(-1) / max(float(c.reshape(-1)[0]), 1.0)


def main():
    lay = gp.parse(GGUF)
    mm = np.memmap(GGUF, dtype=np.uint8, mode="r")
    gt = {t.name: t for t in lay.tensors}
    ir = {t.name: t for t in GGUFReader(str(IMAT)).tensors}
    layers = [20, 35]

    def wanted(wm):
        return [n for n in wm if any(n.startswith(f"model.language_model.layers.{L}.") for L in layers)
                and n.endswith(tuple(HFNAME.values()) + ("experts.7.down_proj.weight",))]
    _, _, swe = dp.hub(SWE, "main", wanted)
    q = IQuantiser()
    rows = []
    for L in layers:
        for g, h in HFNAME.items():
            n = f"blk.{L}.{g}.weight"
            if n not in gt:
                continue
            t = gt[n]
            w = dp.read_tensor(swe, f"model.language_model.layers.{L}.{h}").astype(np.float32)
            raw = np.asarray(mm[lay.data_start + t.offset: lay.data_start + t.offset + t.nbytes])
            wg = gp.decode(raw, t.type, t.dims[1], t.dims[0])
            row = {"tensor": n, "type": gp.GGMLQuantizationType(t.type).name, "hf_shape": list(w.shape),
                   "gguf_rows_cols": [t.dims[1], t.dims[0]], "cos": dp.cos(w.astype(np.float64), wg.astype(np.float64))}
            for lab, im in (("imatrix", imatrix(ir, n)), ("no_imatrix", None)):
                body = q.encode_i(w, t.type, im)
                row[f"bytes_equal_{lab}"] = hashlib.sha256(body).hexdigest() == hashlib.sha256(bytes(raw)).hexdigest()
                row[f"frac_bytes_equal_{lab}"] = float((np.frombuffer(body, np.uint8) == raw).mean())
            rows.append(row)
        t = gt[f"blk.{L}.ffn_down_exps.weight"]
        e = 7
        per = t.nbytes // t.dims[2]
        raw = np.asarray(mm[lay.data_start + t.offset + e * per: lay.data_start + t.offset + (e + 1) * per])
        w = dp.Unfused(swe).matrix(L, e, "down").astype(np.float32)
        wg = gp.decode(raw, t.type, t.dims[1], t.dims[0])
        row = {"tensor": f"blk.{L}.ffn_down_exps expert {e}", "type": gp.GGMLQuantizationType(t.type).name,
               "cos": dp.cos(w.astype(np.float64), wg.astype(np.float64))}
        for lab, im in (("imatrix", imatrix(ir, f"blk.{L}.ffn_down_exps.weight", e)), ("no_imatrix", None)):
            body = q.encode_i(w, t.type, im)
            row[f"bytes_equal_{lab}"] = hashlib.sha256(body).hexdigest() == hashlib.sha256(bytes(raw)).hexdigest()
            row[f"frac_bytes_equal_{lab}"] = float((np.frombuffer(body, np.uint8) == raw).mean())
        rows.append(row)
    (dp.OUT / "swe_layout_check.json").write_text(json.dumps(rows, indent=1))
    for r in rows:
        print(json.dumps({k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items()}))


if __name__ == "__main__":
    main()
