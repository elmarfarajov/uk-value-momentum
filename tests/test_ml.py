from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from ukfactors import ml


def _inputs(seed: int = 0, n: int = 40, months: int = 80) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series]:
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2000-01-31", periods=months, freq="ME")
    cols = [f"S{i}" for i in range(n)]
    ret = pd.DataFrame(rng.normal(0.01, 0.08, (months, n)), idx, cols)
    ret.iloc[:10, :5] = np.nan  # late listings
    liq = pd.DataFrame(
        [{"date": d, "ticker": t, "value_gbp": float(rng.uniform(1e5, 1e7)), "ar": 0.01} for d in idx for t in cols]
    )
    group = pd.Series([["A", "B", "C"][i % 3] for i in range(n)], cols)
    return ret, liq, group


def test_signals_use_no_future_data() -> None:
    ret, liq, group = _inputs()
    t = 50
    base = ml.features(ret, liq, group)
    later = ret.copy()
    later.iloc[t + 1 :] = later.iloc[t + 1 :] * -3 + 0.05  # rewrite every return after month t
    liq2 = liq.copy()
    liq2.loc[liq2["date"] > ret.index[t], "value_gbp"] *= 7
    moved = ml.features(later, liq2, group)
    for k in ml.FEATURES:
        pd.testing.assert_series_equal(base[k].iloc[t], moved[k].iloc[t], check_names=False)


def test_signal_definitions() -> None:
    ret, liq, group = _inputs()
    f = ml.features(ret, liq, group)
    lr = np.log1p(ret["S9"])
    assert f["mom_2_12"]["S9"].iloc[30] == pytest.approx(lr.iloc[19:30].sum())
    assert f["mom_7_12"]["S9"].iloc[30] == pytest.approx(lr.iloc[19:25].sum())
    assert f["season"]["S9"].iloc[40] == pytest.approx(ret["S9"].iloc[[29, 17, 5]].mean())
    x = ret["S9"].iloc[3:39]
    m = ret.mean(axis=1).iloc[3:39]
    assert f["beta_36"]["S9"].iloc[38] == pytest.approx(np.cov(x, m)[0, 1] / m.var())


def test_panel_ranks_and_targets() -> None:
    ret, liq, group = _inputs()
    d = ml.panel(ml.features(ret, liq, group), ret)
    assert d[list(ml.FEATURES)].abs().max().max() <= 0.5
    assert d.groupby("date")["y_dm"].mean().abs().max() < 1e-12
    row = d.iloc[100]
    assert row["y"] == pytest.approx(ret.shift(-1).loc[row["date"], row["ticker"]])


def test_purged_folds_leave_a_gap() -> None:
    months = np.arange(100)
    folds = ml.purged_folds(months, k=5, purge=1, embargo=12)
    assert sorted(np.concatenate([v for _, v in folds]).tolist()) == list(range(100))
    for tr, va in folds:
        assert not set(tr) & set(va)
        gap_before = [m for m in tr if va[0] - 1 <= m < va[0]]
        gap_after = [m for m in tr if va[-1] < m <= va[-1] + 12]
        assert not gap_before and not gap_after
    assert len(folds[2][0]) == 100 - 20 - 1 - 12


def test_r2_and_diebold_mariano() -> None:
    rng = np.random.default_rng(1)
    d = pd.DataFrame({"date": np.repeat(np.arange(120), 50), "y_dm": rng.normal(0, 0.1, 6000)})
    d["good"] = d["y_dm"] * 0.5
    d["zero"] = 0.0
    assert ml.r2_oos(d["y_dm"], d["zero"]) == 0.0
    assert ml.r2_oos(d["y_dm"], d["good"]) == pytest.approx(0.75)
    gain, t = ml.diebold_mariano(d, "good", "zero")
    assert gain > 0 and t > 10


def test_boosting_recovers_a_planted_signal() -> None:
    data, truth = ml.synthetic(months=120, stocks=150, noise=0.05)
    s = ml.Settings(trees=50, rounds=(200,), nn_seeds=1, folds=3, first_test=2007)
    gbm = [m for m in ml.specs(s) if m.name in ("OLS", "Gradient boosting")]
    wf = ml.walk_forward(data, s, gbm)
    r2 = ml.r2_oos(wf.pred["y_dm"], wf.pred["Gradient boosting"])
    assert 0.3 * truth < r2 < truth
    assert r2 > ml.r2_oos(wf.pred["y_dm"], wf.pred["OLS"])
    top = list(ml.shap_share(wf.shap).index[:2])
    assert set(top) == {"mom_2_12", "r1"}
