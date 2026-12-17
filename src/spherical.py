"""Spherical k-means, from scratch in NumPy (Week 11, brief derivation (b)).

Objective, for unit rows u_i and unit centres m_k:

    J = sum_i (1 - u_i . m_c(i))                        (cosine distance)

Assignment step:  c(i) = argmax_k u_i . m_k             -> no term can grow
Update step:      m_k  = s_k / ||s_k||,  s_k = sum_{i in C_k} u_i
                  (Cauchy-Schwarz: s_k . m <= ||s_k|| for ||m|| = 1, equality there)
so neither step increases J (Dhillon and Modha 2001). J >= 0 and there are finitely
many partitions, so with a fixed tie rule the loop stops at a fixed point in finitely
many steps. Not guaranteed: the global minimum, a unique answer, the right K.

update="raw_mean" is the brief's counter-example (derivation (d)): cosine assignment,
but the centre is the arithmetic mean of the RAW rows (the K-means update kept while
the distance changes). Its direction is used as the centre; J can then increase.

    from src.spherical import fit
    res = fit(U, K=100, seed=0)                 # U: unit rows (src.week9.normalise)
    res.labels, res.centers, res.J, res.trace
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

UNIT_TOL = 1e-9


@dataclass
class Result:
    labels: np.ndarray               # (n,) int32
    centers: np.ndarray              # (K, d) unit rows
    J: float                         # final objective
    n_iter: int                      # assignment steps run
    converged: bool                  # True if the last assignment changed nothing
    trace: np.ndarray                # J after every half-step: assign, update, assign, ...
    init_J: list = field(default_factory=list)   # final J of every restart (n_init)


def objective(U: np.ndarray, labels: np.ndarray, centers: np.ndarray) -> float:
    """J = sum_i (1 - u_i . m_c(i)); centers must be unit rows."""
    return float(len(U) - np.einsum("ij,ij->", U, centers[labels]))


def _unit_rows(M: np.ndarray) -> np.ndarray:
    n = np.linalg.norm(M, axis=1, keepdims=True)
    if np.any(n == 0):
        raise ValueError("a centre has zero length (opposite rows cancelled out)")
    return M / n


def check_unit(U: np.ndarray) -> None:
    if U.ndim != 2 or not np.isfinite(U).all():
        raise ValueError("U must be a finite 2-D array")
    norms = np.linalg.norm(U, axis=1)
    if np.abs(norms - 1).max() > UNIT_TOL:
        bad = int(np.sum(np.abs(norms - 1) > UNIT_TOL))
        raise ValueError(f"{bad} rows are not unit length (null profiles must be removed first)")


def init_plusplus(U: np.ndarray, K: int, rng: np.random.Generator) -> np.ndarray:
    """k-means++ on the sphere: the next centre is drawn with probability proportional to
    1 - max cos, which is ||u - m||^2 / 2 for unit vectors, so the usual D^2 weighting."""
    n = len(U)
    idx = [int(rng.integers(n))]
    best = U @ U[idx[0]]
    for _ in range(1, K):
        d = np.clip(1.0 - best, 0.0, None)
        tot = d.sum()
        if tot <= 0:                                  # fewer distinct directions than K
            free = np.setdiff1d(np.arange(n), idx)
            j = int(rng.choice(free))
        else:
            j = int(rng.choice(n, p=d / tot))
        idx.append(j)
        best = np.maximum(best, U @ U[j])
    return U[idx].copy()


def _assign(U: np.ndarray, M: np.ndarray, K: int) -> tuple[np.ndarray, np.ndarray]:
    """Largest cosine (np.argmax: ties to the lowest index). An empty cluster takes the
    point that fits its own centre worst, from a cluster with more than one member;
    that point's term drops to 0, so J does not increase."""
    S = U @ M.T
    labels = np.argmax(S, axis=1).astype(np.int32)
    cos = S[np.arange(len(U)), labels]
    counts = np.bincount(labels, minlength=K)
    for k in np.flatnonzero(counts == 0):
        movable = counts[labels] > 1
        cand = np.flatnonzero(movable)
        j = cand[np.argmin(cos[cand])]
        counts[labels[j]] -= 1
        labels[j] = k
        counts[k] = 1
        M[k] = U[j]
        cos[j] = 1.0
    return labels, M


def _update(U: np.ndarray, labels: np.ndarray, K: int, update: str, X: np.ndarray | None) -> np.ndarray:
    src = U if update == "unit_sum" else X
    S = np.zeros((K, U.shape[1]))
    np.add.at(S, labels, src)
    if update == "raw_mean":
        S /= np.bincount(labels, minlength=K)[:, None]   # the arithmetic mean of raw rows
    return _unit_rows(S)                                  # direction used as the centre


def _single(U, K, rng, max_iter, update, X) -> Result:
    M = init_plusplus(U, K, rng)
    labels = None
    trace = []
    converged = False
    it = 0
    for it in range(1, max_iter + 1):
        new, M = _assign(U, M, K)
        trace.append(objective(U, new, M))
        if labels is not None and np.array_equal(new, labels):
            converged = True
            labels = new
            break
        labels = new
        M = _update(U, labels, K, update, X)
        trace.append(objective(U, labels, M))
    return Result(labels, M, objective(U, labels, M), it, converged, np.asarray(trace))


def fit(U: np.ndarray, K: int, seed: int = 0, n_init: int = 10, max_iter: int = 300,
        update: str = "unit_sum", X: np.ndarray | None = None) -> Result:
    """Best of n_init restarts by J (the addendum's K-means settings: k-means++, 10
    restarts, 300 iterations). update: "unit_sum" (spherical k-means) or "raw_mean"
    (counter-example; pass the raw rows X, same order as U)."""
    U = np.asarray(U, dtype=np.float64)
    check_unit(U)
    if not 1 <= K <= len(U):
        raise ValueError(f"K = {K} with {len(U)} rows")
    if update not in ("unit_sum", "raw_mean"):
        raise ValueError(update)
    if update == "raw_mean":
        if X is None or X.shape != U.shape:
            raise ValueError("raw_mean needs the raw rows X, same shape as U")
        X = np.asarray(X, dtype=np.float64)
    rng = np.random.default_rng(seed)
    best, finals = None, []
    for _ in range(n_init):
        r = _single(U, K, rng, max_iter, update, X)
        finals.append(r.J)
        if best is None or r.J < best.J:
            best = r
    best.init_J = finals
    return best


def increases(trace: np.ndarray, rtol: float = 1e-12) -> int:
    """Half-steps where J went up by more than rounding (relative to J)."""
    d = np.diff(trace)
    return int(np.sum(d > rtol * np.maximum(1.0, np.abs(trace[:-1]))))
