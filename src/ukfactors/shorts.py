"""Short sellers and the UK cross-section: whom they short, and whether their positions predict returns.

The FCA publishes every net short position of 0.5% of a company's shares or more (``data.fca``).
Summed over holders, the public positions give a lower bound on each company's short interest:
positions between 0.1% and 0.5% are reported to the FCA but not published. Month by month this
module asks:

* **who is shorted** - short interest by momentum, long-term reversal (the value stand-in of
  ADR 0015) and liquidity decile;
* **does it predict** - next-month returns of portfolios by short interest, Fama-MacBeth slopes
  with Newey-West errors (Boehmer, Jones and Zhang 2008; Jones, Reed and Waller 2016 for the
  European disclosures), and a placebo that shuffles short interest across companies;
* **the news in a disclosure** - daily abnormal returns around the day a position crosses 0.5%,
  or falls below it;
* **momentum's short leg** - past losers with and without disclosed shorts;
* **who the short sellers are** - holders per company and the concentration of the industry.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from . import stats
from .data import fca

BINS = (0.0, 1e-9, 2.0, 5.0, np.inf)
BIN_LABELS = ("none", "0.5-2%", "2-5%", "over 5%")


def monthly(sp: pd.DataFrame, isin: pd.Series, months: pd.DatetimeIndex) -> dict[str, pd.DataFrame]:
    """Month-end short interest, holders and largest position by Yahoo ticker (zero where none is disclosed)."""
    long = fca.at_dates(sp, months)
    back = pd.Series(isin.index, index=isin.to_numpy())
    long = long[long["isin"].isin(back.index)].assign(ticker=lambda x: x["isin"].map(back))
    out = {}
    for col in ("si", "holders", "largest"):
        w = long.pivot_table(index="date", columns="ticker", values=col, aggfunc="sum")
        out[col] = w.reindex(index=months, columns=isin.index).fillna(0.0)
    return out


def by_decile(si: pd.DataFrame, signal: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Time-averaged mean short interest and share of companies shorted, by cross-sectional decile of ``signal``."""
    rows = []
    for t in si.index.intersection(signal.index):
        s = signal.loc[t].dropna()
        v = si.loc[t].reindex(s.index)
        if len(s) < 3 * n:
            continue
        q = pd.qcut(s.rank(method="first"), n, labels=False) + 1
        rows.append(pd.DataFrame({"decile": q, "si": v, "shorted": v > 0}).groupby("decile").mean().assign(date=t))
    out = pd.concat(rows)
    return out.groupby(level=0)[["si", "shorted"]].mean()


def bins(si: pd.DataFrame) -> pd.DataFrame:
    """Short-interest group of each company-month: 0 none, 1 0.5-2%, 2 2-5%, 3 over 5%."""
    return pd.DataFrame(np.digitize(si.to_numpy(), BINS[1:-1], right=False), index=si.index, columns=si.columns)


def group_returns(
    returns: pd.DataFrame, groups: pd.DataFrame, labels: tuple[str, ...] = BIN_LABELS, min_names: int = 3
) -> pd.DataFrame:
    """Equal-weighted next-month return of each group formed at month end (columns: labels)."""
    g = groups.shift(1).reindex(returns.index)
    out = {}
    for k, lab in enumerate(labels):
        mask = (g == k) & returns.notna()
        n = mask.sum(axis=1)
        out[lab] = returns.where(mask).mean(axis=1).where(n >= min_names)
    return pd.DataFrame(out)


@dataclass(frozen=True)
class Spread:
    mean: float  # % a year
    t: float
    alpha: float  # against the equal-weighted universe, % a year
    alpha_t: float
    months: int


def spread(long: pd.Series, short: pd.Series, market: pd.Series) -> Spread:
    """Long minus short, annualised, with its Newey-West t and its alpha on the market."""
    d = pd.concat([long - short, market], axis=1).dropna()
    if len(d) < 12:  # too short to say anything
        return Spread(np.nan, np.nan, np.nan, np.nan, len(d))
    y, x = d.iloc[:, 0].to_numpy(), d.iloc[:, 1].to_numpy()
    xm = np.column_stack([np.ones(len(x)), x])
    b = np.linalg.lstsq(xm, y, rcond=None)[0]
    e = y - xm @ b
    # Newey-West standard error of the intercept: the long-run variance of the residual over n
    se = np.sqrt(stats.long_run_variance(e) / len(y) * (1 + np.mean(x) ** 2 / np.var(x)))
    return Spread(12 * float(y.mean()), stats.nw_tstat(y), 12 * float(b[0]), float(b[0] / se), len(y))


