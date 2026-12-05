"""Fast unit tests (no API calls). Run: python -m pytest -q"""
import numpy as np
import pandas as pd
import pytest

from blindspots import dependence, estimators, noise, sdt, simulate, specs
from blindspots.capture import resolve
from blindspots.matcher import parse_matches
from blindspots.observers import parse_threats


def test_spec_builds_and_diff_checks():
    assert specs.validate_controls("sl5_facility") == []
    specs.build_all("sl5_facility")
    t = specs.truth_table("sl5_facility")
    assert (t.groupby("variant").state.apply(lambda s: (s == "removed").sum()) == 15).all()
    # every control seen in both states
    assert (t.groupby("control").state.nunique() == 2).all()


def test_parse_threats_variants():
    assert parse_threats('```json\n[{"title": "x"}]\n```')[1] == "ok"
    assert parse_threats('{"threats": [{"title": "x"}]}')[0] == [{"title": "x"}]
    assert parse_threats("sorry") == (None, "parse_error")


def test_parse_matches():
    txt = '{"matches": [{"threat": 1, "controls": ["c05", "C99"]}, {"threat": 2, "controls": []}]}'
    assert parse_matches(txt, 2, {"C05"}) == [["C05"], []]
    assert parse_matches('{"matches": [{"threat": 1, "controls": []}]}', 2, {"C05"}) is None


def test_resolve_policy():
    it = {"agree": False, "matcher_a": ["C01"], "matcher_b": ["C02"]}
    assert resolve(it, "k", {}, "union")[0] == ["C01", "C02"]
    assert resolve(it, "k", {"k": ["C02"]}, "error")[0] == ["C02"]
    with pytest.raises(ValueError):
        resolve(it, "k", {}, "error")


def test_estimators_drop_unobserved_rows():
    Y = np.array([[1, 0], [0, 1], [1, 1], [0, 0], [0, 0]])
    assert estimators.chao_bc(Y) == estimators.chao_bc(Y[:3])
    assert estimators.loglinear(Y, "indep")["S_obs"] == 3


def test_chapman_formula_exact_case():
    Y = np.array([[1, 1]] * 5 + [[1, 0]] * 5 + [[0, 1]] * 5)
    assert estimators.chapman_pairs(Y)["N_hat"] == pytest.approx(11 * 11 / 6 - 1)


def test_loglinear_independent_recovers_N():
    Y = simulate.correlated_lists(2000, 6, list("aabbcc"), p=0.4, seed=1)
    for m in ("indep", "family"):
        assert abs(estimators.loglinear(Y, m, list("aabbcc"))["N_hat"] - 2000) < 60


def test_d2_unbiased_under_null():
    rng = np.random.default_rng(0)
    p, n = 0.4, 5
    vals = [noise.d2(rng.binomial(n, p) / n, n, rng.binomial(n, p) / n, n) for _ in range(40000)]
    assert abs(np.mean(vals)) < 0.004


def test_pipeline_on_simulated_capture():
    cap = simulate.simulate_capture(n_runs=3, sd_family=0.8, seed=2)
    hf = sdt.hf_table(cap, ["tier"], B=100)
    assert set(hf.tier) == {"easy", "medium", "hard"}
    fe = dependence.family_excess(cap, B=50)
    assert np.isfinite(fe["family_excess"])
    cov = dependence.union_coverage(cap, B=50)
    assert {"same_model", "same_family", "diff_family"} <= set(cov.combo_class)
    assert noise.test_h2(cap, n_perm=100)["n_blocks"] == 12
