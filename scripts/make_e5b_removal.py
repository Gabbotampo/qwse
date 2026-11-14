"""E5b-b: REMOVE the weight-dead FFN neurons of layers 1-4 (non-uniform FFN width, needs the patched runtime).

Steps:
  1. per layer, remove the k lowest-score neurons among the weight-dead set, with k = largest multiple of
     256 not above the dead count (ffn_down needs n_ff % 256 == 0);
  2. gate/up rows dropped byte-exactly; ffn_down written as F32 to an intermediate file in checkpoints/;
  3. llama-quantize --allow-requantize back to Q4_K_M, forcing each edited ffn_down to its ORIGINAL type;
  4. verify that every tensor not edited is byte-identical to the source, and that the kept gate/up rows
     are byte-identical to the corresponding source rows.
--control-requant-only: same pipeline but removes nothing (isolates the requantisation noise of ffn_down).

  python scripts/make_e5b_removal.py [--control-requant-only]
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from gguf import GGUFReader, GGMLQuantizationType as Q

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from weight_editor.gguf_writer import GGUFEditor, sha256_file  # noqa: E402

SRC = ROOT / "models/working/qwen3-8b-uncensored-Q4_K_M.gguf"
LAYERS = [1, 2, 3, 4]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--thr", type=float, default=0.1)
    ap.add_argument("--control-requant-only", action="store_true")
    args = ap.parse_args()
    nn = np.load(ROOT / "analysis/tensors/structure_scores.npz")["ffn_neuron_norm"]
    gm = float(np.median(nn))
    name = "e5b_requant_ctrl" if args.control_requant_only else f"e5b_remove_dead_thr{args.thr:g}"
    out_dir = ROOT / "models/experimental" / name
    tmp = ROOT / "checkpoints" / f"{name}_f32down.gguf"
    ed = GGUFEditor(SRC)
    removed, overrides = {}, []
    for l in LAYERS:
        dead = np.where(nn[l] < args.thr * gm)[0]
        k = 0 if args.control_requant_only else (len(dead) // 256) * 256
        idx = dead[np.argsort(nn[l][dead])[:k]]          # the k weakest among the dead set
        orig_q = ed.tensors[f"blk.{l}.ffn_down.weight"]["qtype"]
        ed.remove_ffn_neurons(l, idx, down_type=Q.F32)  # k = 0 still rewrites ffn_down as F32 (control)
        removed[l] = sorted(int(i) for i in idx)
        overrides.append(f"blk\\.{l}\\.ffn_down\\.weight={orig_q.name.lower()}")
    ed.write(tmp, {"intermediate": True})
    out_dir.mkdir(parents=True, exist_ok=True)
    dst = out_dir / "model.gguf"
    # pin EVERY tensor to its original type: this llama-quantize version assigns Q4_K/Q6_K to ffn_down
    # differently from the tool that produced the source file (verified: 19 untouched ffn_down changed type)
    pins = [f"^{re.escape(t.name)}$={Q(t.tensor_type).name.lower()}" for t in GGUFReader(SRC).tensors
            if len(t.shape) > 1]
    type_file = ROOT / "checkpoints" / f"{name}_tensor_types.txt"
    type_file.write_text("\n".join(pins) + "\n")
    cmd = [str(ROOT / "scripts/llama_tool.sh"), "quantize", "--allow-requantize", "--tensor-type-file", str(type_file)]
    cmd += [str(tmp), str(dst), "Q4_K_M", "8"]
    log = subprocess.run(cmd, capture_output=True, text=True)
    (out_dir / "quantize.log").write_text(log.stdout + log.stderr)
    if log.returncode != 0:
        raise SystemExit(f"llama-quantize failed, see {out_dir / 'quantize.log'}")
    tmp.unlink()
    type_file.unlink()
    tmp.with_name("MANIFEST.json").unlink(missing_ok=True)

    # ---- verification against the source
    a, b = GGUFReader(SRC), GGUFReader(dst)
    A = {t.name: t for t in a.tensors}
    report = {"identical": 0, "edited": [], "mismatch": []}
    for t in b.tensors:
        s = A[t.name]
        l = int(t.name.split(".")[1]) if t.name.startswith("blk.") else None
        role = t.name.split(".")[2] if l is not None else None
        if l in LAYERS and role in ("ffn_gate", "ffn_up"):
            keep = np.setdiff1d(np.arange(s.data.shape[0]), removed[l])
            ok = s.tensor_type == t.tensor_type and np.array_equal(np.asarray(s.data)[keep], np.asarray(t.data))
            report["edited"].append({"tensor": t.name, "kept_rows_byte_identical": bool(ok)})
            if not ok:
                report["mismatch"].append(t.name)
        elif l in LAYERS and role == "ffn_down":
            report["edited"].append({"tensor": t.name, "type": Q(t.tensor_type).name, "orig_type": Q(s.tensor_type).name,
                                     "shape": [int(x) for x in t.shape]})
            if t.tensor_type != s.tensor_type:
                report["mismatch"].append(t.name)
        elif s.tensor_type == t.tensor_type and np.array_equal(np.asarray(s.data), np.asarray(t.data)):
            report["identical"] += 1
        else:
            report["mismatch"].append(t.name)
    manifest = {"experiment": "E5b-b" + (" control: requant only" if args.control_requant_only else ""),
                "source": str(SRC), "output_sha256": sha256_file(dst), "layers": LAYERS,
                "removed_per_layer": {l: len(v) for l, v in removed.items()},
                "n_neurons": int(sum(len(v) for v in removed.values())),
                "method": ("ffn_down of layers 1-4 dequantized to F32 and requantized to its original type, nothing removed"
                           if args.control_requant_only else
                           "remove weight-dead FFN neurons (multiple of 256 per layer): gate/up rows byte-exact, ffn_down requantized to original type"),
                "quantize_overrides": overrides, "verification": report,
                "file_bytes": dst.stat().st_size, "source_bytes": SRC.stat().st_size}
    (out_dir / "MANIFEST.json").write_text(json.dumps(manifest, indent=1))
    if not args.control_requant_only:
        (out_dir / "neurons.json").write_text(json.dumps(removed))
    print(json.dumps({k: manifest[k] for k in ("experiment", "removed_per_layer", "n_neurons", "file_bytes", "source_bytes")}))
    print("identical tensors:", report["identical"], "edited:", report["edited"], "MISMATCH:", report["mismatch"])


if __name__ == "__main__":
    main()
