"""Large UK shocks and the factors: the Brexit referendum, the pandemic, and the 2022 gilt crisis.

The event days are fixed in advance, the first London session that could trade on each piece of
news. Everything that describes a company or a factor on an event day (betas, portfolio weights,
the market model) is estimated from earlier data only.

* **Event study** - market-model abnormal returns with an estimation window ending before the event
  (Brown and Warner 1985). One event day shared by every company makes their abnormal returns
  correlated, so inference uses the portfolio's own time series (and its empirical distribution),
  not the cross-section (Kolari and Pynnonen 2010). ``size_power`` measures what goes wrong otherwise.
* **Exposures** - each company's beta on the market, sterling and gilts over the 250 days to the
  month end before, and the return those betas predicted for a factor.
* **Factors** - daily long/short portfolios of today's FTSE 350 operating companies (a survivor
  sample), formed at the previous month end.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

EVENTS = {
    "Brexit vote": pd.Timestamp("2016-06-24"),
    "Covid crash": pd.Timestamp("2020-03-09"),
    "Vaccine news": pd.Timestamp("2020-11-09"),
    "Mini-budget": pd.Timestamp("2022-09-23"),
    "Bank rescue": pd.Timestamp("2022-09-28"),
}
DRIVERS = ("mkt", "gbp", "gilt")


def drivers(closes: pd.DataFrame, gbpusd: pd.Series) -> pd.DataFrame:
    """Daily returns of the All-Share, sterling against the dollar and the all-gilts fund, on common days.

    Returns are computed between consecutive common days, so a holiday on one side becomes one longer
    return on every series rather than a mismatch.
    """
    levels = pd.concat({"mkt": closes["^FTAS"], "gbp": gbpusd, "gilt": closes["IGLT.L"]}, axis=1).dropna()
    return levels.pct_change(fill_method=None).iloc[1:]


def align(daily: pd.DataFrame, index: pd.DatetimeIndex) -> pd.DataFrame:
    """Daily stock returns compounded onto the days of ``index`` (so that they match ``drivers``)."""
    d = daily[(daily.index >= index[0]) & (daily.index <= index[-1])]
    slot = np.searchsorted(index.to_numpy(), d.index.to_numpy(), side="left")
    if np.array_equal(d.index.to_numpy(), index.to_numpy()[slot]):
        return d.reindex(index)
    g = (1.0 + d).groupby(index.to_numpy()[slot]).prod(min_count=1) - 1.0
    return g.reindex(index)


def betas(stocks: pd.DataFrame, x: pd.DataFrame, end: pd.Timestamp, window: int = 250, min_obs: int = 200) -> pd.DataFrame:
    """Each company's OLS betas on the columns of ``x`` over the last ``window`` days up to and including ``end``."""
    xs = x.loc[:end].tail(window)
    y = stocks.reindex(xs.index)
    out = {}
    z_all = np.column_stack([np.ones(len(xs)), xs.to_numpy()])
    for t in y.columns:
        v = y[t].to_numpy(float)
        ok = np.isfinite(v)
        if ok.sum() >= min_obs:
            out[t] = np.linalg.lstsq(z_all[ok], v[ok], rcond=None)[0][1:]
    return pd.DataFrame.from_dict(out, orient="index", columns=list(x.columns), dtype=float)


def monthly_betas(stocks: pd.DataFrame, x: pd.DataFrame, window: int = 250) -> dict[pd.Timestamp, pd.DataFrame]:
    """Betas at every calendar month end once a full window is available."""
    ends = pd.date_range(x.index[window] + pd.offsets.MonthEnd(0), x.index[-1], freq="ME")
    return {e: betas(stocks, x, e, window) for e in ends}


def quintiles(signal: pd.Series, share: float = 0.2) -> tuple[list[str], list[str]]:
    """The top and bottom ``share`` of a signal."""
    s = signal.dropna().sort_values(kind="stable")
    n = max(int(len(s) * share), 1)
    return [str(c) for c in s.index[-n:]], [str(c) for c in s.index[:n]]


def members(signals: pd.DataFrame, share: float = 0.2, min_names: int = 50) -> dict[pd.Timestamp, tuple[list[str], list[str]]]:
    """Long and short lists at each month end."""
    return {pd.Timestamp(str(t)): quintiles(r, share) for t, r in signals.iterrows() if r.notna().sum() >= min_names}


def daily_factor(daily: pd.DataFrame, lists: dict[pd.Timestamp, tuple[list[str], list[str]]]) -> pd.Series:
    """Equal-weighted long minus short each day, with the lists formed at the previous month end."""
    parts = []
    for e, (long, short) in sorted(lists.items()):
        nxt = e + pd.offsets.MonthEnd(1)
        d = daily.loc[(daily.index > e) & (daily.index <= nxt)]
        if len(d):
            parts.append(d[long].mean(axis=1) - d[short].mean(axis=1))
    return pd.concat(parts).sort_index()


