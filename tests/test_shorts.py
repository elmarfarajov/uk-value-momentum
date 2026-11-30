"""Short sellers: disclosures to short interest, cleaning, matching, portfolios, events, placebo."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from ukfactors import shorts as S
from ukfactors.data import fca


def _disc(rows: list[tuple[str, str, float, str]]) -> pd.DataFrame:
    d = pd.DataFrame(rows, columns=["holder", "isin", "position", "date"])
    return d.assign(date=pd.to_datetime(d["date"]), issuer="X")


def test_spells_follow_the_disclosure_rules() -> None:
    d = _disc(
        [
            ("A", "S", 0.6, "2020-01-02"),
            ("A", "S", 0.8, "2020-02-03"),
            ("A", "S", 0.4, "2020-03-02"),
            ("B", "S", 1.5, "2020-02-10"),
        ]
    )
    sp = fca.spells(d, stale_days=10_000)
    at = fca.at_dates(sp, pd.DatetimeIndex(["2020-01-15", "2020-02-15", "2020-03-15"])).set_index("date")
    assert at.loc["2020-01-15", "si"] == pytest.approx(0.6)
    assert at.loc["2020-02-15", "si"] == pytest.approx(2.3) and at.loc["2020-02-15", "holders"] == 2
    assert at.loc["2020-03-15", "si"] == pytest.approx(1.5)  # A's 0.4% is below the public threshold


def test_a_vanished_holders_open_position_is_ended() -> None:
    d = _disc([("A", "S", 0.9, "2016-01-04"), ("B", "T", 0.7, "2020-01-02"), ("B", "T", 0.8, "2020-06-01")])
    sp = fca.spells(d, stale_days=365)
    assert sp[sp["holder"] == "A"]["end"].iloc[0] == pd.Timestamp("2016-01-05")
    assert pd.isna(sp[sp["holder"] == "B"]["end"].iloc[-1])


def test_events_mark_openings_and_closings() -> None:
    d = _disc(
        [
            ("A", "S", 0.6, "2020-01-02"),
            ("A", "S", 0.7, "2020-01-10"),
            ("A", "S", 0.3, "2020-02-03"),
            ("A", "S", 0.5, "2020-03-02"),
        ]
    )
    assert list(fca.events(d)["kind"]) == ["open", "close", "open"]


def test_names_match_through_legal_forms_and_aliases() -> None:
    assert fca.norm("BRITISH LAND COMPANY PUBLIC LIMITED COMPANY(THE)") == fca.norm("British Land")
    assert fca.norm("MARKS AND SPENCER GROUP P.L.C.") == fca.norm("Marks & Spencer")
    assert fca.norm("J SAINSBURY PLC") == fca.norm("Sainsbury's")
    c = pd.DataFrame({"company": ["Bellway", "Nobody"], "yahoo": ["BWY.L", "NO.L"]})
    d = pd.DataFrame({"issuer": ["BELLWAY P L C"], "isin": ["GB1"], "date": [pd.Timestamp("2020-01-01")]})
    assert fca.match(c, d).to_dict() == {"BWY.L": "GB1"}


def test_deciles_bins_and_spread() -> None:
    idx = pd.date_range("2015-01-31", periods=24, freq="ME")
    sig = pd.DataFrame(np.tile(np.arange(40.0), (24, 1)), index=idx)
    si = pd.DataFrame(np.tile(np.where(np.arange(40) < 4, 3.0, 0.0), (24, 1)), index=idx)
    t = S.by_decile(si, sig)
    assert t.loc[1, "shorted"] == 1.0 and t.loc[10, "shorted"] == 0.0
    assert set(np.unique(S.bins(pd.DataFrame([[0.0, 0.7, 2.5, 7.0]])))) == {0, 1, 2, 3}
    rng = np.random.default_rng(0)
    a = pd.Series(rng.normal(0.01, 0.02, 200))
    sp = S.spread(a, a * 0, pd.Series(rng.normal(0, 0.03, 200)))
    assert sp.mean == pytest.approx(12 * a.mean()) and sp.months == 200


def test_placebo_is_centred_on_zero_without_an_effect() -> None:
    rng = np.random.default_rng(1)
    idx = pd.date_range("2015-01-31", periods=36, freq="ME")
    r = pd.DataFrame(rng.normal(0.01, 0.05, (36, 50)), index=idx)
    si = pd.DataFrame(rng.choice([0.0, 1.0], (36, 50)), index=idx)
    pl = S.placebo(r, si, draws=40)
    assert abs(pl.mean()) < 0.01


def test_concentration_shares() -> None:
    sp = pd.DataFrame(
        {
            "holder": ["A", "B", "B"],
            "isin": ["X", "X", "Y"],
            "start": pd.to_datetime(["2020-01-01"] * 3),
            "end": pd.NaT,
            "value": [1.0, 1.0, 2.0],
        }
    )
    c = S.concentration(sp, pd.DatetimeIndex(["2020-06-30"]))
    assert c["holders"].iloc[0] == 2 and c["top10"].iloc[0] == 1.0 and c["hhi"].iloc[0] == pytest.approx(0.25**2 + 0.75**2)


def test_monthly_short_interest_on_synthetic_data(use_data: Path) -> None:
    from ukfactors.data import yahoo

    d, info = fca.clean(fca.load())
    assert info["kept"] == len(d)
    isin = fca.match(yahoo.constituents(), d)
    assert len(isin) > 5 and not isin.duplicated().any()
    m = S.monthly(fca.spells(d), isin, pd.date_range("2013-01-31", "2024-12-31", freq="ME"))
    assert (m["si"] >= 0).all().all() and m["si"].to_numpy().max() > 0
