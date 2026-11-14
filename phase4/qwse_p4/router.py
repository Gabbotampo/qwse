"""qwse-expert-profiler / qwse-router-analyzer: routing statistics, expert saliency, pruning simulation, router
comparison and a prototype of training-free router calibration (HARC, arXiv:2606.03391, base form).

Standard routing record (one .npz per model and corpus; produced offline by `route_states` from captured FFN-input
hidden states, or by a runtime hook later):
  layer{L}_ids    int16 [T, k]   selected experts per token
  layer{L}_w      float32 [T, k] their gate weights (after top-k renormalisation if the model does it)
  layer{L}_norm   float32 [T, k] optional: ||expert output|| per selected expert (for REAP-style saliency)
  task            int16 [T]      corpus/task id per token
  task_names      str [n_tasks]
  meta            json string: model, revision, corpus hashes, router type, k, n_experts
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np


# ---------------------------------------------------------------- routing (numpy reference)

def softmax(z: np.ndarray, axis: int = -1) -> np.ndarray:
    z = z - z.max(axis=axis, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=axis, keepdims=True)


def route(x: np.ndarray, w_gate: np.ndarray, k: int, norm_topk: bool = True) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Qwen-style softmax top-k router. x [T, H] (already normalised as the FFN sees it), w_gate [E, H].
    Returns ids [T, k], weights [T, k], full probabilities [T, E]."""
    p = softmax(x @ w_gate.T)
    ids = np.argsort(-p, axis=1)[:, :k]
    w = np.take_along_axis(p, ids, axis=1)
    if norm_topk:
        w = w / w.sum(axis=1, keepdims=True)
    return ids.astype(np.int16), w.astype(np.float32), p


def route_states(states: dict[int, np.ndarray], gates: dict[int, np.ndarray], k: int, task: np.ndarray,
                 task_names: list[str], meta: dict, expert_fn=None, norm_topk: bool = True) -> dict:
    """Build a routing record from FFN-input states. expert_fn(layer, e, x[T,H]) -> out[T,H] adds output norms."""
    rec = {"task": task.astype(np.int16), "task_names": np.array(task_names), "meta": json.dumps(meta)}
    for L, x in states.items():
        ids, w, _ = route(x, gates[L], k, norm_topk)
        rec[f"layer{L}_ids"], rec[f"layer{L}_w"] = ids, w
        if expert_fn is not None:
            nrm = np.zeros_like(w)
            for e in np.unique(ids):
                rows, cols = np.nonzero(ids == e)
                nrm[rows, cols] = np.linalg.norm(expert_fn(L, int(e), x[rows]), axis=1)
            rec[f"layer{L}_norm"] = nrm
    return rec


# ---------------------------------------------------------------- statistics

@dataclass
class LayerStats:
    freq: np.ndarray        # [E] fraction of tokens that select e
    mean_w: np.ndarray      # [E] mean gate weight when selected
    mass: np.ndarray        # [E] total gate mass / tokens
    reap: np.ndarray | None # [E] mean over selected tokens of w * ||out|| (REAP criterion, Lasby et al. 2025)
    entropy: float          # entropy of the expert-usage distribution (nats)
    load_cv: float          # coefficient of variation of the load
    unused: list[int]


def layer_stats(ids: np.ndarray, w: np.ndarray, n_experts: int, norms: np.ndarray | None = None) -> LayerStats:
    T = ids.shape[0]
    cnt = np.bincount(ids.ravel(), minlength=n_experts).astype(np.float64)
    mass = np.bincount(ids.ravel(), weights=w.ravel(), minlength=n_experts)
    mean_w = np.divide(mass, cnt, out=np.zeros(n_experts), where=cnt > 0)
    reap = None
    if norms is not None:
        s = np.bincount(ids.ravel(), weights=(w * norms).ravel(), minlength=n_experts)
        reap = np.divide(s, cnt, out=np.zeros(n_experts), where=cnt > 0)
    q = cnt / cnt.sum()
    ent = float(-(q[q > 0] * np.log(q[q > 0])).sum())
    return LayerStats(cnt / T, mean_w, mass / T, reap, ent, float(cnt.std() / cnt.mean()) if cnt.mean() else 0.0,
                      [int(e) for e in np.nonzero(cnt == 0)[0]])


def task_specificity(ids: np.ndarray, task: np.ndarray, n_experts: int, n_tasks: int) -> dict:
    """Per task: usage distribution, KL(task || all), and for each expert the share of its use that comes from each
    task (normalised by task size, so a big corpus does not dominate)."""
    allq = np.bincount(ids.ravel(), minlength=n_experts) + 1e-9
    allq = allq / allq.sum()
    use = np.zeros((n_tasks, n_experts))
    for t in range(n_tasks):
        sel = ids[task == t]
        if len(sel):
            use[t] = np.bincount(sel.ravel(), minlength=n_experts) / len(sel)
    q = use / np.maximum(use.sum(axis=1, keepdims=True), 1e-12)
    kl = [float((q[t][q[t] > 0] * np.log(q[t][q[t] > 0] / allq[q[t] > 0])).sum()) for t in range(n_tasks)]
    share = use / np.maximum(use.sum(axis=0, keepdims=True), 1e-12)
    return {"usage_per_token": use, "kl_vs_all": kl, "task_share": share}