def placebo(returns: pd.DataFrame, si: pd.DataFrame, draws: int = 500, seed: int = 0) -> np.ndarray:
    """Shorted-minus-unshorted spread (% a year) with the shorted flags shuffled across companies within each month.

    Only companies with a return the next month take part, so each shuffle keeps the month's number
    of shorted companies among those that count.
    """
    rng = np.random.default_rng(seed)
    nxt = returns.shift(-1).reindex(index=si.index, columns=si.columns).notna().to_numpy()
    flags = (si > 0).to_numpy(float)
    out = np.empty(draws)
    for i in range(draws):
        sh = np.full(flags.shape, np.nan)
        for t in range(sh.shape[0]):
            idx = np.flatnonzero(nxt[t])
            sh[t, idx] = flags[t, rng.permutation(idx)]
        r = group_returns(returns, pd.DataFrame(sh, index=si.index, columns=si.columns), ("none", "shorted"))
        out[i] = 12 * (r["shorted"] - r["none"]).mean()
    return out


def car(daily: pd.DataFrame, ev: pd.DataFrame, before: int = 10, after: int = 60, min_events: int = 20) -> pd.DataFrame:
    """Mean cumulative abnormal return (stock less the equal-weighted universe) around events.

    ``ev`` has columns ticker and date; day 0 is the first trading day on or after the date (the
    position date; the FCA publishes the next afternoon). Returns mean CAR, its standard error across
    events, and the number of events, by event day.
    """
    market = daily.mean(axis=1)
    ab = daily.sub(market, axis=0)
    idx = ab.index
    paths = []
    for tk, d in zip(ev["ticker"], ev["date"], strict=True):
        if tk not in ab.columns:
            continue
        z = int(np.searchsorted(idx, d))
        if z - before < 0 or z + after >= len(idx):
            continue
        x = ab[tk].iloc[z - before : z + after + 1].to_numpy()
        if np.isnan(x).mean() > 0.2:
            continue
        x = np.nan_to_num(x)
        c = np.cumsum(x) - np.cumsum(x)[before - 1]
        paths.append(c)
    days = np.arange(-before, after + 1)
    if len(paths) < min_events:
        return pd.DataFrame({"car": np.nan, "se": np.nan, "n": len(paths)}, index=days)
    p = np.vstack(paths)
    return pd.DataFrame({"car": p.mean(axis=0), "se": p.std(axis=0, ddof=1) / np.sqrt(len(p)), "n": len(p)}, index=days)


def concentration(sp: pd.DataFrame, months: pd.DatetimeIndex) -> pd.DataFrame:
    """Each month: number of active holders, the share of all disclosed short interest held by the ten largest, and its HHI."""
    rows = []
    starts, ends = sp["start"].to_numpy(), sp["end"].fillna(pd.Timestamp.max).to_numpy()
    for t in months:
        live = sp[(starts <= np.datetime64(t)) & (ends > np.datetime64(t))]
        by = live.groupby("holder")["value"].sum()
        w = by / by.sum() if by.sum() > 0 else by
        rows.append(
            {
                "date": t,
                "holders": len(by),
                "positions": len(live),
                "top10": float(w.nlargest(10).sum()),
                "hhi": float((w**2).sum()),
            }
        )
    return pd.DataFrame(rows).set_index("date")


def simulate_disclosures(seed: int = 0, holders: int = 15, shares: int = 25, days: int = 300) -> pd.DataFrame:
    """Disclosures that random positions would produce under the rules (0.5% threshold, 0.1% steps), for the checks."""
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range("2015-01-01", periods=days)
    rows = []
    for h in range(holders):
        for s in range(shares):
            if rng.random() > 0.3:
                continue
            x = np.round(np.clip(np.cumsum(rng.normal(0, 0.08, days)) + rng.uniform(0, 1), 0, None), 2)
            last = None
            for t, v in enumerate(x):
                if last is None:
                    report = v >= fca.THRESHOLD
                else:
                    crossed = (v >= fca.THRESHOLD) != (last >= fca.THRESHOLD)
                    step = last >= fca.THRESHOLD and int(v * 10) != int(last * 10)
                    report = crossed or step
                if report:
                    rows.append({"holder": f"H{h}", "isin": f"S{s}", "position": float(v), "date": dates[t]})
                    last = v
    return pd.DataFrame(rows)


def brute_force_interest(disc: pd.DataFrame, dates: pd.DatetimeIndex) -> pd.DataFrame:
    """Short interest by share and date with a plain loop over days (the check for ``fca.at_dates``)."""
    out = pd.DataFrame(0.0, index=dates, columns=sorted(disc["isin"].unique()))
    for (_, isin), g in disc.groupby(["holder", "isin"]):
        g = g.sort_values("date")
        for t in dates:
            past = g[g["date"] <= t]
            if len(past):
                v = past["position"].iloc[-1]
                out.loc[t, isin] += v if v >= fca.THRESHOLD else 0.0
    return out
