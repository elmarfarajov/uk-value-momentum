"""Shocks: drivers, betas, daily factors, event windows, attribution, retained members, test size."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from ukfactors import shocks as K


def test_drivers_use_common_days_only() -> None:
    idx = pd.bdate_range("2020-01-01", periods=6)
    closes = pd.DataFrame({"^FTAS": [100.0, 101, 102, 103, 104, 105], "IGLT.L": 10.0}, index=idx)
    gbp = pd.Series(1.3, index=idx.delete(2))  # a US holiday
    x = K.drivers(closes, gbp)
    assert idx[2] not in x.index
    assert x.loc[idx[3], "mkt"] == pytest.approx(103 / 101 - 1)  # two sessions in one return


def test_align_compounds_the_missing_day() -> None:
    idx = pd.bdate_range("2020-01-01", periods=5)
    d = pd.DataFrame({"A": [0.01, 0.02, 0.03, 0.04, 0.05]}, index=idx)
    a = K.align(d, idx.delete(2))
    assert a.loc[idx[3], "A"] == pytest.approx(1.03 * 1.04 - 1)
    assert a.loc[idx[1], "A"] == pytest.approx(0.02)
    assert K.align(d, idx).equals(d)


def test_betas_are_recovered_and_use_no_later_data() -> None:
    r, x, b = K.simulate(n=20, days=700, seed=1)
    end = r.index[500]
    est = K.betas(r, x, end, window=400)
    assert (est - b.loc[est.index]).abs().mean().max() < 0.25
    later = r.copy()
    later.iloc[501:] = 9.0
    assert K.betas(later, x, end, window=400).equals(est)
    r.iloc[200:450, 0] = np.nan
    assert "S0" not in K.betas(r, x, end, window=400).index


def test_daily_factor_holds_last_month_end_lists() -> None:
    idx = pd.bdate_range("2020-01-01", "2020-03-31")
    d = pd.DataFrame({"A": 0.02, "B": 0.01}, index=idx)
    lists = {pd.Timestamp("2020-01-31"): (["A"], ["B"]), pd.Timestamp("2020-02-29"): (["B"], ["A"])}
    f = K.daily_factor(d, lists)
    assert f.index[0] > pd.Timestamp("2020-01-31")
    assert np.allclose(f["2020-02"], 0.01) and np.allclose(f["2020-03"], -0.01)


def test_windows_find_a_planted_jump_and_placebos_avoid_events() -> None:
    rng = np.random.default_rng(2)
    idx = pd.bdate_range("2015-01-01", periods=1200)
    m = pd.Series(rng.normal(0, 0.01, 1200), index=idx)
    y = 0.5 * m + pd.Series(rng.normal(0, 0.004, 1200), index=idx)
    y.iloc[700] += 0.05
    w = K.windows(y, m, idx[700], (1, 5), [idx[700]])
    assert w[1].car == pytest.approx(0.05, abs=0.015) and w[1].z > 8 and w[1].p < 0.02
    assert np.abs(K.placebo_cars(y, m, 1, [idx[700]])).max() < 0.03
    with pytest.raises(ValueError):
        K.abnormal(y, m, idx[50])


def test_attribution_adds_up_and_prices_exact_betas() -> None:
    _, x, b = K.simulate(n=20, days=50, seed=3)
    day = pd.Series(b.to_numpy() @ x.iloc[10].to_numpy(), index=b.index)
    a = K.attribution(day, (["S0", "S1", "missing"], ["S2", "S3"]), b, x.iloc[10])
    assert a["rest"] == pytest.approx(0.0, abs=1e-12)
    assert a[["mkt", "gbp", "gilt", "rest"]].sum() == pytest.approx(a["total"])


def test_daily_slopes_return_the_drivers_when_betas_are_exact() -> None:
    r, x, b = K.simulate(n=80, days=300, seed=4)
    exact = pd.DataFrame(x.to_numpy() @ b.to_numpy().T, index=x.index, columns=b.index)
    s = K.slopes(exact, {pd.Timestamp("2014-06-30"): b}, x)
    assert len(s) > 15 and np.allclose(s, x.loc[s.index], atol=1e-10)


def test_retained_share() -> None:
    a, c = pd.Timestamp("2020-01-31"), pd.Timestamp("2020-02-29")
    lists = {a: (["A", "B"], ["C", "D"]), c: (["B", "X"], ["C", "D"])}
    assert K.retained(lists, 1)[a] == 0.5 and K.retained(lists, 1, 1)[a] == 1.0


def test_cross_sectional_test_over_rejects_when_a_group_shares_a_shock() -> None:
    rng = np.random.default_rng(5)
    idx = pd.bdate_range("2014-01-01", periods=500)
    m = pd.Series(rng.normal(0, 0.01, 500), index=idx)
    g = rng.normal(0, 0.01, (500, 2)).repeat(20, axis=1)
    r = pd.DataFrame(m.to_numpy()[:, None] + g + rng.normal(0, 0.01, (500, 40)), index=idx, columns=[f"S{i}" for i in range(40)])
    t = K.size_power(r, m, (0.0, 0.05), n=15, draws=150, pools=[list(r.columns[:20]), list(r.columns[20:])])
    assert t.loc[0.0, "cross-section"] > 0.4 and t.loc[0.0, "portfolio"] < 0.14 and t.loc[0.05, "portfolio"] > 0.9
