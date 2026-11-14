"""Phase 3 / B3: quantise a kept F16 intermediate (make_e13_donor.py --keep-f16) to another GGUF format.
One quantisation from F16 only, never a requantisation of a Q4 file.

  python scripts/quant_from_f16.py --f16 checkpoints/p3/e16_f16.gguf --name p3q_e16_q4_0 --ftype Q4_0 \
      --imatrix checkpoints/imatrix_e13/orig_mix.gguf
  # keep the per-tensor types of an existing model, but change some of them:
  python scripts/quant_from_f16.py ... --ftype Q4_K_M --pins-from models/experimental/e16_nemotron_lam0.15/model.gguf \
      --override 'output\\.weight=q4_k'
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from gguf import GGMLQuantizationType as Q, GGUFReader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from weight_editor.gguf_writer import sha256_file  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--f16", type=Path, required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--ftype", required=True)
    ap.add_argument("--imatrix", type=Path)
    ap.add_argument("--pins-from", type=Path, help="copy the per-tensor types of this GGUF")
    ap.add_argument("--override", action="append", default=[], help="'regex=type', first match wins")
    args = ap.parse_args()
    out = ROOT / "models/experimental" / args.name / "model.gguf"
    if out.exists():
        raise SystemExit(f"{out} exists, refusing to overwrite")
    out.parent.mkdir(parents=True)
    overrides = [(re.compile(o.split("=")[0]), o.split("=")[1].lower()) for o in args.override]
    pins = []
    if args.pins_from:
        for t in GGUFReader(args.pins_from, "r").tensors:
            if Q(t.tensor_type) != Q.F32:
                q = next((ty for rx, ty in overrides if rx.search(t.name)), Q(t.tensor_type).name.lower())
                pins.append(f"^{re.escape(t.name)}$={q}")
    else:
        for t in GGUFReader(args.f16, "r").tensors:
            q = next((ty for rx, ty in overrides if rx.search(t.name)), None)
            if q:
                pins.append(f"^{re.escape(t.name)}$={q}")
    cmd = [str(ROOT / "scripts/llama_tool.sh"), "quantize"]
    if args.imatrix:
        cmd += ["--imatrix", str(args.imatrix)]
    if pins:
        tf = out.parent / "types.txt"
        tf.write_text("\n".join(pins) + "\n")
        cmd += ["--tensor-type-file", str(tf)]
    cmd += [str(args.f16), str(out), args.ftype]
    log = subprocess.run(cmd, capture_output=True, text=True)
    (out.parent / "quantize.log").write_text(log.stdout + log.stderr)
    if log.returncode != 0:
        raise SystemExit("quantize failed, see quantize.log")
    types = {}
    for t in GGUFReader(out, "r").tensors:
        types[Q(t.tensor_type).name] = types.get(Q(t.tensor_type).name, 0) + int(t.n_bytes)
    man = {"experiment": "P3-B3 quantisation format", "source_f16": str(args.f16), "ftype": args.ftype,
           "imatrix": str(args.imatrix) if args.imatrix else None, "pins_from": str(args.pins_from) if args.pins_from else None,
           "overrides": args.override, "bytes_by_type": types, "file_bytes": out.stat().st_size,
           "output_sha256": sha256_file(out), "undo": "delete the folder; E16 and originals untouched"}
    (out.parent / "MANIFEST.json").write_text(json.dumps(man, indent=1))
    print(args.name, out.stat().st_size, man["output_sha256"])


if __name__ == "__main__":
    main()
