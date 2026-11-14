"""qwse-language-pruner (analysis only): which FFN neurons or experts are specific to a language, which are shared,
and which are candidates for removal without touching coding and reasoning. It NEVER removes anything; it produces
candidate lists that a later, measured experiment (KLD on held-out corpora + coding suites) must confirm.

Input: a statistics matrix S [n_corpora, n_units] (mean activation energy per neuron, or routing frequency per
expert, from the Phase 1-3 tools or qwse_p4.router), corpus names, and which corpora are "protected" (code,
reasoning, the languages to keep).

Selectivity of unit u for corpus c (E4 of Phase 2, generalised): share_c(u) = S[c,u] / sum_c' S[c',u] after
normalising each corpus row to unit sum, so that corpus size does not matter.
A unit is a removal candidate for language L when
  share_L(u) >= min_share, and
  S_norm[p,u] <= protect_ratio * median_u'(S_norm[p,u']) for every protected corpus p
(i.e. it is unremarkable on code and reasoning). Two independent statistics are required to agree before a unit
is listed (energy and frequency, or two disjoint corpus halves): `agree` takes their intersection.
"""
from __future__ import annotations

import numpy as np


def normalise(S: np.ndarray) -> np.ndarray:
    S = np.asarray(S, dtype=np.float64)
    if (S < 0).any():
        raise ValueError("statistics must be non-negative (energies or frequencies)")
    return S / np.maximum(S.sum(axis=1, keepdims=True), 1e-30)


def selectivity(S: np.ndarray) -> np.ndarray:
    N = normalise(S)
    return N / np.maximum(N.sum(axis=0, keepdims=True), 1e-30)


def candidates(S: np.ndarray, names: list[str], language: str, protected: list[str], min_share: float = 0.6,
               protect_ratio: float = 1.0) -> dict:
    if language in protected:
        raise ValueError("a protected corpus cannot be a removal target")
    if len(names) != S.shape[0]:
        raise ValueError("one name per corpus row")
    N = normalise(S)
    share = selectivity(S)
    li = names.index(language)
    ok = share[li] >= min_share
    for p in protected:
        pi = names.index(p)
        ok &= N[pi] <= protect_ratio * np.median(N[pi])
    units = np.nonzero(ok)[0]
    shared = np.nonzero((share.max(axis=0) < 0.5) & (N.min(axis=0) > 0))[0]
    return {"language": language, "candidates": units.tolist(), "n_candidates": int(len(units)),
            "share_of_candidates": float(N[li, units].sum()), "shared_units": int(len(shared)),
            "rule": f"share >= {min_share}, protected corpora {protected} at most {protect_ratio} x median"}


def agree(*lists: list[int]) -> list[int]:
    """Units that every independent statistic selects."""
    s = set(lists[0])
    for x in lists[1:]:
        s &= set(x)
    return sorted(s)
