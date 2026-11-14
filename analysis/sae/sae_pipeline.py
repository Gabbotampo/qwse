"""Phase 3 / C: Qwen-Scope SAE (TopK, 65 536 features, k = 50, resid_post) on our models. Inference only, no training.

collect: for one model, run llama-qwse-hidden on every probe text (identical texts for every model, so the
         comparison is paired token by token), keep the residual after layers 12/20/28, label every token
         (prompt / think / code / prose) and encode it with the SAE, one layer at a time.
         Output per (model, layer): sparse codes (top-50 indices + values), per-token reconstruction error,
         token ids, labels, text ids. Raw residuals are deleted afterwards (a 1/16 subsample is kept).

  python analysis/sae/sae_pipeline.py collect --tag e16 --model models/experimental/e16_nemotron_lam0.15/model.gguf

SAE files are read with weight_editor/pt_reader.py (restricted unpickler, memory-mapped, no torch).
Encoding follows the model card exactly: pre = x @ W_enc^T + b_enc, keep the top 50, reconstruction
x_hat = W_dec @ a + b_dec.
"""
from __future__ import annotations

import argparse
import json
import os
import struct
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from weight_editor.pt_reader import load_pt  # noqa: E402

SAE_DIR = Path("$QWSE_DATA/QWSE/downloads/Qwen__SAE-Res-Qwen3-8B-Base-W64K-L0_50")
LAYERS = (12, 20, 28)
K = 50
OUT = ROOT / "checkpoints" / "sae"
PROBE = ROOT / "analysis" / "sae" / "probe_v1"
HIDDEN = ROOT / "tools" / "llama.cpp" / "build" / "bin" / "llama-qwse-hidden"


def probe_texts() -> list[tuple[str, str, str]]:
    """(text_id, category, text). DEV material only: calib-think traces of the original model (prompt +
    response) and the nll-v1 language corpora. Frozen as probe-v1 the first time it is written."""
    items = []
    for f in sorted((ROOT / "checkpoints/calib_think/orig").glob("*.json")):
        d = json.loads(f.read_text())
        cat = "humaneval_dev" if d["id"].startswith("he_") else "calib_" + d["id"].split("_")[0]
        items.append((d["id"], cat, d["prompt"] + d["response"]))
    for c in ("docs_en", "docs_it", "ui_zh"):
        p = ROOT / "benchmarks/corpora/nll-v1" / f"{c}.txt"
        if p.exists():
            items.append((c, "lang_" + c, p.read_text()[:12000]))
    for f in sorted((PROBE / "extra").glob("*.json")) if (PROBE / "extra").exists() else []:
        d = json.loads(f.read_text())
        items.append((d["id"], d["category"], d["prompt"] + d["response"]))
    return items


def read_hid(path: Path):
    with open(path, "rb") as f:
        assert f.read(8) == b"QWSEHID2"
        n, nl, ne, nt = struct.unpack("<4i", f.read(16))
        pos = np.frombuffer(f.read(4 * n), np.int32)
        tok = np.frombuffer(f.read(4 * n), np.int32)
        f.read(12 * n)
        data = np.frombuffer(f.read(), np.float16).reshape(n, nl, ne)
    return pos, tok, data


def label_tokens(pieces: list[str]) -> np.ndarray:
    """0 prompt (before the assistant turn), 1 think, 2 code (inside ``` fences of the answer), 3 prose."""
    lab = np.zeros(len(pieces), np.int8)
    state, buf = 0, ""
    in_code = False
    for i, p in enumerate(pieces):
        buf += p
        if state == 0 and buf.endswith("<|im_start|>assistant\n"):
            lab[i] = 0
            state = 3
            continue
        if state in (1, 2, 3):
            if "<think>" in p:
                state = 1
            elif "</think>" in p:
                lab[i] = 1
                state = 3
                continue
            elif state != 1 and "```" in p:
                in_code = not in_code
                lab[i] = 2
                continue
            lab[i] = 1 if state == 1 else (2 if in_code else 3)
        else:
            lab[i] = 0
    return lab


