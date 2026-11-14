"""Expert pruning directly on a (quantised) GGUF: lossless byte slicing, no BF16 needed.

In llama.cpp GGUFs the expert tensors are [n_embd, ffn, n_expert] (ggml order, expert outermost) and the router
ffn_gate_inp is [n_embd, n_expert]: every expert is one contiguous block of bytes, whatever the quantisation.
Keeping a subset of experts is therefore an exact copy of those blocks; the expert count in the metadata is updated.
Used for the DEV pruning curve (20-50 %) without any download; the final model is rebuilt from BF16 by
qwse_p4.stream with the chosen keep-list.

  python -m qwse_p4.gguf_prune in.gguf keep.json out.gguf     (keep.json: {"<layer>": [expert ids]} or a REAP selection)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/llama.cpp-p3/gguf-py"))

EXPERT_T = re.compile(r"^blk\.(\d+)\.(ffn_(gate|up|down|gate_up)_exps\.(weight|bias|scale)|ffn_gate_inp\.weight|exp_probs_b\.bias)$")


def prune(src: Path, keep: dict, out: Path) -> dict:
    from gguf import GGUFReader, GGUFValueType, GGUFWriter
    if Path(out).exists():
        raise FileExistsError(out)
    r = GGUFReader(src, "r")
    arch = r.fields["general.architecture"].contents()
    n_exp = int(r.fields[f"{arch}.expert_count"].contents())
    k_used = int(r.fields[f"{arch}.expert_used_count"].contents())
    keep = {int(L): sorted(set(v)) for L, v in keep.items()}
    counts = {len(v) for v in keep.values()}
    if len(counts) != 1:
        raise ValueError(f"non-uniform expert counts {sorted(counts)}")
    n_new = counts.pop()
    if n_new < k_used:
        raise ValueError(f"{n_new} experts kept < {k_used} used per token")
    layers = {int(m.group(1)) for t in r.tensors if (m := EXPERT_T.match(t.name))}
    if set(keep) != layers:
        raise ValueError(f"keep-list layers {sorted(set(keep) ^ layers)} do not match the model's MoE layers")
    for L, v in keep.items():
        if v[-1] >= n_exp:
            raise ValueError(f"layer {L}: expert {v[-1]} >= {n_exp}")
    w = GGUFWriter(str(out), arch)
    for key, f in r.fields.items():
        if key.startswith("GGUF.") or key == "general.architecture":
            continue
        vt = GGUFValueType(f.types[0])
        sub = GGUFValueType(f.types[-1]) if vt == GGUFValueType.ARRAY else None
        val = n_new if key == f"{arch}.expert_count" else f.contents()
        w.add_key_value(key, val, vt, sub_type=sub)
    w.add_string("qwse.pruned_from", Path(src).name)
    w.add_string("qwse.keep_sha256", hashlib.sha256(json.dumps({str(k): v for k, v in sorted(keep.items())}).encode()).hexdigest())
    changed = 0
    for t in r.tensors:
        m = EXPERT_T.match(t.name)
        data = np.asarray(t.data)   # numpy order: expert axis FIRST (ggml's last); quantised types as byte rows
        if m:
            L = int(m.group(1))
            if int(t.shape[-1]) != n_exp or data.shape[0] != n_exp:
                raise ValueError(f"{t.name}: expert axis {int(t.shape[-1])}/{data.shape[0]} != {n_exp}")
            data = np.ascontiguousarray(data[keep[L]])
            changed += 1
        if data.dtype == np.uint8:
            w.add_tensor(t.name, data, raw_dtype=t.tensor_type)        # byte-shaped quantised / BF16 rows
        else:
            w.add_tensor(t.name, np.ascontiguousarray(data), raw_dtype=t.tensor_type)
    w.write_header_to_file()
    w.write_kv_data_to_file()
    w.write_tensors_to_file()
    w.close()
    return {"source": str(src), "output": str(out), "experts": [n_exp, n_new], "tensors_sliced": changed,
            "layers": len(keep)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="qwse-gguf-prune")
    ap.add_argument("src", type=Path)
    ap.add_argument("keep", type=Path)
    ap.add_argument("out", type=Path)
    a = ap.parse_args(argv)
    k = json.loads(a.keep.read_text())
    print(json.dumps(prune(a.src, k.get("keep", k), a.out), indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
