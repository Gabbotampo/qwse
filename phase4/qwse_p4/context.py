"""qwse-context-profiler: memory model of a checkpoint at 4k-64k context, and parsers for measured runs.

Analytic part (from an inspector JSON): weights, KV cache of the full-attention layers, fixed recurrent state of
linear-attention (Gated DeltaNet) layers, compute buffers (estimate), against this machine's limits (RAM, GTT).
Measured part: llama-bench JSONL (prefill/decode at depth) and janas-bench text tables, normalised to one format.

  python -m qwse_p4.context plan analysis/phase4/architectures/Qwen__Qwen3.6-35B-A3B.arch.json --weights-gb 21.2
  python -m qwse_p4.context parse-llama results/p3_speed/b2/wg16.jsonl
  python -m qwse_p4.context parse-janas results/p3_janas/auto.txt
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

CACHE_BYTES = {"f16": 2.0, "bf16": 2.0, "q8_0": 34 / 32, "q4_0": 18 / 32, "f32": 4.0}
CONTEXTS = [4096, 8192, 16384, 32768, 65536]
GiB = 2**30


def kv_bytes_per_token(s: dict, cache: str = "q8_0") -> float:
    n_attn = len(s.get("attention_layers") or []) or (s.get("layers") or 0)
    return 2 * n_attn * (s.get("kv_heads") or 0) * (s.get("head_dim") or 0) * CACHE_BYTES[cache]


def recurrent_state_bytes(cfg: dict, n_linear: int) -> float:
    """Gated DeltaNet: per layer a [heads_v, k_dim, v_dim] float32 state plus the conv window."""
    hv, dk, dv = cfg.get("linear_num_value_heads"), cfg.get("linear_key_head_dim"), cfg.get("linear_value_head_dim")
    hk = cfg.get("linear_num_key_heads")
    if not (hv and dk and dv and n_linear):
        return 0.0
    conv = (2 * (hk or hv) * dk + hv * dv) * 4 * 4  # conv kernel 4, channels of q,k,v, float32
    return n_linear * (hv * dk * dv * 4 + conv)


def plan(arch: dict, weights_gb: float, cache: str = "q8_0", ram_gib: float = 15.0, gtt_gib: float = 7.49,
         buffer_frac: float = 0.06) -> dict:
    s = arch["summary"]
    cfg = s.get("config_subset", {})
    kv_tok = kv_bytes_per_token(s, cache)
    rec = recurrent_state_bytes(cfg, len(s.get("linear_attention_layers") or []))
    rows = []
    for n in CONTEXTS:
        kv = kv_tok * n
        buf = buffer_frac * weights_gb * 1e9 + 0.25 * GiB * n / 32768  # compute buffers grow with ubatch x ctx
        total = weights_gb * 1e9 + kv + rec + buf
        rows.append({"ctx": n, "kv_gib": kv / GiB, "recurrent_gib": rec / GiB, "buffers_gib": buf / GiB,
                     "total_gib": total / GiB, "fits_gtt_all_on_gpu": total / GiB <= gtt_gib,
                     "fits_ram": total / GiB <= ram_gib - 3.0})
    return {"model": arch.get("repo"), "cache": cache, "kv_bytes_per_token": kv_tok, "recurrent_state_bytes": rec,
            "weights_gb": weights_gb, "limits": {"ram_gib": ram_gib, "gtt_gib": gtt_gib, "desktop_reserve_gib": 3.0},
            "rows": rows, "note": "estimate; measure with llama-bench -d / janas-bench --ctx before deciding"}


def parse_llama_bench(path: Path) -> list[dict]:
    out = []
    for line in Path(path).read_text().splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        r = json.loads(line)
        kind = "prefill" if r.get("n_prompt", 0) > 0 and r.get("n_gen", 0) == 0 else "decode"
        out.append({"runtime": "llama.cpp", "kind": kind, "depth": r.get("n_depth", 0),
                    "tokens": r.get("n_prompt") if kind == "prefill" else r.get("n_gen"),
                    "tok_s": r.get("avg_ts"), "stdev": r.get("stddev_ts"), "threads": r.get("n_threads"),
                    "ngl": r.get("n_gpu_layers"), "cache": r.get("type_k")})
    return out


def parse_janas_bench(path: Path) -> list[dict]:
    """Rows: '<n> threads[ + GPU][ + NPU]  <prefill> tok/s  <decode> tok/s  [<mtp greedy> tok/s  <mtp sampled> tok/s]  cache'."""
    out = []
    for line in Path(path).read_text().splitlines():
        m = re.match(r"\s*(\d+) threads((?: \+ (?:GPU|NPU))*)\s+(.*)", line)
        if not m:
            continue
        v = [float(x) for x in re.findall(r"([0-9.]+) tok/s", m.group(3))]
        if len(v) < 2:
            continue
        hit = re.search(r"([0-9.]+)%\s*$", line)
        out.append({"runtime": "janas", "threads": int(m.group(1)), "devices": m.group(2).strip(" +") or "cpu",
                    "prefill_tok_s": v[0], "decode_tok_s": v[1],
                    "mtp_greedy_tok_s": v[2] if len(v) > 2 else None, "mtp_sampled_tok_s": v[3] if len(v) > 3 else None,
                    "expert_cache_hit_pct": float(hit.group(1)) if hit else None})
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="qwse-context-profiler")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan"); p.add_argument("arch", type=Path); p.add_argument("--weights-gb", type=float, required=True)
    p.add_argument("--cache", default="q8_0", choices=list(CACHE_BYTES))
    p = sub.add_parser("parse-llama"); p.add_argument("path", type=Path)
    p = sub.add_parser("parse-janas"); p.add_argument("path", type=Path)
    a = ap.parse_args(argv)
    if a.cmd == "plan":
        r = plan(json.loads(a.arch.read_text()), a.weights_gb, a.cache)
        print(f"{r['model']}: KV {r['kv_bytes_per_token'] / 1024:.1f} KiB/token ({a.cache}), recurrent state "
              f"{r['recurrent_state_bytes'] / 2**20:.1f} MiB")
        for row in r["rows"]:
            print(f"  ctx {row['ctx']:6d}: KV {row['kv_gib']:.2f} GiB, total ~{row['total_gib']:.1f} GiB, "
                  f"all-on-GPU {'yes' if row['fits_gtt_all_on_gpu'] else 'no'}, RAM {'ok' if row['fits_ram'] else 'no'}")
        return 0
    rows = parse_llama_bench(a.path) if a.cmd == "parse-llama" else parse_janas_bench(a.path)
    print(json.dumps(rows, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
