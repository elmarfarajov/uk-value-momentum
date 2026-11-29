"""The AIM stamp-duty experiment: did abolishing the 0.5% tax on AIM shares change how they trade?

On 20 March 2013 the Budget announced that shares on growth markets such as AIM would be freed
from stamp duty and stamp duty reserve tax from 28 April 2014. The same Budget let AIM shares be
held in ISAs from 5 August 2013. Main-market shares kept paying 0.5% on every purchase, so they
are a control group, and the gap between the dates separates the two policies:

* announcement (March 2013) - both policies become known; prices can move, trading cannot yet;
* ISA eligibility (August 2013) - new buyers, no change in the cost of a trade;
* abolition (May 2014 on) - the cost of a round trip falls by half a percentage point.

The tools are standard: two-way fixed-effects difference in differences with standard errors
clustered by company (Bertrand, Duflo and Mullainathan 2004), an event study in quarters,
daily abnormal returns around the dates, a synthetic control (Abadie, Diamond and Hainmueller
2010) with placebos in space and in time, and momentum profits in each market before and after.
Both groups are survivor samples of today's companies (ADR 0020).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.optimize import nnls

ANNOUNCE = pd.Timestamp("2013-03-20")
ISA = pd.Timestamp("2013-08-05")
EFFECTIVE = pd.Timestamp("2014-04-28")
PRE = ("2012-05", "2014-03")  # two years before abolition
POST = ("2014-05", "2016-04")  # two years after; April 2014 is the transition month
OUTCOMES = {
    "lvalue": "Log value traded",
    "lamihud": "Log Amihud illiquidity",
    "ar": "High-low spread",
    "lvol": "Log daily volatility",
    "zero": "Share of zero-return days",
}


def prepare(
    raw: pd.DataFrame,
    start: str = "2010-01",
    end: str = "2017-12",
    core: tuple[str, str] = ("2012-01", "2016-12"),
    min_months: int = 55,
) -> pd.DataFrame:
    """The analysis panel: companies with at least ``min_months`` months of data in the core window."""
    p = raw[(raw["date"] >= start) & (raw["date"] <= pd.Timestamp(end) + pd.offsets.MonthEnd(0))].copy()
    inside = p[(p["date"] >= core[0]) & (p["date"] <= pd.Timestamp(core[1]) + pd.offsets.MonthEnd(0))]
    counts = inside.groupby("ticker").size()
    p = p[p["ticker"].isin(counts[counts >= min_months].index)]
    with np.errstate(divide="ignore"):
        p["lvalue"] = np.log(p["value_gbp"].where(p["value_gbp"] > 0))
        p["lamihud"] = np.log(p["amihud"].where(p["amihud"] > 0))
        p["lvol"] = np.log(p["vol"].where(p["vol"] > 0))
    p["aim"] = (p["group"] == "AIM").astype(float)
    return p.reset_index(drop=True)


# --- two-way fixed effects with clustered errors ----------------------------------------------------


@dataclass(frozen=True)
class Fit:
    coef: np.ndarray
    se: np.ndarray
    names: tuple[str, ...]
    nobs: int
    clusters: int

    def __getitem__(self, name: str) -> tuple[float, float]:
        i = self.names.index(name)
        return float(self.coef[i]), float(self.se[i])


def _demean(v: np.ndarray, codes: list[np.ndarray], iters: int = 1000, tol: float = 1e-13) -> np.ndarray:
    """Remove every fixed effect by alternating projections (exact for one effect, converges for two)."""
    v = v.astype(float).copy()
    counts = [np.bincount(c) for c in codes]
    for _ in range(iters):
        before = v.copy()
        for c, n in zip(codes, counts, strict=True):
            sums = np.stack([np.bincount(c, weights=col, minlength=n.size) for col in v.T], axis=1)
            v -= (sums / n[:, None])[c]
        if np.max(np.abs(v - before)) < tol:
            break
    return v


def twoway(y: np.ndarray, x: np.ndarray, unit: np.ndarray, time: np.ndarray, names: tuple[str, ...] | None = None) -> Fit:
    """OLS of y on x with unit and time fixed effects; standard errors clustered by unit.

    The small-sample factor is statsmodels' with the fixed effects counted as regressors:
    G/(G-1) x (N-1)/(N-K).
    """
    x = np.atleast_2d(np.asarray(x, float).T).T
    keep = np.isfinite(y) & np.all(np.isfinite(x), axis=1)
    y, x, unit, time = y[keep], x[keep], unit[keep], time[keep]
    u = pd.factorize(unit)[0]
    t = pd.factorize(time)[0]
    z = _demean(np.column_stack([y, x]), [u, t])
    yd, xd = z[:, 0], z[:, 1:]
    bread = np.linalg.inv(xd.T @ xd)
    beta = bread @ xd.T @ yd
    e = yd - xd @ beta
    scores = np.stack([np.bincount(u, weights=xd[:, j] * e) for j in range(xd.shape[1])], axis=1)
    g, n = int(np.max(u)) + 1, y.size
    k = xd.shape[1] + g + int(np.max(t)) + 1 - 1
    cov = bread @ (scores.T @ scores) @ bread * g / (g - 1) * (n - 1) / (n - k)
    return Fit(beta, np.sqrt(np.diag(cov)), names or tuple(f"x{i}" for i in range(xd.shape[1])), n, int(g))


def _month(s: str | pd.Timestamp) -> pd.Timestamp:
    return pd.Timestamp(s) + pd.offsets.MonthEnd(0)


def did(
    p: pd.DataFrame,
    outcome: str,
    pre: tuple[str, str] = PRE,
    post: tuple[str, str] = POST,
    tickers: set[str] | None = None,
    groups: dict[str, set[str]] | None = None,
    trend: bool = False,
) -> Fit:
    """Difference in differences: outcome on AIM x post, company and month effects, clustered by company.

    ``groups`` splits the treated companies, giving one AIM x post coefficient per group; ``trend``
    adds an AIM-specific linear trend in months, so that the effect is a break from AIM's own trend.
    """
    d = p[p["ticker"].isin(tickers)] if tickers is not None else p
    in_pre = (d["date"] >= _month(pre[0])) & (d["date"] <= _month(pre[1]))
    in_post = (d["date"] >= _month(post[0])) & (d["date"] <= _month(post[1]))
    d = d[in_pre | in_post]
    after = (d["date"] >= _month(post[0])).to_numpy(float)
    if groups:
        names = tuple(groups)
        x = np.column_stack([after * d["ticker"].isin(groups[g]).to_numpy(float) for g in names])
        keep = (d["aim"] == 0) | d["ticker"].isin(set().union(*groups.values()))
        d, x = d[keep.to_numpy()], x[keep.to_numpy()]
    else:
        names = ("did",)
        x = (after * d["aim"].to_numpy())[:, None]
    if trend:
        months = ((d["date"].dt.year - 2014) * 12 + d["date"].dt.month - 4).to_numpy(float)
        x = np.column_stack([x, months * d["aim"].to_numpy()])
        names = (*names, "trend")
    return twoway(d[outcome].to_numpy(float), x, d["ticker"].to_numpy(), d["date"].to_numpy(), names)


def event_study(p: pd.DataFrame, outcome: str, tickers: set[str] | None = None, ref: str = "2012Q4") -> pd.DataFrame:
    """AIM-minus-Main differences by calendar quarter relative to ``ref``, with clustered 95% intervals."""
    d = p[p["ticker"].isin(tickers)] if tickers is not None else p
    q = d["date"].dt.to_period("Q").astype(str).to_numpy()
    quarters = [k for k in sorted(set(q)) if k != ref]
    x = np.column_stack([(q == k) * d["aim"].to_numpy() for k in quarters])
    f = twoway(d[outcome].to_numpy(float), x, d["ticker"].to_numpy(), d["date"].to_numpy(), tuple(quarters))
    out = pd.DataFrame({"coef": f.coef, "se": f.se}, index=pd.PeriodIndex(quarters, freq="Q"))
    out.loc[pd.Period(ref, "Q")] = (0.0, 0.0)
    return out.sort_index()


def matched_controls(p: pd.DataFrame, k: int = 2, window: tuple[str, str] = ("2012-01", "2012-12")) -> set[str]:
    """Main-market companies nearest to each AIM company in pre-period log value traded and log volatility."""
    w = p[(p["date"] >= _month(window[0])) & (p["date"] <= _month(window[1]))]
    stats = w.groupby("ticker").agg(lvalue=("lvalue", "mean"), lvol=("lvol", "mean"), aim=("aim", "first")).dropna()
    z = (stats[["lvalue", "lvol"]] - stats[["lvalue", "lvol"]].mean()) / stats[["lvalue", "lvol"]].std()
    treated, pool = z[stats["aim"] == 1], z[stats["aim"] == 0]
    chosen: set[str] = set()
    for _, row in treated.iterrows():
        dist = ((pool - row) ** 2).sum(axis=1)
        chosen |= set(dist.nsmallest(k).index)
    return chosen


def balance(p: pd.DataFrame, control: set[str], window: tuple[str, str] = ("2012-01", "2012-12")) -> pd.DataFrame:
    """Pre-period means of each outcome: AIM, matched Main and all Main."""
    w = p[(p["date"] >= _month(window[0])) & (p["date"] <= _month(window[1]))]
    per = w.groupby("ticker")[["value_gbp", "amihud", "ar", "vol", "zero"]].mean()
    aim = set(p.loc[p["aim"] == 1, "ticker"])
    rows = {
        "AIM": per.loc[per.index.isin(aim)],
        "Main, matched": per.loc[per.index.isin(control)],
        "Main, all": per.loc[~per.index.isin(aim)],
    }
    out = pd.DataFrame({k: v.median() for k, v in rows.items()}).T
    out["companies"] = [len(v) for v in rows.values()]
    return out


def normalised_path(
    p: pd.DataFrame, outcome: str, tickers: set[str], base: tuple[str, str] = ("2012-01", "2012-12")
) -> pd.Series:
    """Mean of each company's outcome less its own base-window mean, by month."""
    d = p[p["ticker"].isin(tickers)]
    b = d[(d["date"] >= _month(base[0])) & (d["date"] <= _month(base[1]))].groupby("ticker")[outcome].mean()
    return (d[outcome] - d["ticker"].map(b)).groupby(d["date"]).mean()


