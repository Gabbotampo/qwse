"""Reader for llama-qwse-moe captures ("QWSEMOE1"), conversion to the standard routing record of qwse_p4.router,
and a tiny synthetic qwen3moe GGUF used to test the capture tool end to end.

  python -m qwse_p4.moe_capture read out.moe [--task code] [--record out.npz]
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "tools/llama.cpp-p3/build/bin/llama-qwse-moe"


def read_capture(path: Path) -> dict:
    b = Path(path).read_bytes()
    if b[:8] != b"QWSEMOE1":
        raise ValueError("not a QWSEMOE1 file")
    n_l, k, T, H, st = struct.unpack_from("<5i", b, 8)
    o = 28
    layers = list(struct.unpack_from(f"<{n_l}i", b, o)); o += 4 * n_l
    tokens = np.frombuffer(b, np.int32, T, o); o += 4 * T
    out = {"k": k, "n_tokens": T, "n_embd": H, "layers": {}, "tokens": tokens}
    for L in layers:
        ids = np.frombuffer(b, np.int32, T * k, o).reshape(T, k); o += 4 * T * k
        w = np.frombuffer(b, np.float32, T * k, o).reshape(T, k); o += 4 * T * k
        nr = np.frombuffer(b, np.float32, T * k, o).reshape(T, k); o += 4 * T * k
        rec = {"ids": ids, "w": w, "norm": nr}
        if st:
            rec["states"] = np.frombuffer(b, np.float16, T * H, o).reshape(T, H).astype(np.float32); o += 2 * T * H
        out["layers"][L] = rec
    if o != len(b):
        raise ValueError(f"trailing or missing bytes: parsed {o} of {len(b)}")
    if st and any(not r["states"].any() for r in out["layers"].values()):
        raise ValueError("states requested but none captured: the FFN-input tensor name differs for this graph")
    if any((r["ids"] < 0).any() for r in out["layers"].values()):
        raise ValueError("some tokens were not captured (ids = -1)")
    return out


def to_record(cap: dict, task_id: int, task_names: list[str], meta: dict) -> dict:
    rec = {"task": np.full(cap["n_tokens"], task_id, np.int16), "task_names": np.array(task_names),
           "meta": json.dumps(meta)}
    for L, r in cap["layers"].items():
        rec[f"layer{L}_ids"] = r["ids"].astype(np.int16)
        rec[f"layer{L}_w"] = r["w"].astype(np.float32)
        rec[f"layer{L}_norm"] = r["norm"].astype(np.float32)
    return rec


def write_tiny_qwen3moe(out: Path, tokenizer_from: Path, seed: int = 0, n_embd: int = 64, n_layer: int = 2,
                        n_exp: int = 8, k: int = 2, ffn: int = 32, heads: int = 4, kv: int = 2, head_dim: int = 16) -> dict:
    """Random-weight qwen3moe GGUF with a real Qwen tokenizer (copied), F32 tensors. Returns the weights."""
    sys.path.insert(0, str(ROOT / "tools/llama.cpp-p3/gguf-py"))
    from gguf import GGUFReader, GGUFValueType, GGUFWriter
    rng = np.random.default_rng(seed)
    src = GGUFReader(tokenizer_from, "r")
    vocab = len(src.fields["tokenizer.ggml.tokens"].data)
    w = GGUFWriter(str(out), "qwen3moe")
    w.add_name("qwse tiny qwen3moe (random, test only)")
    w.add_context_length(4096); w.add_embedding_length(n_embd); w.add_block_count(n_layer)
    w.add_feed_forward_length(ffn); w.add_expert_feed_forward_length(ffn)
    w.add_head_count(heads); w.add_head_count_kv(kv); w.add_key_length(head_dim); w.add_value_length(head_dim)
    w.add_rope_freq_base(1e6); w.add_layer_norm_rms_eps(1e-6)
    w.add_expert_count(n_exp); w.add_expert_used_count(k); w.add_file_type(0)
    for key, fld in src.fields.items():
        if key.startswith("tokenizer."):
            vt = GGUFValueType(fld.types[0])
            sub = GGUFValueType(fld.types[-1]) if vt == GGUFValueType.ARRAY else None
            w.add_key_value(key, fld.contents(), vt, sub_type=sub)
    W = {}
    def t(name, shape, scale=0.08):
        a = (rng.standard_normal(shape) * scale).astype(np.float32)
        W[name] = a
        w.add_tensor(name, a)
    W["token_embd.weight"] = (rng.standard_normal((vocab, n_embd)) * 0.5).astype(np.float32)
    w.add_tensor("token_embd.weight", W["token_embd.weight"])
    for L in range(n_layer):
        p = f"blk.{L}."
        for nm in ("attn_norm", "ffn_norm"):
            W[p + nm + ".weight"] = np.ones(n_embd, np.float32); w.add_tensor(p + nm + ".weight", W[p + nm + ".weight"])
        for nm in ("attn_q_norm", "attn_k_norm"):
            W[p + nm + ".weight"] = np.ones(head_dim, np.float32); w.add_tensor(p + nm + ".weight", W[p + nm + ".weight"])
        t(p + "attn_q.weight", (heads * head_dim, n_embd)); t(p + "attn_k.weight", (kv * head_dim, n_embd))
        t(p + "attn_v.weight", (kv * head_dim, n_embd)); t(p + "attn_output.weight", (n_embd, heads * head_dim))
        t(p + "ffn_gate_inp.weight", (n_exp, n_embd), 0.5)
        t(p + "ffn_gate_exps.weight", (n_exp, ffn, n_embd)); t(p + "ffn_up_exps.weight", (n_exp, ffn, n_embd))
        t(p + "ffn_down_exps.weight", (n_exp, n_embd, ffn))
    W["output_norm.weight"] = np.ones(n_embd, np.float32); w.add_tensor("output_norm.weight", W["output_norm.weight"])
    t("output.weight", (vocab, n_embd))
    w.write_header_to_file(); w.write_kv_data_to_file(); w.write_tensors_to_file(); w.close()
    return W


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="qwse-moe-capture")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("read"); p.add_argument("path", type=Path); p.add_argument("--task", default="corpus")
    p.add_argument("--record", type=Path)
    a = ap.parse_args(argv)
    cap = read_capture(a.path)
    print(f"{a.path}: {len(cap['layers'])} layers, k {cap['k']}, {cap['n_tokens']} tokens")
    if a.record:
        from .router import save_record
        save_record(a.record, to_record(cap, 0, [a.task], {"capture": str(a.path)}))
        print("->", a.record)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
