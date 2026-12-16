"""Synthetic checks of the week 9 pipeline (no connectome data needed).

    uv run pytest tests
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import adjusted_rand_score

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.week9 import fit, matrix, normalise, size_mi  # noqa: E402


def test_normalise_halves_and_unit_length():
    X = np.array([[2., 2., 0., 4.], [0., 0., 3., 1.], [0., 0., 0., 0.]])
    U = normalise(X)
    # row 0: in half (2, 2) -> (.5, .5); out half (0, 4) -> (0, 1); then unit length
    np.testing.assert_allclose(U[0], np.array([.5, .5, 0., 1.]) / np.sqrt(1.5))
    # row 1: empty in half stays zero
    np.testing.assert_allclose(U[1], np.array([0., 0., .75, .25]) / np.hypot(.75, .25))
    np.testing.assert_allclose(np.linalg.norm(U[:2], axis=1), 1.0)
    assert not U[2].any()                      # a null row stays null


def test_normalise_ignores_row_scale():
    rng = np.random.default_rng(0)
    X = rng.poisson(3, (50, 10)).astype(float) + 1
    s = 2.0 ** rng.normal(0, 1, 50)
    np.testing.assert_allclose(normalise(X * s[:, None]), normalise(X), atol=1e-12)


P = np.array([[.7, .1, .1, .1, .6, .2, .1, .1],
              [.1, .1, .1, .7, .1, .1, .2, .6]])


def test_same_profile_is_split_by_size_alone():
    """||x1 - x2||^2 = (r1 - r2)^2 for one profile: raw K-means separates identical
    profiles by size; on normalised rows there is nothing left to separate."""
    rng = np.random.default_rng(1)
    size = np.repeat([0, 1], 100)
    r = np.where(size == 1, 3000., 100.)
    X = r[:, None] * P[0] * rng.lognormal(0, .05, (200, 8))
    raw, _ = fit(X, 2, 0)
    nrm, _ = fit(normalise(X), 2, 0)
    assert adjusted_rand_score(size, raw) == pytest.approx(1.0)
    assert abs(adjusted_rand_score(size, nrm)) < .05


def test_crossed_profiles_and_sizes():
    """Two profiles x two sizes. Profile distances scale with r (||r u1 - r u2|| =
    r ||u1 - u2||), so raw K-means splits the large neurons by profile and lumps the
    small ones; normalised rows recover the profiles exactly."""
    rng = np.random.default_rng(1)
    profile = np.repeat([0, 1, 0, 1], 100)
    size = np.repeat([0, 0, 1, 1], 100)
    r = np.where(size == 1, 3000., 100.)
    X = r[:, None] * P[profile] * rng.lognormal(0, .05, (400, 8))
    raw, _ = fit(X, 2, 0)
    nrm, _ = fit(normalise(X), 2, 0)
    assert adjusted_rand_score(profile, raw) < .5
    small = size == 0
    assert len(np.unique(raw[small])) == 1     # the small neurons are not separated
    assert adjusted_rand_score(profile, nrm) == pytest.approx(1.0)


def test_matrix_pivots_long_counts():
    long = pd.DataFrame({"neuron_id": [1, 1, 2], "dir": ["in", "out", "in"], "np": ["AL", "LH", "LH"],
                         "tau10": [5, 7, 0], "tau5": [5, 7, 3]})
    cols = ["in_AL", "in_LH", "out_AL", "out_LH"]
    np.testing.assert_array_equal(matrix(long, "tau10", [1, 2, 3], cols),
                                  [[5, 0, 0, 7], [0, 0, 0, 0], [0, 0, 0, 0]])
    np.testing.assert_array_equal(matrix(long, "tau5", [2], cols), [[0, 3, 0, 0]])


def test_size_mi_extremes():
    rng = np.random.default_rng(2)
    size = 10 ** rng.uniform(1, 4, 2000)
    bins = pd.qcut(np.log10(size), 10, labels=False)
    same = size_mi(bins.astype(int), size, rng)          # clusters = size bins
    noise = size_mi(rng.integers(0, 10, 2000), size, rng)
    assert same["mi_size_share"] == pytest.approx(1.0)
    assert noise["mi_size_share"] < .02 and noise["mi_size_perm_share"] < .02