# --- event study --------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Window:
    car: float
    z: float  # CAR over its estimation-window standard deviation, scaled by the square root of the length
    p: float  # share of placebo windows of the same length at least as large in absolute value


def abnormal(
    y: pd.Series, market: pd.Series, date: pd.Timestamp, before: int = 10, after: int = 60, estimation: int = 240
) -> tuple[pd.Series, float]:
    """Market-model abnormal returns over event days -before..after, and the estimation-window residual s.d.

    The model is fitted on the ``estimation`` days that end just before day -before.
    """
    d = pd.concat([y, market], axis=1).dropna()
    z = int(np.searchsorted(d.index, date))
    est = d.iloc[z - before - estimation : z - before]
    if len(est) < estimation:
        raise ValueError("not enough history before the event")
    xm = np.column_stack([np.ones(len(est)), est.iloc[:, 1].to_numpy()])
    b = np.linalg.lstsq(xm, est.iloc[:, 0].to_numpy(), rcond=None)[0]
    res = est.iloc[:, 0].to_numpy() - xm @ b
    sd = float(np.sqrt(res @ res / (len(est) - 2)))
    win = d.iloc[z - before : z + after + 1]
    ar = win.iloc[:, 0].to_numpy() - b[0] - b[1] * win.iloc[:, 1].to_numpy()
    return pd.Series(ar, index=np.arange(-before, -before + len(win))), sd


def placebo_cars(
    y: pd.Series,
    market: pd.Series,
    k: int,
    exclude: list[pd.Timestamp],
    gap: int = 60,
    before: int = 10,
    estimation: int = 240,
    step: int = 5,
) -> np.ndarray:
    """k-day abnormal returns at every ``step``-th date more than ``gap`` days away from the excluded events."""
    d = pd.concat([y, market], axis=1).dropna()
    bad = [int(np.searchsorted(d.index, e)) for e in exclude]
    out = []
    for z in range(before + estimation, len(d) - k, step):
        if min((abs(z - b) for b in bad), default=gap + 1) <= gap:
            continue
        ar, _ = abnormal(d.iloc[:, 0], d.iloc[:, 1], d.index[z], before, k - 1, estimation)
        out.append(float(ar.loc[0 : k - 1].sum()))
    return np.array(out)


def windows(
    y: pd.Series, market: pd.Series, date: pd.Timestamp, lengths: tuple[int, ...], exclude: list[pd.Timestamp], step: int = 5
) -> dict[int, Window]:
    """CAR over event days 0..k-1 for each length k, with its z and its empirical p-value."""
    ar, sd = abnormal(y, market, date, after=max(lengths))
    out = {}
    for k in lengths:
        car = float(ar.loc[0 : k - 1].sum())
        pl = placebo_cars(y, market, k, exclude, step=step)
        out[k] = Window(car, car / (sd * np.sqrt(k)), float((1 + (np.abs(pl) >= abs(car)).sum()) / (1 + pl.size)))
    return out


# --- exposures ----------------------------------------------------------------------------------------


def attribution(day: pd.Series, lists: tuple[list[str], list[str]], beta: pd.DataFrame, x: pd.Series) -> pd.Series:
    """A factor's one-day return split into its pre-event betas times the drivers' returns, and the rest.

    Only companies with both a return and betas count; the parts add up to the return exactly.
    """
    ok = set(beta.index) & set(day.dropna().index)
    long, short = ([c for c in side if c in ok] for side in lists)
    total = float(day[long].mean() - day[short].mean())
    b = beta.loc[long].mean() - beta.loc[short].mean()
    parts = {c: float(b[c] * x[c]) for c in beta.columns}
    return pd.Series({**parts, "rest": total - sum(parts.values()), "total": total})


def cross_section(day: pd.Series, beta: pd.Series) -> tuple[float, float, float]:
    """Slope of the day's returns on one pre-event beta, its correlation, and the number of companies."""
    d = pd.concat([day, beta], axis=1).dropna().to_numpy()
    slope = np.polyfit(d[:, 1], d[:, 0], 1)[0]
    return float(slope), float(np.corrcoef(d.T)[0, 1]), float(len(d))


def slopes(stocks: pd.DataFrame, by_month: dict[pd.Timestamp, pd.DataFrame], x: pd.DataFrame) -> pd.DataFrame:
    """Every day, the cross-sectional slopes of returns on last month end's betas (Fama-MacBeth, one a day)."""
    rows = {}
    for e, b in by_month.items():
        d = stocks.loc[(stocks.index > e) & (stocks.index <= e + pd.offsets.MonthEnd(1)), b.index]
        for t, r in d.iterrows():
            ok = r.notna().to_numpy()
            if ok.sum() < 50:
                continue
            z = np.column_stack([np.ones(ok.sum()), b.to_numpy()[ok]])
            rows[t] = np.linalg.lstsq(z, r.to_numpy(float)[ok], rcond=None)[0][1:]
    return pd.DataFrame.from_dict(rows, orient="index", columns=list(x.columns)).sort_index()


