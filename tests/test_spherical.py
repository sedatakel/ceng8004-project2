"""Verification of the from-scratch spherical k-means (src/spherical.py).

    uv run pytest tests/test_spherical.py

The brief's rule: a from-scratch model ships with a verification, including agreement
with the library on the special case where the library's assumptions hold.
"""
import sys
from pathlib import Path

import numpy as np
import pytest
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, pairwise_distances_argmin

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.spherical import _assign, _update, check_unit, fit, increases, objective  # noqa: E402
from src.week9 import normalise  # noqa: E402


def unit(X):
    return X / np.linalg.norm(X, axis=1, keepdims=True)


def profiles(seed=0, n=600, d=12, K=6, noise=.08, size_sd=1.0):
    """Non-negative rows: K profiles + noise, with a wide size spread (log10 SD = size_sd)."""
    g = np.random.default_rng(seed)
    P = g.dirichlet(np.ones(d), K)
    lab = g.integers(0, K, n)
    U = unit((P[lab] + g.normal(0, noise, (n, d))).clip(1e-3))
    r = 10 ** g.normal(2.5, size_sd, n)
    return U, r[:, None] * U, lab


# ------------------------------------------------------------ the two proofs, numerically
@pytest.mark.parametrize("seed", range(10))
def test_objective_never_increases(seed):
    U, _, _ = profiles(seed)
    res = fit(U, 6, seed=seed, n_init=3)
    assert increases(res.trace) == 0
    assert res.converged
    assert res.J == pytest.approx(objective(U, res.labels, res.centers))


def test_update_is_the_minimiser():
    """For a fixed cluster, s/||s|| beats every other unit vector (Cauchy-Schwarz)."""
    g = np.random.default_rng(3)
    U, _, _ = profiles(3, n=50)
    s = U.sum(0)
    m = s / np.linalg.norm(s)
    best = np.sum(1 - U @ m)
    for _ in range(2000):
        q = unit((m + g.normal(0, .3, m.shape))[None])[0]
        assert np.sum(1 - U @ q) >= best - 1e-12


def test_assign_is_the_minimiser():
    """For fixed centres, no other assignment of a point has a smaller term."""
    U, _, _ = profiles(4, n=200)
    M = unit(np.random.default_rng(4).random((5, U.shape[1])))
    labels, _ = _assign(U, M.copy(), 5)
    terms = 1 - U @ M.T
    assert np.allclose(terms[np.arange(len(U)), labels], terms.min(axis=1))


# ------------------------------------------------------------ agreement with the library
def test_assignment_matches_sklearn_on_unit_centres():
    """||u - m||^2 = 2 - 2 u.m when ||u|| = ||m|| = 1: Euclidean argmin (scikit-learn)
    and cosine argmax pick the same centre."""
    U, _, _ = profiles(5, n=2000)
    M = unit(np.random.default_rng(5).random((40, U.shape[1])))
    ours, _ = _assign(U, M.copy(), 40)
    assert np.array_equal(ours, pairwise_distances_argmin(U, M))


def test_update_matches_normalised_library_mean():
    """The centre is the K-means mean rescaled to unit length (same direction)."""
    U, _, lab = profiles(6, n=500)
    M = _update(U, lab.astype(np.int32), 6, "unit_sum", None)
    for k in range(6):
        mean = U[lab == k].mean(0)
        np.testing.assert_allclose(M[k], mean / np.linalg.norm(mean), atol=1e-12)


def test_partition_matches_sklearn_when_clusters_are_equally_tight():
    """Euclidean K-means on unit rows differs from spherical k-means only through ||m||^2,
    which is the same for every cluster when all clusters are equally tight. There the
    two partitions must coincide."""
    g = np.random.default_rng(7)
    d, K = 20, 8
    C = unit(g.random((K, d)) ** 4)
    lab = np.repeat(np.arange(K), 150)
    U = unit(np.abs(C[lab] + g.normal(0, .01, (len(lab), d))))
    ours = fit(U, K, seed=0).labels
    lib = KMeans(K, init="k-means++", n_init=10, random_state=0).fit(U).labels_
    assert adjusted_rand_score(ours, lib) == 1.0
    assert adjusted_rand_score(ours, lab) == 1.0


# ------------------------------------------------------------ magnitude cannot move it
def test_row_scale_cannot_move_the_partition():
    """x_i -> s_i x_i leaves the profile and so the partition unchanged (the Week 9
    rescaling test must give ARI = 1 for this method)."""
    U, X, _ = profiles(8)
    s = 2.0 ** np.random.default_rng(8).normal(0, .51, len(X))
    a = fit(normalise(X), 6, seed=1).labels
    b = fit(normalise(X * s[:, None]), 6, seed=1).labels
    assert adjusted_rand_score(a, b) == 1.0


def test_same_profile_is_not_split_by_size():
    """Week 9 test_same_profile_is_split_by_size_alone, now with the derived method."""
    g = np.random.default_rng(1)
    p = np.array([.7, .1, .1, .1, .6, .2, .1, .1])
    size = np.repeat([0, 1], 100)
    X = np.where(size == 1, 3000., 100.)[:, None] * p * g.lognormal(0, .05, (200, 8))
    lab = fit(normalise(X), 2, seed=0).labels
    assert abs(adjusted_rand_score(size, lab)) < .05


# ------------------------------------------------------------ the counter-example
def test_raw_mean_update_can_increase_J():
    """Brief (d): keep the arithmetic mean while the distance changes and J can go up.
    Not guaranteed on every data set, so count over several."""
    ups = 0
    for seed in range(10):
        U, X, _ = profiles(seed)
        ok = fit(U, 6, seed=seed, n_init=1, max_iter=20)
        bad = fit(U, 6, seed=seed, n_init=1, max_iter=20, update="raw_mean", X=X)
        assert increases(ok.trace) == 0
        ups += increases(bad.trace)
    assert ups > 0


# ------------------------------------------------------------ edge cases
def test_rejects_null_and_non_unit_rows():
    U, _, _ = profiles(9, n=20)
    with pytest.raises(ValueError):
        fit(np.vstack([U, np.zeros(U.shape[1])]), 3)
    with pytest.raises(ValueError):
        check_unit(U * 2)


def test_no_empty_clusters_and_duplicates():
    """Fewer distinct directions than K: every cluster still gets a point."""
    U = unit(np.repeat(np.eye(3), [10, 10, 10], axis=0))
    res = fit(U, 5, seed=0, n_init=2)
    assert np.bincount(res.labels, minlength=5).min() >= 1
    assert increases(res.trace) == 0


def test_seed_reproducible():
    U, _, _ = profiles(10)
    a, b = fit(U, 6, seed=3), fit(U, 6, seed=3)
    assert np.array_equal(a.labels, b.labels) and a.J == b.J
