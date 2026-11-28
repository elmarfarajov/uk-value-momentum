"""Trading costs: spread estimators, pooling, turnover accounting, stamp duty and banding."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from ukfactors import costs as C

IDX = pd.date_range("2005-01-31", periods=60, freq="ME")


def _cols(q: pd.DataFrame) -> dict[str, pd.DataFrame]:
    return {c: q[[c]].set_axis(["x"], axis=1) for c in ("high", "low", "close")}


def test_estimators_recover_a_wide_spread() -> None:
    f = _cols(C.simulate_quotes(0.02, vol=0.01, days=1000, ticks=200, seed=1))
    assert C.abdi_ranaldo(f["high"], f["low"], f["close"]).mean().iloc[0] == pytest.approx(0.02, abs=0.002)
    assert C.corwin_schultz(f["high"], f["low"]).mean().iloc[0] == pytest.approx(0.02, abs=0.004)


def test_clipping_biases_up_and_squared_does_not_clip() -> None:
    f = _cols(C.simulate_quotes(0.0, vol=0.02, days=1500, ticks=200, seed=2))
    s2 = C.abdi_ranaldo(f["high"], f["low"], f["close"], squared=True)["x"]
    assert (s2 < 0).any() and C.abdi_ranaldo(f["high"], f["low"], f["close"])["x"].mean() > 0.002


def test_isotonic_fit_is_non_increasing_and_keeps_nans() -> None:
    y = np.array([3.0, 1.0, 2.0, np.nan, 0.5, 0.7])
    out = C.isotonic_decreasing(y)
    finite = out[np.isfinite(out)]
    assert np.all(np.diff(finite) <= 1e-12) and np.isnan(out[3])
    assert finite.sum() == pytest.approx(np.nansum(y))


def test_pooled_spread_by_group() -> None:
    s2 = pd.DataFrame(np.tile([0.0001, 0.0001, 0.0004, 0.0004], (24, 1)), IDX[:24], list("abcd"))
    size = pd.DataFrame(np.tile([10.0, 9.0, 2.0, 1.0], (24, 1)), IDX[:24], list("abcd"))
    sp = C.pooled_spread(s2, size, groups=2, window=12)
    assert sp.iloc[-1].to_numpy() == pytest.approx([0.01, 0.01, 0.02, 0.02])


def test_legs_band_keeps_holdings() -> None:
    sig = pd.DataFrame(np.tile(np.arange(40.0), (3, 1)), IDX[:3])
    sig.iloc[1, 39] = 34.5  # the top stock slips to rank 36 of 40: out of the top 10%, inside the top 20%
    plain, _ = C.legs(sig, 0.1)
    banded, _ = C.legs(sig, 0.1, band=0.2)
    assert plain.iloc[1, 39] == 0 and banded.iloc[1, 39] > 0
    assert banded.sum(axis=1).to_numpy() == pytest.approx(1.0)


def test_costs_and_stamp_duty() -> None:
    rng = np.random.default_rng(3)
    ret = pd.DataFrame(rng.normal(0.01, 0.05, (60, 50)), IDX)
    sig = ret.rolling(3).sum()
    wl, ws = C.legs(sig, 0.1, min_stocks=10)
    spread = ret * 0 + 0.01
    base = C.long_short(wl, ws, ret, spread)
    free = C.long_short(wl, ws, ret, spread * 0, stamp=0.0, borrow=0.0)
    assert free.net.to_numpy() == pytest.approx(free.gross.to_numpy())
    assert base.stamp.to_numpy() == pytest.approx(0.005 * base.long.bought.loc[base.stamp.index].to_numpy())
    assert base.spread.to_numpy() == pytest.approx(0.005 * base.turnover.to_numpy())
    cover = C.long_short(wl, ws, ret, spread, stamp_on_cover=True)
    assert (cover.stamp >= base.stamp).all()
    t = C.table({"x": base})
    assert t.loc["x", "net"] == pytest.approx(
        t.loc["x", "gross"] - t.loc["x", "spread"] - t.loc["x", "stamp"] - t.loc["x", "borrow"]
    )


def test_break_even_scales_costs_to_zero() -> None:
    rng = np.random.default_rng(4)
    ret = pd.DataFrame(rng.normal(0.01, 0.05, (60, 50)), IDX)
    wl, ws = C.legs(ret.shift(1), 0.1, min_stocks=10)
    n = C.long_short(wl, ws, ret, ret * 0 + 0.004)
    k = C.break_even(n)
    assert (n.gross - k * (n.spread + n.stamp) - n.borrow).mean() == pytest.approx(0.0, abs=1e-12)


def test_smooth_averages_cohorts() -> None:
    w = pd.DataFrame([[1.0, 0.0], [0.0, 1.0], [0.0, 1.0]], IDX[:3])
    assert C.smooth(w, 2).iloc[1].tolist() == [0.5, 0.5]
