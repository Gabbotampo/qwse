"""E12 step 1: residual-stream direction separating "reflection" steps from "execution" steps in the
original model's DEV thinking traces (SEAL-style analysis, training-free, closed form: difference of means).

Pipeline:
  1. for each DEV trace in checkpoints/calib_think/<tag>/, run tools/llama.cpp llama-qwse-hidden on
     prompt+response, capturing l_out of layers 0..34 at every paragraph break inside <think> (marks);
  2. classify the step that FOLLOWS each mark from its first tokens:
       reflection = Wait / But wait / Hmm / Alternatively / Actually / Let me (re)check|verify|double-check / Hold on / Oh
       execution  = every other step;
  3. per layer: d_l = mean(execution) - mean(reflection); separability = AUC of the projection on d_l
     (directions from even-indexed traces, AUC on odd-indexed traces: no in-sample optimism);
  4. save directions (npy) and control-vector GGUFs (direction.<l>) for runtime screening.

  python analysis/reasoning/reflection_direction.py --tag orig
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "tools" / "llama.cpp" / "build" / "bin" / "llama-qwse-hidden"
MODEL = ROOT / "models" / "working" / "qwen3-8b-uncensored-Q4_K_M.gguf"
OUT = ROOT / "analysis" / "reasoning"
# prose paragraph breaks: "\n\n", ".\n\n", ":\n\n", "?\n\n", "!\n\n", ").\n\n", "...\n\n", ")\n\n"
MARK_IDS = [271, 382, 1447, 1939, 2219, 3593, 2146, 692]
THINK_END = 151668
REFLECT = re.compile(r"^\s*(Wait|But wait|Hmm|Alternatively|Actually|Hold on|Oh,|Oh |"
                     r"Let me (re-?check|check again|double[- ]check|verify|re-?examine|think again|re-?read)|"
                     r"No, wait|But actually|However, wait)")


def vocab() -> list[str]:
    from gguf import GGUFReader
    r = GGUFReader(MODEL, "r")
    f = r.fields["tokenizer.ggml.tokens"]
    return [bytes(f.parts[i]).decode("utf-8", "replace") for i in f.data]


def detok(toks: list[str], ids) -> str:
    s = "".join(toks[i] for i in ids if i >= 0)
    return s.replace("Ġ", " ").replace("Ċ", "\n")


def read_hid(path: Path):
    b = path.read_bytes()
    assert b[:8] == b"QWSEHID2", b[:8]
    n, nl, ne, nt = np.frombuffer(b, np.int32, 4, 8)
    o = 24
    pos = np.frombuffer(b, np.int32, n, o); o += 4 * n
    at = np.frombuffer(b, np.int32, n, o); o += 4 * n
    nxt = np.frombuffer(b, np.int32, 3 * n, o).reshape(n, 3); o += 12 * n
    X = np.frombuffer(b, np.float16, n * nl * ne, o).reshape(n, nl, ne)
    return pos, at, nxt, X


def extract(tag: str, model: Path, work: Path) -> list[Path]:
    work.mkdir(parents=True, exist_ok=True)
    outs = []
    env = {k: v for k, v in os.environ.items() if k != "LD_LIBRARY_PATH"}
    env["QWSE_MARK_IDS"] = ",".join(map(str, MARK_IDS))
    for f in sorted((ROOT / "checkpoints" / "calib_think" / tag).glob("*.json")):
        rec = json.loads(f.read_text())
        txt = work / f"{f.stem}.txt"
        txt.write_text(rec["prompt"] + rec["response"])
        hid = work / f"{f.stem}.hid"
        if not hid.exists():
            subprocess.run([str(TOOL), "-m", str(model), "-ngl", "99", "-c", "8192", "-b", "512", "-ub", "512",
                            "-fa", "on", "--parse-special", "-f", str(txt), "-o", str(hid)],
                           check=True, env=env, capture_output=True)
        outs.append(hid)
    return outs


def auc(pos: np.ndarray, neg: np.ndarray) -> float:
    s = np.concatenate([pos, neg])
    r = s.argsort().argsort() + 1
    return float((r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="orig")
    ap.add_argument("--model", type=Path, default=MODEL)
    args = ap.parse_args()
    toks = vocab()
    work = ROOT / "checkpoints" / "hidden" / f"calib_{args.tag}"
    hids = extract(args.tag, args.model, work)
    groups = {0: {"refl": [], "exec": []}, 1: {"refl": [], "exec": []}}
    examples = {"refl": [], "exec": []}
    for k, h in enumerate(hids):
        pos, at, nxt, X = read_hid(h)
        ids_all = np.array([], dtype=np.int32)
        # only marks inside the thinking block: stop at the first </think> after the prompt
        txt = (work / f"{h.stem}.txt").read_text()
        n_think_end = None
        for i in range(len(pos)):
            if THINK_END in nxt[i]:
                n_think_end = pos[i]
                break
        for i in range(len(pos)):
            if n_think_end is not None and pos[i] >= n_think_end:
                break
            follow = detok(toks, nxt[i])
            if not follow.strip() or follow.lstrip().startswith(("```", "<")):
                continue
            kind = "refl" if REFLECT.match(follow) else "exec"
            groups[k % 2][kind].append(X[i].astype(np.float32))
            if len(examples[kind]) < 12:
                examples[kind].append(follow)
        del ids_all, txt
    A = {s: {k: np.stack(v) for k, v in g.items()} for s, g in groups.items()}
    nl = A[0]["refl"].shape[1]
    d_fit = A[0]["exec"].mean(0) - A[0]["refl"].mean(0)           # [layers, n_embd], from even traces
    rep = {"counts": {s: {k: len(v) for k, v in g.items()} for s, g in A.items()}, "layers": {},
           "examples": examples}
    for l in range(nl):
        u = d_fit[l] / np.linalg.norm(d_fit[l])
        pe, pr = A[1]["exec"][:, l] @ u, A[1]["refl"][:, l] @ u     # held-out odd traces
        h_norm = float(np.linalg.norm(np.concatenate([A[1]["exec"][:, l], A[1]["refl"][:, l]]), axis=1).mean())
        rep["layers"][l] = {"auc_heldout": round(auc(pe, pr), 4), "diff_norm": round(float(np.linalg.norm(d_fit[l])), 3),
                            "mean_resid_norm": round(h_norm, 2),
                            "rel_norm": round(float(np.linalg.norm(d_fit[l])) / h_norm, 4)}
    d_all = np.concatenate([A[0]["exec"], A[1]["exec"]]).mean(0) - np.concatenate([A[0]["refl"], A[1]["refl"]]).mean(0)
    np.save(OUT / f"reflection_direction_{args.tag}.npy", d_all.astype(np.float32))  # exec - refl, per layer 0..34
    (OUT / f"reflection_direction_{args.tag}.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False))
    for l, v in rep["layers"].items():
        print(l, v)
    print(rep["counts"])


if __name__ == "__main__":
    main()
