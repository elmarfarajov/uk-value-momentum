"""The AIM stamp-duty experiment: fixed effects, DiD, event study, abnormal returns, synthetic control, momentum."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from ukfactors import aim as A
from ukfactors.data import yahoo


def test_twoway_on_a_balanced_two_by_two_is_the_difference_of_means() -> None:
    d = A.simulate_panel(units=20, months=10, seed=1)
    post = d["date"] >= d["date"].iloc[5]
    f = A.twoway(d["y"].to_numpy(), (post * d["aim"]).to_numpy(float), d["ticker"].to_numpy(), d["date"].to_numpy())
    m = d.groupby([d["aim"], post])["y"].mean()
    assert f.coef[0] == pytest.approx((m[1.0, True] - m[1.0, False]) - (m[0.0, True] - m[0.0, False]), abs=1e-10)


def test_did_recovers_a_planted_effect_and_splits_by_group() -> None:
    d = A.simulate_panel(units=300, months=24, effect=0.4, seed=2).rename(columns={"y": "v"})
    pre, post = ("2010-01", "2010-12"), ("2011-01", "2011-12")
    f = A.did(d, "v", pre, post)
    assert abs(f["did"][0] - 0.4) < 3 * f["did"][1]
    treated = sorted(set(d.loc[d["aim"] == 1, "ticker"]))
    g = A.did(d, "v", pre, post, groups={"a": set(treated[:45]), "b": set(treated[45:])})
    assert g.names == ("a", "b") and all(abs(c - 0.4) < 0.2 for c in g.coef)
    t = A.did(d, "v", pre, post, trend=True)
    assert t.names == ("did", "trend") and abs(t["trend"][0]) < 0.02


def test_event_study_reference_quarter_is_zero() -> None:
    d = A.simulate_panel(units=40, months=24, seed=3).rename(columns={"y": "v"})
    es = A.event_study(d, "v", ref="2010Q4")
    assert es.loc[pd.Period("2010Q4", "Q"), "coef"] == 0.0 and len(es) == 8


def test_car_accumulates_from_day_zero() -> None:
    days = pd.bdate_range("2013-01-01", periods=200)
    daily = pd.DataFrame({"A.L": 0.0, "M.L": 0.0}, index=days)
    daily.loc[days[150:153], "A.L"] = 0.01
    daily.iloc[:100, 0] = np.random.default_rng(0).normal(0, 0.01, 100)
    c = A.car(daily, {"A.L"}, {"M.L"}, days[150])
    assert c.loc[c["day"] == -1, "car"].iloc[0] == pytest.approx(0.0)
    assert c.loc[c["day"] == 5, "car"].iloc[0] == pytest.approx(0.03)
    assert np.isnan(c.loc[c["day"] == -3, "se"].iloc[0]) and c.loc[c["day"] == 3, "se"].iloc[0] > 0


def test_synthetic_control_and_placebos() -> None:
    rng = np.random.default_rng(5)
    idx = pd.date_range("2010-01-31", periods=80, freq="ME")
    donors = pd.DataFrame(rng.normal(size=(80, 8)).cumsum(axis=0), index=idx, columns=[f"D{i}" for i in range(8)])
    treated = 0.5 * donors["D1"] + 0.5 * donors["D4"]
    s = A.synth(treated, donors, "2013-02", ("2014-05", "2016-04"))
    assert s.weights.sum() == pytest.approx(1.0) and s.weights[["D1", "D4"]].sum() > 0.99
    pl = A.placebos_in_space(treated, donors, "2013-02")
    assert list(pl.index[:2]) == ["AIM", "D0"] and len(pl) == 9


def test_momentum_ranks_past_winners() -> None:
    idx = pd.date_range("2010-01-31", periods=30, freq="ME")
    rows = []
    for i in range(30):
        r = np.full(30, 0.01 * (i - 15) / 15)  # persistent: past winners keep winning
        rows += [{"date": d, "ticker": f"S{i}", "ret": x, "group": "AIM"} for d, x in zip(idx, r, strict=True)]
    m = A.momentum(pd.DataFrame(rows), "AIM")
    assert len(m) > 10 and (m > 0).all()


def test_event_measures_from_daily_bars() -> None:
    days = pd.bdate_range("2014-01-01", "2014-02-28")
    rng = np.random.default_rng(0)
    close = pd.DataFrame({"X.L": 100 * np.exp(np.cumsum(rng.normal(0, 0.01, days.size)))}, index=days)
    high, low = close * 1.01, close * 0.99
    volume = pd.DataFrame({"X.L": 1e5}, index=days)
    volume.iloc[3] = 0
    out = yahoo.event_measures(high, low, close, close, volume)
    jan = out[out["date"] == "2014-01-31"].iloc[0]
    assert jan["value_gbp"] == pytest.approx((close.loc["2014-01"] * 1e5 / 100).drop(days[3]).median().iloc[0])
    assert jan["zero"] == pytest.approx(1 / 23) and jan["days"] == 23
    r = close.pct_change().loc["2014-01", "X.L"]
    v = (close * 1e5 / 100 / 1e6).loc["2014-01", "X.L"]
    assert jan["amihud"] == pytest.approx((r.abs() / v).drop(days[3]).mean())


def test_real_panel_shape_on_synthetic_data(use_data: Path) -> None:
    p = A.prepare(yahoo.event_panel())
    assert set(p["group"]) == {"AIM", "Main"} and p["ticker"].nunique() == 60
    ctrl = A.matched_controls(p)
    assert ctrl and not ctrl & set(p.loc[p["aim"] == 1, "ticker"])
    f = A.did(p, "lvalue")
    assert abs(f["did"][0] - 0.3) < 4 * f["did"][1]
    b = A.balance(p, ctrl)
    assert list(b.index) == ["AIM", "Main, matched", "Main, all"]


def test_exchange_lists_decide_both_groups() -> None:
    from ukfactors.data import lse

    dates = pd.to_datetime(["2012-01-31", "2014-02-28", "2016-10-31"])
    rows = [(d, "ALPHA PLC", "AIM") for d in dates]
    rows += [(dates[0], "BETA OIL PLC", "AIM"), (dates[1], "BETA OIL PLC", "AIM"), (dates[2], "BETA ENERGY PLC", "AIM")]
    rows += [(dates[0], "GAMMA HLDGS", "Main Market"), (dates[1], "GAMMA HLDGS", "AIM"), (dates[2], "GAMMA HLDGS", "AIM")]
    rows += [(d, "DELTA GROUP", "Main Market") for d in dates]
    lists = pd.DataFrame(rows, columns=["date", "company", "market"])
    names = {"A": ("ALPHA PLC",), "B": ("BETA OIL PLC", "BETA ENERGY PLC"), "B1": ("BETA OIL PLC",), "G": ("GAMMA HLDGS",)}
    ok = lse.on_aim_throughout(lists, names)
    assert ok.to_dict() == {"A": True, "B": True, "B1": False, "G": False}
    today = pd.Series(["Gamma Holdings plc", "Delta Group", "Alpha"])
    assert lse.ever_on_aim(lists, today).tolist() == [True, False, True]


def test_treated_and_control_groups_do_not_overlap() -> None:
    assert len(yahoo.AIM_COMPANIES) == len(set(yahoo.AIM_TICKERS)) == 63
    assert {"NXT", "GRG", "PHP", "MCB"}.isdisjoint(yahoo.AIM_TICKERS)
    assert set(yahoo.AIM_TICKERS) <= yahoo.AIM_ALUMNI and "JD" not in yahoo.AIM_ALUMNI