def collect(tag: str, model: Path) -> None:
    from gguf import GGUFReader
    vocab = [(p if isinstance(p, str) else bytes(p).decode("utf-8", "replace")) for p in GGUFReader(model, "r").fields["tokenizer.ggml.tokens"].contents()]
    out = OUT / tag
    out.mkdir(parents=True, exist_ok=True)
    tmp = out / "tmp"
    tmp.mkdir(exist_ok=True)
    items = probe_texts()
    (out / "probe_manifest.json").write_text(json.dumps([(i, c, len(t)) for i, c, t in items], indent=0))
    meta = {"tokens": [], "labels": [], "text_idx": [], "position": []}
    env = {k: v for k, v in os.environ.items() if k not in ("LD_LIBRARY_PATH", "QWSE_MARK_IDS")}
    for ti, (tid, cat, text) in enumerate(items):
        src = tmp / f"{tid}.txt"
        src.write_text(text)
        hid = tmp / f"{tid}.hid"
        t0 = time.time()
        r = subprocess.run([str(HIDDEN), "-m", str(model), "-ngl", "99", "-c", "12288", "-b", "512", "-ub", "512",
                            "-fa", "on", "--parse-special", "-f", str(src), "-o", str(hid)],
                           capture_output=True, text=True, env=env)
        if r.returncode != 0:
            raise SystemExit(f"{tid}: qwse-hidden failed\n{r.stderr[-2000:]}")
        pos, tok, data = read_hid(hid)
        pieces = [vocab[t] .replace("Ġ", " ").replace("Ċ", "\n") for t in tok]
        lab = label_tokens(pieces)
        for l in LAYERS:
            np.save(tmp / f"l{l}_{ti:03d}.npy", np.ascontiguousarray(data[:, l, :]))
        meta["tokens"].append(tok.copy())
        meta["labels"].append(lab)
        meta["text_idx"].append(np.full(len(tok), ti, np.int32))
        meta["position"].append(pos.copy())
        hid.unlink()
        src.unlink()
        print(f"{tid:22s} {cat:16s} {len(tok):6d} tokens {time.time() - t0:5.0f} s", flush=True)
    m = {k: np.concatenate(v) for k, v in meta.items()}
    np.savez(out / "tokens.npz", **m)
    for l in LAYERS:
        files = sorted(tmp.glob(f"l{l}_*.npy"))
        encode_layer(files, l, out)
        np.save(out / f"resid_l{l}_sub16.npy", np.concatenate([np.load(f)[::16] for f in files]))
        for f in files:
            f.unlink()
    tmp.rmdir()


def load_sae(layer: int):
    sd = load_pt(SAE_DIR / f"layer{layer}.sae.pt")
    return (np.asarray(sd["W_enc"], np.float32), np.asarray(sd["b_enc"], np.float32),
            np.asarray(sd["W_dec"], np.float32), np.asarray(sd["b_dec"], np.float32))


def encode_layer(files: list, layer: int, out: Path, chunk: int = 256) -> None:
    """Encode the residuals of every probe text (one .npy per text, fp16) with the layer's SAE."""
    t0 = time.time()
    W_enc, b_enc, W_dec, b_dec = load_sae(layer)
    Wd_T = np.ascontiguousarray(W_dec.T)   # [65536, 4096]: row f = decoder direction of feature f
    del W_dec
    n = sum(np.load(f, mmap_mode="r").shape[0] for f in files)
    mean = sum(np.load(f).astype(np.float64).sum(0) for f in files) / n
    idx = np.empty((n, K), np.int32)
    val = np.empty((n, K), np.float16)
    err2 = np.empty(n, np.float32)
    var2 = np.empty(n, np.float32)
    o = 0
    for f in files:
        xs = np.load(f).astype(np.float32)
        for a in range(0, len(xs), chunk):
            xb = xs[a:a + chunk]
            pre = xb @ W_enc.T + b_enc
            top = np.argpartition(-pre, K, axis=1)[:, :K]
            v = np.take_along_axis(pre, top, axis=1)
            rec = np.einsum("bk,bkd->bd", v, Wd_T[top]) + b_dec
            m = len(xb)
            idx[o:o + m], val[o:o + m] = top, v
            err2[o:o + m] = ((xb - rec) ** 2).sum(1)
            var2[o:o + m] = ((xb - mean) ** 2).sum(1)
            o += m
    np.savez(out / f"codes_l{layer}.npz", idx=idx, val=val, err2=err2, var2=var2)
    print(f"layer {layer}: {n} tokens encoded in {time.time() - t0:.0f} s, FVU {err2.sum() / var2.sum():.4f}", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("collect")
    c.add_argument("--tag", required=True)
    c.add_argument("--model", type=Path, required=True)
    args = ap.parse_args()
    if args.cmd == "collect":
        collect(args.tag, args.model)


if __name__ == "__main__":
    main()