def simulate_prune(ids: np.ndarray, w: np.ndarray, removed: list[int]) -> dict:
    """Effect of removing experts with the router left as it is: fraction of tokens that lose at least one selected
    expert, and the gate mass lost (an upper-bound proxy for the output change; the real model re-picks the next
    expert, measured later with the runtime)."""
    m = np.isin(ids, removed)
    return {"tokens_affected": float(m.any(axis=1).mean()), "mass_lost": float((w * m).sum(axis=1).mean()),
            "selections_lost": float(m.mean())}


def prune_candidates(stats: LayerStats, protect: np.ndarray | None = None, budget: int = 0,
                     key: str = "reap") -> list[int]:
    """Lowest-saliency experts (REAP when norms exist, else gate mass), skipping protected ones. Analysis only."""
    score = stats.reap if key == "reap" and stats.reap is not None else stats.mass
    order = [int(e) for e in np.argsort(score) if protect is None or not protect[e]]
    return order[:budget]


def compare_routers(ids_a: np.ndarray, ids_b: np.ndarray) -> dict:
    """Top-k agreement between two routings of the same tokens: mean Jaccard, exact-set and top-1 agreement."""
    ja = [len(set(a) & set(b)) / len(set(a) | set(b)) for a, b in zip(ids_a.tolist(), ids_b.tolist())]
    return {"jaccard": float(np.mean(ja)), "same_set": float(np.mean([set(a) == set(b) for a, b in
                                                                       zip(ids_a.tolist(), ids_b.tolist())])),
            "top1": float(np.mean(ids_a[:, 0] == ids_b[:, 0]))}


# ---------------------------------------------------------------- HARC (base form)

def harc_calibrate(sources: list[tuple[np.ndarray, np.ndarray]], w_init: np.ndarray, iters: int = 200,
                   tol: float = 1e-8, ridge: float = 1e-6) -> tuple[np.ndarray, dict]:
    """Closed-form router calibration of Hessian-Aware Router Calibration (Huang et al., arXiv:2606.03391), base form:
    minimise sum_i E_x~D_i [ 1/2 (W x - W_i x)^T H_i(x) (W x - W_i x) ],  H_i = diag(r_i) - r_i r_i^T,
    r_i = softmax(W_i x). Normal equations sum_i E[H_i W x x^T] = sum_i E[H_i W_i x x^T], solved matrix-free by
    conjugate gradient (Theorem 4.2 / Proposition 4.3 of the paper, without its alpha-mixed regulariser).
    sources: list of (W_i [E, H], X_i [T, H]). Returns W [E, H] and solver info."""
    def hv(r, v):  # H v for each token: r * v - r (r . v)
        return r * v - r * (r * v).sum(axis=1, keepdims=True)

    prep = []
    for Wi, Xi in sources:
        prep.append((Xi, softmax(Xi @ Wi.T), Wi))

    def A(W):
        out = np.zeros_like(W)
        for X, R, _ in prep:
            out += hv(R, X @ W.T).T @ X / len(X)
        return out + ridge * W

    b = np.zeros_like(w_init)
    for X, R, Wi in prep:
        b += hv(R, X @ Wi.T).T @ X / len(X)
    W = w_init.copy()
    r = b - A(W)
    p = r.copy()
    rs = float((r * r).sum())
    b2 = float((b * b).sum()) or 1.0
    it = 0
    for it in range(1, iters + 1):
        Ap = A(p)
        alpha = rs / float((p * Ap).sum())
        W += alpha * p
        r -= alpha * Ap
        rs_new = float((r * r).sum())
        if rs_new / b2 < tol:
            break
        p = r + (rs_new / rs) * p
        rs = rs_new
    return W, {"iterations": it, "rel_residual": (rs / b2) ** 0.5}


def routing_kl(sources: list[tuple[np.ndarray, np.ndarray]], W: np.ndarray) -> float:
    """Mean exact KL(r_i || softmax(W x)) over all sources, for checking a calibration."""
    tot, n = 0.0, 0
    for Wi, X in sources:
        p, q = softmax(X @ Wi.T), softmax(X @ W.T)
        tot += float((p * (np.log(p + 1e-30) - np.log(q + 1e-30))).sum())
        n += len(X)
    return tot / n


# ---------------------------------------------------------------- record I/O and report

def load_record(path: Path) -> dict:
    z = np.load(path, allow_pickle=False)
    return {k: z[k] for k in z.files}


def save_record(path: Path, rec: dict) -> None:
    np.savez_compressed(path, **rec)


def report(rec: dict, n_experts: int) -> dict:
    names = [str(x) for x in rec["task_names"]]
    out = {"meta": json.loads(str(rec["meta"])), "layers": {}}
    for key in sorted(k for k in rec if k.endswith("_ids")):
        L = key[len("layer"):-len("_ids")]
        ids, w = rec[key], rec[f"layer{L}_w"]
        st = layer_stats(ids, w, n_experts, rec.get(f"layer{L}_norm"))
        sp = task_specificity(ids, rec["task"], n_experts, len(names))
        out["layers"][L] = {"entropy": st.entropy, "max_entropy": float(np.log(n_experts)), "load_cv": st.load_cv,
                            "unused": st.unused, "kl_task_vs_all": dict(zip(names, sp["kl_vs_all"])),
                            "top_experts_by_task": {n: np.argsort(-sp["usage_per_token"][t])[:8].tolist()
                                                    for t, n in enumerate(names)},
                            "lowest_saliency": prune_candidates(st, budget=16)}
    return out