def retained(lists: dict[pd.Timestamp, tuple[list[str], list[str]]], horizon: int, side: int = 0) -> pd.Series:
    """Share of each month's long (0) or short (1) list still on it ``horizon`` months later."""
    out = {}
    for t, ls in lists.items():
        later = t + pd.offsets.MonthEnd(horizon)
        if later in lists:
            out[t] = len(set(ls[side]) & set(lists[later][side])) / len(ls[side])
    return pd.Series(out, dtype=float).sort_index()


# --- how event-study tests behave (Brown and Warner 1985) ---------------------------------------------


def size_power(
    stocks: pd.DataFrame,
    market: pd.Series,
    effects: tuple[float, ...],
    n: int = 40,
    draws: int = 1000,
    seed: int = 0,
    estimation: int = 120,
    pools: list[list[str]] | None = None,
) -> pd.DataFrame:
    """Rejection rates at 5% of three one-day tests on random real days with a planted effect.

    Each draw takes ``n`` companies (from one random pool, if pools such as industries are given) and one
    event day common to all. 'cross-section' divides the mean abnormal return by its cross-sectional
    standard error; 'portfolio' by the standard deviation of the group's own abnormal return over the
    estimation window; 'separate days' is the cross-sectional test when each company has its own day.
    """
    rng = np.random.default_rng(seed)
    r = stocks.to_numpy(float)
    m = market.reindex(stocks.index).to_numpy(float)
    cols = {c: i for i, c in enumerate(stocks.columns)}
    idx_pools = [np.array([cols[c] for c in p if c in cols]) for p in pools] if pools else [np.arange(r.shape[1])]
    idx_pools = [p for p in idx_pools if p.size >= 8]

    def ar_block(t: int, who: np.ndarray) -> np.ndarray | None:
        est = slice(t - 10 - estimation, t - 10)
        y, xm = r[est][:, who], np.column_stack([np.ones(estimation), m[est]])
        good = np.isfinite(y).all(axis=0) & np.isfinite(r[t, who])
        if good.sum() < 5 or not np.isfinite(xm).all() or not np.isfinite(m[t]):
            return None
        b = np.linalg.lstsq(xm, y[:, good], rcond=None)[0]
        return np.vstack([y[:, good] - xm @ b, r[t, who[good]] - b[0] - b[1] * m[t]])

    hits = {k: np.zeros(len(effects)) for k in ("cross-section", "portfolio", "separate days")}
    done = 0
    first = estimation + 10
    while done < draws:
        pool = idx_pools[rng.integers(len(idx_pools))]
        who = rng.choice(pool, min(n, pool.size), replace=False)
        block = ar_block(int(rng.integers(first, len(r))), who)
        if block is None:
            continue
        singles = []
        for c in who:
            one = None
            for _ in range(20):
                t = int(rng.integers(first, len(r)))
                y = np.r_[r[t - 10 - estimation : t - 10, c], r[t, c]]
                mm = np.r_[m[t - 10 - estimation : t - 10], m[t]]
                if np.isfinite(y).all() and np.isfinite(mm).all():
                    xm = np.column_stack([np.ones(estimation), mm[:-1]])
                    b = np.linalg.lstsq(xm, y[:-1], rcond=None)[0]
                    one = y[-1] - b[0] - b[1] * mm[-1]
                    break
            if one is not None:
                singles.append(one)
        if len(singles) < 5:
            continue
        event, s = block[-1], np.array(singles)
        port = block[:-1].mean(axis=1)
        sd_port = port.std(ddof=2)
        for j, eff in enumerate(effects):
            hits["cross-section"][j] += abs((event + eff).mean() / (event.std(ddof=1) / np.sqrt(event.size))) > 1.96
            hits["portfolio"][j] += abs((event + eff).mean() / sd_port) > 1.96
            hits["separate days"][j] += abs((s + eff).mean() / (s.std(ddof=1) / np.sqrt(s.size))) > 1.96
        done += 1
    return pd.DataFrame(hits, index=list(effects)) / draws


def simulate(n: int = 60, days: int = 900, seed: int = 0) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Stocks driven by three known drivers: returns, drivers and true betas (for the checks)."""
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2014-01-01", periods=days)
    x = pd.DataFrame(rng.normal(0, [0.009, 0.006, 0.004], (days, 3)), index=idx, columns=list(DRIVERS))
    b = pd.DataFrame(
        rng.normal([1.0, -0.3, 0.2], [0.3, 0.5, 0.4], (n, 3)), index=[f"S{i}" for i in range(n)], columns=list(DRIVERS)
    )
    r = pd.DataFrame(x.to_numpy() @ b.to_numpy().T + rng.normal(0, 0.012, (days, n)), index=idx, columns=b.index)
    return r, x, b
