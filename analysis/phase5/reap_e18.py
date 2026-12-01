"""Phase 5 A2-A4: routing capture on E18, REAP selection at r = 0.125 and 0.25, level-M check, prune (plan §1.1).

  python analysis/phase5/reap_e18.py capture GGUF OUTDIR      # llama-qwse-moe on calib-v1, one record per corpus
  python analysis/phase5/reap_e18.py select OUTDIR            # keep-lists r0125.json, r025.json
  python analysis/phase5/reap_e18.py mcheck GGUF OUTDIR       # slicing == masking on the router (64 probes/layer)

Corpora (calib-v1, none of them DEV or held-out data): code = py, c/cpp, rs, ts/js, bash, multi-file repo;
it, en, zh (prose; zh also the Chinese instructions and the code with Chinese comments); tools. calib-v1 has no
reasoning corpus, so the protected set is it, en, zh, code, tools (noted in the plan before any capture).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "phase4"))
from qwse_p4 import moe_capture, reap  # noqa: E402

CAL = ROOT / "phase4/corpora/calib-v1"
CORPORA = {
    "code": ["code_py.txt", "code_c_cpp.txt", "code_rs.txt", "code_ts_js.txt", "code_bash.txt", "repo_multifile.txt"],
    "it": ["prose_it.txt"], "en": ["prose_en.txt"],
    "zh": ["prose_zh.txt", "instr_zh.txt", "code_zh_comments.txt"],
    "tools": ["tools.txt"],
}
CHUNK_CHARS = 40_000          # well under 32k tokens for every script
RATIOS = {"r0125": 0.125, "r025": 0.25}
PROTECT, PROTECT_TOP, N_EXPERTS = ["code", "en", "it", "tools", "zh"], 16, 256


def chunks(text: str):
    i = 0
    while i < len(text):
        j = min(len(text), i + CHUNK_CHARS)
        if j < len(text):
            k = text.rfind("\n", i + CHUNK_CHARS // 2, j)
            j = k + 1 if k > 0 else j
        yield text[i:j]
        i = j


def capture(gguf: Path, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    env = {k: v for k, v in os.environ.items() if k != "LD_LIBRARY_PATH"}
    for name, files in CORPORA.items():
        rec_path = out / f"{name}.npz"
        if rec_path.exists():
            continue
        parts = []
        for f in files:
            for n, ch in enumerate(chunks((CAL / f).read_text())):
                txt = out / f"_{name}_{f}_{n}.txt"
                txt.write_text(ch)
                moe = out / f"_{name}_{f}_{n}.moe"
                cmd = [str(moe_capture.TOOL), "-m", str(gguf), "-ngl", "0", "-dev", "none", "--no-repack", "-c", "32768",
                       "-b", "2048", "-ub", "2048", "-t", "8", "-f", str(txt), "-o", str(moe)]
                r = subprocess.run(cmd, env=env, capture_output=True, text=True)
                if r.returncode != 0:
                    raise SystemExit(f"capture failed on {txt.name}: {r.stderr[-800:]}")
                cap = moe_capture.read_capture(moe)
                parts.append(cap)
                moe.unlink(); txt.unlink()
                print(json.dumps({"corpus": name, "file": f, "chunk": n, "tokens": cap["n_tokens"]}), flush=True)
        layers = sorted(parts[0]["layers"])
        rec = {"task": np.zeros(sum(p["n_tokens"] for p in parts), np.int16), "task_names": np.array([name]),
               "meta": json.dumps({"corpus": name, "files": files, "gguf": str(gguf)})}
        for L in layers:
            for key in ("ids", "w", "norm"):
                rec[f"layer{L}_{key}"] = np.concatenate([p["layers"][L][key] for p in parts])
        np.savez_compressed(rec_path, **rec)


def load(out: Path) -> dict:
    recs = {}
    for name in CORPORA:
        z = np.load(out / f"{name}.npz")
        recs[name] = {k: z[k] for k in z.files}
    return recs


def select(out: Path) -> None:
    scores = reap.corpus_scores(load(out), N_EXPERTS)
    for tag, r in RATIOS.items():
        sel = reap.select(scores, r, protect=PROTECT, protect_top=PROTECT_TOP)
        reap.save(sel, out / f"{tag}.json")
        lost = {n: round(float(np.mean([v["lost_share"][n] for v in sel["report"].values()])), 4) for n in CORPORA}
        print(json.dumps({"ratio": r, "kept_per_layer": len(next(iter(sel["keep"].values()))), "mean_lost_share": lost}))


def mcheck(gguf: Path, out: Path) -> None:
    """For each layer and keep-list: top-8 softmax routing over the kept rows (slice) equals routing with the removed
    experts' logits at -inf (mask), on 64 random unit inputs."""
    sys.path.insert(0, str(ROOT / "analysis/phase4/t1_pipeline"))
    import swe_layout_check as sl
    gp = sl.gp
    lay = gp.parse(gguf)
    mm = np.memmap(gguf, dtype=np.uint8, mode="r")
    rng = np.random.default_rng(0)
    worst = 0.0
    for tag in RATIOS:
        keep = json.loads((out / f"{tag}.json").read_text())["keep"]
        for L, kept in keep.items():
            t = next(x for x in lay.tensors if x.name == f"blk.{L}.ffn_gate_inp.weight")
            raw = np.asarray(mm[lay.data_start + t.offset: lay.data_start + t.offset + t.nbytes])
            W = gp.decode(raw, t.type, t.dims[1], t.dims[0]).astype(np.float64)       # (256, 2048)
            X = rng.standard_normal((64, W.shape[1])); X /= np.linalg.norm(X, axis=1, keepdims=True)
            logits = X @ W.T
            kept = np.array(kept)
            def route(lg):
                top = np.argsort(-lg, axis=1)[:, :8]
                p = np.exp(lg - lg.max(axis=1, keepdims=True)); p /= p.sum(axis=1, keepdims=True)
                w = np.take_along_axis(p, top, 1); w /= w.sum(axis=1, keepdims=True)
                return top, w
            ts, ws = route(logits[:, kept]); ts = kept[ts]
            masked = np.full_like(logits, -np.inf); masked[:, kept] = logits[:, kept]
            tm, wm = route(masked)
            if not (np.sort(ts, 1) == np.sort(tm, 1)).all():
                raise SystemExit(f"{tag} layer {L}: slice and mask pick different experts")
            worst = max(worst, float(np.abs(np.sort(ws, 1) - np.sort(wm, 1)).max()))
    print(json.dumps({"mcheck": "ok" if worst <= 1e-6 else "FAIL", "max_abs_diff": worst}))
    if worst > 1e-6:
        raise SystemExit(1)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "capture":
        capture(Path(sys.argv[2]), Path(sys.argv[3]))
    elif cmd == "select":
        select(Path(sys.argv[2]))
    elif cmd == "mcheck":
        mcheck(Path(sys.argv[2]), Path(sys.argv[3]))
