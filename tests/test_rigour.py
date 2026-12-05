from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from ukfactors import rigour as R


def _returns(seed: int = 0, months: int = 160, n: int = 4) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2000-01-31", periods=months, freq="ME")
    return pd.DataFrame(rng.normal(0.005, 0.04, (months, n)), idx, [f"F{i}" for i in range(n)])


def test_equal_weight_combination_is_the_row_mean() -> None:
    r = _returns()
    out, w = R.combine(r, "Equal weight", min_months=60)
    assert out.index[0] == r.index[60]
    pd.testing.assert_series_equal(out, r.mean(axis=1).loc[out.index], check_names=False)
    assert np.allclose(w.sum(axis=1), 1)


def test_max_sharpe_weights_are_long_only_and_match_the_analytic_case() -> None:
    cov = np.diag([0.01, 0.04])
    mu = np.array([0.01, 0.01])
    w = R.max_sharpe_weights(mu, cov)
    assert w == pytest.approx([0.8, 0.2], abs=1e-4)  # w proportional to inverse variance when means are equal
    assert np.all(R.max_sharpe_weights(np.array([0.02, -0.01]), cov) >= 0)


def test_deflated_sharpe_falls_with_trials() -> None:
    x = _returns(1)["F0"] + 0.01
    one, many = R.deflated_sharpe(x, 1), R.deflated_sharpe(x, 1000)
    assert one.threshold == 0.0 and one.dsr == pytest.approx(one.psr)
    assert many.dsr < one.dsr and many.threshold > 0


def test_cscv_counts_every_split() -> None:
    rng = np.random.default_rng(2)
    res = R.cscv(rng.normal(0, 1, (96, 5)), blocks=8)
    assert res.logits.size == 70  # 8 choose 4
    assert 0 <= res.pbo <= 1


def test_reality_check_finds_a_strong_strategy() -> None:
    rng = np.random.default_rng(3)
    d = rng.normal(0, 0.04, (240, 8))
    d[:, 2] += 0.015
    res = R.reality_check(d, reps=300)
    assert res.white_p < 0.01 and res.spa_p < 0.01
    null = R.reality_check(d - d.mean(axis=0) - 0.002, reps=300)
    assert null.white_p > 0.5


def test_factor_momentum_signs_follow_past_returns() -> None:
    r = _returns(4)
    out, pos = R.factor_momentum(r, lookback=12)
    t = pos.index[10]
    past = r.loc[:t].iloc[-13:-1].sum()
    assert (pos.loc[t] == np.sign(past)).all()
    assert out.loc[t] == pytest.approx(float((np.sign(past) * r.loc[t]).mean()))


def test_predictive_oos_uses_only_known_outcomes() -> None:
    r = _returns(5, months=200)["F0"]
    x = r.rolling(12).mean()
    a = R.predictive_oos(r, x, horizon=12, min_months=60)
    later = r.copy()
    later.iloc[150:] = 0.5
    b = R.predictive_oos(later, x, horizon=12, min_months=60)
    t = r.index[130]  # outcomes of forecasts made by t end by t + 12 < month 150
    assert a.loc[:t, "forecast"].equals(b.loc[:t, "forecast"])
