"""Unit tests for the reanalysis statistics (no data files needed)."""
import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import reanalyze as R  # noqa: E402


def test_holm_matches_definition():
    p = {"a": 0.01, "b": 0.04, "c": 0.03}
    adj = R.holm(p)
    assert adj["a"] == pytest.approx(0.03)
    assert adj["c"] == pytest.approx(0.06)
    assert adj["b"] == pytest.approx(0.06)  # monotone


def test_mcnemar_exact_symmetric_and_bounds():
    assert R.mcnemar_exact(0, 0) == 1.0
    assert R.mcnemar_exact(3, 7) == R.mcnemar_exact(7, 3)
    assert R.mcnemar_exact(0, 10) == pytest.approx(2 / 2 ** 10)


def test_durkalski_statistic_by_hand():
    # three passages: differences (b_k - c_k) = 2, -1, 1
    d = np.array([1, 1, -1, 1, 0])
    idx = np.array([0, 0, 1, 2, 2])
    out = R.cluster_tests(d, idx, 3, np.random.default_rng(0))
    assert out["durkalski_chi2"] == pytest.approx((2 - 1 + 1) ** 2 / (4 + 1 + 1))
    assert 0 < out["signflip_p"] <= 1


def test_durkalski_equals_mcnemar_chi2_without_clustering():
    # one question per passage: statistic reduces to (b - c)^2 / (b + c)
    d = np.array([1] * 12 + [-1] * 5 + [0] * 20)
    idx = np.arange(len(d))
    out = R.cluster_tests(d, idx, len(d), np.random.default_rng(0))
    assert out["durkalski_chi2"] == pytest.approx((12 - 5) ** 2 / 17)


def test_cluster_bootstrap_mean_and_ci_contain_estimate():
    ids = list(range(40))
    pid = {i: i // 2 for i in ids}
    x = np.array([i % 3 == 0 for i in ids], float)
    c = R.Cluster(ids, pid, reps=500)
    lo, hi = c.ci(x)
    assert lo <= x.mean() <= hi
    assert c.robust_se(x) > 0


def test_logit_fit_recovers_sign():
    rng = np.random.default_rng(1)
    z = rng.normal(size=4000)
    y = (rng.random(4000) < 1 / (1 + np.exp(-(-1 + 0.8 * z)))).astype(float)
    b = R.logit_fit(np.c_[np.ones_like(z), z], y)
    assert b[1] == pytest.approx(0.8, abs=0.15)
    assert math.isfinite(b[0])