def pooled_spread(p: pd.DataFrame, tickers: set[str]) -> pd.Series:
    """Each month's spread for a group: the square root of the mean unclipped Abdi-Ranaldo square (ADR 0019)."""
    d = p[p["ticker"].isin(tickers)]
    return np.sqrt(d.groupby("date")["ar2"].mean().clip(lower=0))


# --- daily abnormal returns ---------------------------------------------------------------------------


def car(
    daily: pd.DataFrame,
    treated: set[str],
    control: set[str],
    date: pd.Timestamp,
    before: int = 10,
    after: int = 20,
    estimation: int = 120,
) -> pd.DataFrame:
    """Cumulative AIM-minus-Main equal-weighted return around ``date`` (day 0 = first trading day on or after it).

    The standard error of a k-day CAR is the daily standard deviation of the difference over the
    ``estimation`` days before the window, times sqrt(k).
    """
    a = daily[[c for c in daily.columns if c in treated]].mean(axis=1)
    m = daily[[c for c in daily.columns if c in control]].mean(axis=1)
    diff = (a - m).dropna()
    zero = int(np.searchsorted(diff.index, date))
    window = diff.iloc[zero - before : zero + after + 1]
    sd = diff.iloc[max(zero - before - estimation, 0) : zero - before].std()
    days = np.arange(-before, after + 1)[: len(window)]
    c = window.cumsum() - window.iloc[:before].sum()  # cumulative from day 0, zero at day -1
    se = np.where(days >= 0, sd * np.sqrt(np.maximum(days + 1, 1)), np.nan)
    return pd.DataFrame({"day": days, "car": c.to_numpy(), "se": se}, index=window.index)


