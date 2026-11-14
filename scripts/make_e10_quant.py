"""E10: mixed re-quantisation guided by a coding imatrix (QUANTISATION axis, reported separately from weights).

Every tensor is pinned to its source type except the overridden roles, which go to a lower-bit type.
The imatrix must be computed on the SAME (pruned) model, so shapes match.

  python scripts/make_e10_quant.py --base models/experimental/e6c_prune5_jako_off --imatrix checkpoints/imatrix_e6c/code_mix.gguf \
      --name e10a_e6c_ffnup_gate_q3k --rule 'ffn_(gate|up)=q3_k' --keep-layers 0 1 35
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from gguf import GGUFReader, GGMLQuantizationType as Q

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from weight_editor.gguf_writer import sha256_file  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", type=Path, required=True)
    ap.add_argument("--imatrix", type=Path, required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--rule", action="append", required=True,
                    help="'<role regex>=<type>' applied to blk.N.<role>.weight, e.g. 'ffn_(gate|up)=q3_k'")
    ap.add_argument("--only-from", default="q4_k", help="override only tensors whose source type is this")
    ap.add_argument("--keep-layers", type=int, nargs="*", default=[])
    args = ap.parse_args()
    base = args.base.resolve()
    src = base / "model.gguf"
    rules = [(re.compile(r.split("=")[0]), r.split("=")[1]) for r in args.rule]
    pins, changed = [], []
    for t in GGUFReader(src).tensors:
        if len(t.shape) < 2:
            continue
        typ = Q(t.tensor_type).name.lower()
        m = re.match(r"blk\.(\d+)\.(.+)\.weight$", t.name)
        if m and int(m.group(1)) not in args.keep_layers and typ == args.only_from:
            for rx, new in rules:
                if rx.fullmatch(m.group(2)):
                    changed.append(t.name)
                    typ = new
                    break
        pins.append(f"^{re.escape(t.name)}$={typ}")
    out = ROOT / "models/experimental" / args.name
    out.mkdir(parents=True, exist_ok=True)
    tf = out / "tensor_types.txt"
    tf.write_text("\n".join(pins) + "\n")
    cmd = [str(ROOT / "scripts/llama_tool.sh"), "quantize", "--allow-requantize", "--imatrix", str(args.imatrix.resolve()),
           "--tensor-type-file", str(tf), str(src), str(out / "model.gguf"), "Q4_K_M", "8"]
    log = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    (out / "quantize.log").write_text(log.stdout + log.stderr)
    if log.returncode != 0:
        raise SystemExit(f"llama-quantize failed, see {out / 'quantize.log'}")
    man = {"experiment": "E10 (quantisation axis)", "base": str(base.relative_to(ROOT)), "imatrix": str(args.imatrix),
           "rules": args.rule, "only_from": args.only_from, "keep_layers": args.keep_layers,
           "n_tensors_changed": len(changed), "changed": changed,
           "file_bytes": (out / "model.gguf").stat().st_size, "base_bytes": src.stat().st_size,
           "output_sha256": sha256_file(out / "model.gguf")}
    (out / "MANIFEST.json").write_text(json.dumps(man, indent=1))
    print(args.name, "changed", len(changed), "bytes", man["file_bytes"], "vs base", man["base_bytes"])


if __name__ == "__main__":
    main()
