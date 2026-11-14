"""E6: activation-guided structured FFN pruning on top of E5b-b.

Importance of neuron i in layer l = weighted mean of its normalised energy (E4 imatrix, analysis/languages/
activation_by_corpus.npz) over the domains we must keep:
    code (7 corpora) 0.6, English (docs_en, ui_en) 0.2, Italian (docs_it, ui_it) 0.2.
In every layer except 0 and 35 (most sensitive in E2), remove the lowest-importance neurons, a fraction
--frac of the layer rounded down to a multiple of 256. Layers 1-4 are counted on top of what E5b-b already
removed. gate/up rows byte-exact; ffn_down requantised to its original type with every other tensor pinned.

  python scripts/make_e6_prune.py --frac 0.10
  python scripts/make_e6_prune.py --frac 0.10 --random-control 0     (same counts, random neurons)
  python scripts/make_e6_prune.py --requant-only                     (all ffn_down requantised, nothing removed)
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

BASE = ROOT / "models/experimental/e5b_remove_dead_thr0.1"
CODE = ["code_python", "code_c", "code_cpp", "code_rust", "code_java", "code_ts", "code_bash"]


def reasoning_energy() -> np.ndarray:
    """Normalised FFN input energy on the original's DEV thinking traces (Phase 2, E6r)."""
    r = GGUFReader(ROOT / "checkpoints/imatrix_reason/orig.gguf")
    t = {x.name: np.asarray(x.data) for x in r.tensors}
    e = np.stack([t[f"blk.{l}.ffn_down.weight.in_sum2"] / t[f"blk.{l}.ffn_down.weight.counts"][0] for l in range(36)])
    return e / e.sum(1, keepdims=True)


def importance(kind: str = "e4") -> np.ndarray:
    E = np.load(ROOT / "analysis/languages/activation_by_corpus.npz")
    norm = lambda c: E[c] / E[c].sum(1, keepdims=True)  # noqa: E731
    code = sum(norm(c) for c in CODE) / len(CODE)
    en = (norm("docs_en") + norm("ui_en")) / 2
    it = (norm("docs_it") + norm("ui_it")) / 2
    if kind == "reason_mix":  # E6r: half of the weight on the model's own reasoning text
        return 0.35 * code + 0.35 * reasoning_energy() + 0.15 * en + 0.15 * it
    return 0.6 * code + 0.2 * en + 0.2 * it


def check_memory(need_gib: float = 4.0) -> None:
    """Refuse to start when another model job holds the shared memory or RAM is short."""
    import subprocess as sp
    busy = sp.run(["pgrep", "-x", "llama-perplexit"], capture_output=True).returncode == 0 or \
        sp.run(["pgrep", "-x", "llama-server"], capture_output=True).returncode == 0 or \
        sp.run(["pgrep", "-x", "llama-imatrix"], capture_output=True).returncode == 0
    avail = int(next(l for l in open("/proc/meminfo") if l.startswith("MemAvailable")).split()[1]) / 2**20
    if busy or avail < need_gib:
        raise SystemExit(f"refusing to run: model job running={busy}, MemAvailable={avail:.1f} GiB < {need_gib}")


def main() -> None:
    check_memory()
    ap = argparse.ArgumentParser()
    ap.add_argument("--frac", type=float, default=0.10)
    ap.add_argument("--random-control", type=int, metavar="SEED")
    ap.add_argument("--requant-only", action="store_true")
    ap.add_argument("--importance", choices=["e4", "reason_mix"], default="e4")
    args = ap.parse_args()
    imp = importance(args.importance)
    removed_e5b = {int(k): np.array(v) for k, v in json.loads((BASE / "neurons.json").read_text()).items()}
    ed = GGUFEditor(BASE / "model.gguf")
    n_ff = ed._per_layer(f"{ed.arch}.feed_forward_length")
    sel, overrides = {}, []
    for l in range(len(n_ff)):
        kept_orig = np.setdiff1d(np.arange(imp.shape[1]), removed_e5b.get(l, np.array([], int)))
        k = 0 if (args.requant_only or l in (0, len(n_ff) - 1)) else int(args.frac * 12288) // 256 * 256
        k = min(k, len(kept_orig) - 256)
        if args.random_control is not None:
            local = np.sort(np.random.default_rng(args.random_control + l).choice(len(kept_orig), k, replace=False))
        else:
            local = np.argsort(imp[l][kept_orig])[:k]   # positions in the current (pruned) FFN
        if args.requant_only or k > 0:
            # Q8_0 intermediate (~49 MiB per layer instead of 185 MiB in F32): the first run kept 34 F32
            # tensors in RAM (~6.3 GiB) next to a GPU job and triggered the OOM killer (2026-11-08 09:50)
            ed.remove_ffn_neurons(l, np.sort(local), down_type=Q.Q8_0)
            sel[l] = sorted(int(x) for x in kept_orig[np.sort(local)])  # original neuron ids
    name = ("e6_requant_ctrl" if args.requant_only else f"e6_prune{int(args.frac * 100)}"
            + (f"_random{args.random_control}" if args.random_control is not None else "")
            + ("_reason" if args.importance == "reason_mix" else ""))
    out = ROOT / "models/experimental" / name
    out.mkdir(parents=True, exist_ok=True)
    tmp = ROOT / "checkpoints" / f"{name}_f32down.gguf"
    ed.write(tmp, {"intermediate": True})
    src_types = {t.name: Q(t.tensor_type) for t in GGUFReader(BASE / "model.gguf").tensors}
    pins = [f"^{re.escape(n)}$={q.name.lower()}" for n, q in src_types.items() if n.endswith(".weight") and q not in (Q.F32,)]
    tf = ROOT / "checkpoints" / f"{name}_types.txt"
    tf.write_text("\n".join(pins) + "\n")
    log = subprocess.run([str(ROOT / "scripts/llama_tool.sh"), "quantize", "--allow-requantize", "--tensor-type-file", str(tf),
                          str(tmp), str(out / "model.gguf"), "Q4_K_M", "8"], capture_output=True, text=True)
    (out / "quantize.log").write_text(log.stdout + log.stderr)
    tmp.unlink(missing_ok=True); tf.unlink(missing_ok=True); tmp.with_name("MANIFEST.json").unlink(missing_ok=True)
    if log.returncode != 0:
        raise SystemExit("llama-quantize failed, see quantize.log")
    total = sum(len(v) for v in sel.values()) if not args.requant_only else 0
    man = {"experiment": "E6", "base": "e5b_remove_dead_thr0.1", "frac_per_layer": args.frac,
           "random_control": args.random_control, "requant_only": args.requant_only,
           "importance": ("0.35 code + 0.35 reasoning (DEV traces imatrix) + 0.15 en + 0.15 it" if args.importance == "reason_mix" else "0.6 code + 0.2 en + 0.2 it, normalised imatrix energy (E4)"),
           "n_removed": total, "output_sha256": sha256_file(out / "model.gguf"),
           "file_bytes": (out / "model.gguf").stat().st_size}
    (out / "MANIFEST.json").write_text(json.dumps(man, indent=1))
    if not args.requant_only:
        (out / "neurons.json").write_text(json.dumps(sel))
    print(name, "removed", total, "bytes", man["file_bytes"])


if __name__ == "__main__":
    main()