def car_table(daily: pd.DataFrame, treated: set[str], control: set[str], events: dict[str, pd.Timestamp]) -> pd.DataFrame:
    rows = []
    for name, date in events.items():
        c = car(daily, treated, control, date)
        for lo, hi in ((0, 1), (0, 5), (0, 20)):
            r = c[c["day"] == hi].iloc[0]
            rows.append({"event": name, "window": f"[{lo}, {hi}]", "car": r["car"], "se": r["se"], "t": r["car"] / r["se"]})
    return pd.DataFrame(rows)


# --- synthetic control --------------------------------------------------------------------------------


def synth_weights(treated: np.ndarray, donors: np.ndarray, penalty: float = 1e4) -> np.ndarray:
    """Non-negative donor weights that sum to one and best fit ``treated`` over the rows given (least squares)."""
    a = np.vstack([donors, penalty * np.ones(donors.shape[1])])
    b = np.r_[treated, penalty]
    w, _ = nnls(a, b, maxiter=50 * donors.shape[1])
    return np.asarray(w / w.sum())


@dataclass(frozen=True)
class Synth:
    treated: pd.Series
    synthetic: pd.Series
    weights: pd.Series
    pre_rmspe: float
    post_rmspe: float

    @property
    def gap(self) -> pd.Series:
        return self.treated - self.synthetic

    @property
    def ratio(self) -> float:
        return self.post_rmspe / self.pre_rmspe


def synth(treated: pd.Series, donors: pd.DataFrame, fit_end: str, post: tuple[str, str] = POST) -> Synth:
    pre = treated.index <= _month(fit_end)
    after = (treated.index >= _month(post[0])) & (treated.index <= _month(post[1]))
    w = synth_weights(treated[pre].to_numpy(), donors[pre].to_numpy())
    s = pd.Series(donors.to_numpy() @ w, index=treated.index)
    gap = treated - s
    return Synth(
        treated,
        s,
        pd.Series(w, index=donors.columns),
        float(np.sqrt(np.mean(gap[pre] ** 2))),
        float(np.sqrt(np.mean(gap[after] ** 2))),
    )


def synth_panel(
    p: pd.DataFrame, outcome: str = "lvalue", fit: tuple[str, str] = ("2010-01", "2013-02")
) -> tuple[pd.Series, pd.DataFrame]:
    """AIM's mean outcome and every main-market company's, each less its mean over the fit window; balanced."""
    wide = p.pivot(index="date", columns="ticker", values=outcome)
    wide = wide.dropna(axis=1)
    inside = (wide.index >= _month(fit[0])) & (wide.index <= _month(fit[1]))
    wide = wide - wide[inside].mean()
    aim = set(p.loc[p["aim"] == 1, "ticker"])
    a = [c for c in wide.columns if c in aim]
    return wide[a].mean(axis=1), wide[[c for c in wide.columns if c not in aim]]


def placebos_in_space(treated: pd.Series, donors: pd.DataFrame, fit_end: str) -> pd.Series:
    """Post/pre RMSPE ratio with each donor in turn as the treated unit (the others as its donors); AIM first."""
    out = {"AIM": synth(treated, donors, fit_end).ratio}
    for c in donors.columns:
        out[c] = synth(donors[c], donors.drop(columns=c), fit_end).ratio
    return pd.Series(out)


def placebo_dates(p: pd.DataFrame, outcome: str, dates: list[pd.Timestamp], half: int = 12) -> pd.Series:
    """The DiD estimate for a fake abolition date: ``half`` months before against ``half`` months after."""
    out = {}
    for d in dates:
        m = _month(d)
        pre = ((m - pd.offsets.MonthEnd(half)).strftime("%Y-%m"), (m - pd.offsets.MonthEnd(1)).strftime("%Y-%m"))
        post = ((m + pd.offsets.MonthEnd(1)).strftime("%Y-%m"), (m + pd.offsets.MonthEnd(half)).strftime("%Y-%m"))
        out[m] = did(p, outcome, pre, post)["did"][0]
    return pd.Series(out)


# --- momentum in each market --------------------------------------------------------------------------


def momentum(raw: pd.DataFrame, group: str, share: float = 1 / 3, min_names: int = 15) -> pd.Series:
    """Equal-weighted 12-1 momentum within one market: top minus bottom ``share`` of past winners each month."""
    r = raw[raw["group"] == group].pivot(index="date", columns="ticker", values="ret")
    r = r.mask(r.abs() > 1.0)
    signal = np.log1p(r).rolling(11, min_periods=9).sum().shift(2)
    out = {}
    for t in r.index:
        s = signal.loc[t].dropna()
        nxt = r.loc[t].reindex(s.index).dropna()
        s = s.reindex(nxt.index)
        if len(s) < min_names:
            continue
        n = max(int(len(s) * share), 1)
        order = s.sort_values()
        out[t] = nxt[order.index[-n:]].mean() - nxt[order.index[:n]].mean()
    return pd.Series(out, dtype=float)


# --- simulation for the checks ------------------------------------------------------------------------


def simulate_panel(
    units: int = 200,
    months: int = 48,
    effect: float = 0.3,
    rho: float = 0.7,
    treated_share: float = 0.3,
    seed: int = 0,
    missing: float = 0.0,
) -> pd.DataFrame:
    """A panel with company and month effects, AR(1) errors within company and a planted AIM x post effect."""
    rng = np.random.default_rng(seed)
    aim = (np.arange(units) < treated_share * units).astype(float)
    alpha = rng.normal(0, 1, units) + 0.5 * aim
    gamma = np.cumsum(rng.normal(0, 0.1, months))
    e = np.zeros((units, months))
    shocks = rng.normal(0, 0.3, (units, months))
    e[:, 0] = shocks[:, 0] / np.sqrt(1 - rho**2)
    for t in range(1, months):
        e[:, t] = rho * e[:, t - 1] + shocks[:, t]
    post = (np.arange(months) >= months // 2).astype(float)
    y = alpha[:, None] + gamma[None, :] + effect * aim[:, None] * post[None, :] + e
    dates = pd.date_range("2010-01-31", periods=months, freq="ME")
    d = pd.DataFrame(
        {
            "ticker": np.repeat([f"S{i}" for i in range(units)], months),
            "date": np.tile(dates, units),
            "y": y.ravel(),
            "aim": np.repeat(aim, months),
        }
    )
    if missing:
        d = d[rng.random(len(d)) >= missing]
    return d.reset_index(drop=True)
