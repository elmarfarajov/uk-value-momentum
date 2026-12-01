"""Day 12 charts: the Brexit vote, the pandemic and the 2022 gilt crisis.

Daily returns of today's FTSE 350 operating companies (survivor sample, ADR 0022), FTSE indices and
gilt funds from Yahoo, sterling from FRED. Betas and portfolios use data before the event only.
Every number in a title or subtitle is computed.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Any

import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from .. import industry, survivorship
from .. import shocks as K
from ..data import fred, yahoo
from .anatomy import LAST_COMPLETE
from .style import PALETTE, caption, new_figure, tidy, title_block

SRC = (
    "Today's FTSE 350 operating companies (survivor sample), FTSE indices and gilt funds: Yahoo Finance. Sterling: Federal Reserve noon rate (FRED). "
    "Betas and portfolios use data before each event only."
)
FUNDS = "Investment Trust|Equity Investment|Collective|Closed"
DRAWS = 1000  # draws of the event-study simulation; the tests lower it
STEP = 5  # spacing of placebo windows in days; the tests widen it
NAMES = {
    "MOM": "Momentum",
    "REV": "Cheap minus dear (reversal)",
    "SMALL": "Less traded minus more traded",
    "GBP": "High minus low sterling beta",
}
COL = {"MOM": PALETTE["blue"], "REV": PALETTE["green"], "SMALL": PALETTE["violet"], "GBP": PALETTE["red"]}
LENGTHS = (1, 2, 5, 10, 20, 60)
SHORT = {
    "Brexit vote": "Brexit",
    "Covid crash": "Covid",
    "Vaccine news": "Vaccine",
    "Mini-budget": "Mini-budget",
    "Bank rescue": "Rescue",
}


@dataclass(frozen=True)
class Base:
    x: pd.DataFrame
    stocks: pd.DataFrame
    closes: pd.DataFrame
    gbp: pd.Series
    group: pd.Series
    by_month: dict[pd.Timestamp, pd.DataFrame]
    lists: dict[str, dict[pd.Timestamp, tuple[list[str], list[str]]]]
    factors: pd.DataFrame


@lru_cache(maxsize=1)
def _base() -> Base:
    closes = yahoo.indices()
    gbp = fred.gbpusd_daily()
    x = K.drivers(closes, gbp)
    c = yahoo.constituents()
    op = c[~c["sector"].astype(str).str.contains(FUNDS)]
    daily = yahoo.daily()
    daily = daily[[t for t in op["yahoo"] if t in daily.columns]]
    x = x.loc[daily.index[0] :]
    x = x.loc[: daily.index[-1]]
    stocks = K.align(daily, pd.DatetimeIndex(x.index))
    by_month = K.monthly_betas(stocks, x)
    ret = survivorship.clean(yahoo.prices(), LAST_COMPLETE).returns
    ret = ret[[t for t in stocks.columns if t in ret.columns]]
    log = np.log1p(ret)
    liq = yahoo.liquidity().pivot(index="date", columns="ticker", values="value_gbp").reindex(columns=ret.columns)
    sig = {
        "MOM": log.rolling(11).sum().shift(1),  # at month end t: months t-11..t-1, for month t+1
        "REV": -log.rolling(48).sum().shift(12),
        "SMALL": -np.log(liq.rolling(12, min_periods=6).median()),
        "GBP": pd.DataFrame({e: b["gbp"] for e, b in by_month.items()}).T,
    }
    lists = {}
    for k, s in sig.items():
        ls = K.members(s.loc["2013-05":])
        lists[k] = {t: v for t, v in ls.items() if t <= stocks.index[-1]}
        have = set(stocks.columns)
        lists[k] = {t: ([c0 for c0 in v[0] if c0 in have], [c0 for c0 in v[1] if c0 in have]) for t, v in lists[k].items()}
    factors = pd.DataFrame({k: K.daily_factor(stocks, v) for k, v in lists.items()})
    return Base(x, stocks, closes, gbp, industry.groups(op).reindex(stocks.columns), by_month, lists, factors)


def _last(d: dict[pd.Timestamp, Any], date: pd.Timestamp) -> Any:
    """The entry for the last month end before ``date``."""
    return d[max(t for t in d if t < date)]


@lru_cache(maxsize=1)
def _windows() -> pd.DataFrame:
    """CAR, z and empirical p of every factor, event and window length."""
    b = _base()
    rows = []
    for k in NAMES:
        pl = {n: K.placebo_cars(b.factors[k], b.x["mkt"], n, list(K.EVENTS.values()), step=STEP) for n in LENGTHS}
        for e, d in K.EVENTS.items():
            ar, sd = K.abnormal(b.factors[k], b.x["mkt"], d)
            for n in LENGTHS:
                car = float(ar.loc[0 : n - 1].sum())
                p = float((1 + (np.abs(pl[n]) >= abs(car)).sum()) / (1 + pl[n].size))
                rows.append(
                    {"factor": k, "event": e, "days": n, "car": car, "z": car / (sd * np.sqrt(n)), "p": p, "placebos": pl[n].size}
                )
    return pd.DataFrame(rows)


def _w(k: str, e: str, n: int) -> pd.Series:
    w = _windows()
    return w[(w["factor"] == k) & (w["event"] == e) & (w["days"] == n)].iloc[0]


@lru_cache(maxsize=1)
def _attribution() -> pd.DataFrame:
    b = _base()
    out = {}
    for e, d in K.EVENTS.items():
        for k in NAMES:
            out[(e, k)] = K.attribution(b.stocks.loc[d], _last(b.lists[k], d), _last(b.by_month, d), b.x.loc[d])
    return pd.DataFrame(out).T


@lru_cache(maxsize=1)
def _slopes() -> pd.DataFrame:
    b = _base()
    return K.slopes(b.stocks, b.by_month, b.x)


@lru_cache(maxsize=1)
def _sim() -> tuple[pd.DataFrame, pd.DataFrame]:
    b = _base()
    eff = (0.0, 0.0025, 0.005, 0.01, 0.015, 0.02)
    pools = [list(g.index) for _, g in b.group.groupby(b.group)]
    return K.size_power(b.stocks, b.x["mkt"], eff, draws=DRAWS), K.size_power(
        b.stocks, b.x["mkt"], eff, n=15, draws=DRAWS, seed=1, pools=pools
    )


# --- charts -------------------------------------------------------------------------------------------


def two_days() -> Figure:
    b = _base()
    idx = b.closes.pct_change(fill_method=None)
    d1, d2 = K.EVENTS["Brexit vote"], K.EVENTS["Mini-budget"]
    g = b.gbp.pct_change()
    fig = new_figure(14.5, 6.4)
    title_block(
        fig,
        f"Brexit hit domestic shares ({idx.loc[d1, '^FTMC']:+.1%} FTSE 250, {idx.loc[d1, '^FTSE']:+.1%} FTSE 100); the mini-budget hit gilts and spared neither index",
        f"Level from the close before the event = 100. Brexit day: sterling {g[d1]:+.1%}, long gilts {idx.loc[d1, 'GLTL.L']:+.1%}. Mini-budget day: sterling {g[d2]:+.1%}, long gilts "
        f"{idx.loc[d2, 'GLTL.L']:+.1%}, FTSE 250 {idx.loc[d2, '^FTMC']:+.1%}, FTSE 100 {idx.loc[d2, '^FTSE']:+.1%}. In 2016 gilts rose as shares fell; in 2022 they fell with them, and further.",
    )
    show = {
        "FTSE 100": ("^FTSE", PALETTE["blue"]),
        "FTSE 250": ("^FTMC", PALETTE["violet"]),
        "Long gilts": ("GLTL.L", PALETTE["green"]),
    }
    for i, (d, lab) in enumerate(((d1, "Brexit vote, 24 June 2016"), (d2, "Mini-budget, 23 September 2022"))):
        ax = fig.add_axes((0.05 + 0.49 * i, 0.13, 0.44, 0.56))
        for n, (col, c) in show.items():
            s = b.closes[col].dropna()
            z = int(np.searchsorted(s.index, d))
            w = 100 * s.iloc[z - 11 : z + 61] / s.iloc[z - 1]
            ax.plot(np.arange(-11, len(w) - 11), w, color=c, lw=1.8, label=n)
        z = int(np.searchsorted(b.gbp.index, d))
        w = 100 * b.gbp.iloc[z - 11 : z + 61] / b.gbp.iloc[z - 1]
        ax.plot(np.arange(-11, len(w) - 11), w, color=PALETTE["slate"], lw=1.4, ls="--", label="Sterling (USD)")
        ax.axvline(0, color=PALETTE["muted"], ls="--", lw=0.8)
        ax.axhline(100, color=PALETTE["ink"], lw=0.6)
        tidy(ax, title=lab, xlabel="trading days from the event")
        if i == 0:
            ax.legend(loc="lower right")
    caption(fig, SRC)
    return fig


def sectors() -> Figure:
    b = _base()
    g = b.group[b.group.map(b.group.value_counts()) >= 5]
    m = pd.DataFrame({e: b.stocks.loc[d, g.index].groupby(g).mean() for e, d in K.EVENTS.items()})
    m = m.sort_values("Brexit vote")
    c = m.corr()
    fig = new_figure(14.5, 6.6)
    title_block(
        fig,
        f"Brexit day: {m.index[0].lower()} {m.iloc[0, 0]:+.1%}, {m.index[-1].lower()} {m.iloc[-1, 0]:+.1%}; each shock has its own sector map",
        f"Equal-weighted return of each industry (five or more companies) on the event day. Correlation of the industry returns with Brexit's: Covid crash {c.loc['Brexit vote', 'Covid crash']:+.2f}, "
        f"vaccine news {c.loc['Brexit vote', 'Vaccine news']:+.2f}, mini-budget {c.loc['Brexit vote', 'Mini-budget']:+.2f}, Bank rescue {c.loc['Brexit vote', 'Bank rescue']:+.2f}.",
    )
    ax = fig.add_axes((0.18, 0.12, 0.78, 0.62))
    v = 100 * m.to_numpy()
    top = float(np.nanmax(np.abs(v)))
    ax.imshow(v, aspect="auto", cmap="RdBu", vmin=-top, vmax=top)
    ax.grid(False)
    for i in range(v.shape[0]):
        for j in range(v.shape[1]):
            ax.text(
                j,
                i,
                f"{v[i, j]:+.1f}",
                ha="center",
                va="center",
                fontsize=9,
                color="white" if abs(v[i, j]) > 0.6 * top else PALETTE["ink"],
            )
    ax.set_xticks(range(v.shape[1]), [f"{e}\n{K.EVENTS[e]:%d %b %Y}" for e in m.columns])
    ax.set_yticks(range(v.shape[0]), list(m.index))
    tidy(ax, title="Industry return on the day (%)")
    caption(fig, SRC)
    return fig


def factor_paths() -> Figure:
    b = _base()
    fig = new_figure(14.5, 6.2)
    v, mb, br = (_w("MOM", e, 1) for e in ("Vaccine news", "Mini-budget", "Brexit vote"))
    title_block(
        fig,
        f"Momentum's abnormal return was {br['car']:+.1%} on Brexit day, {v['car']:+.1%} on the vaccine news and {mb['car']:+.1%} on the mini-budget",
        f"Cumulative market-model abnormal returns of daily long/short factors (quintiles formed at the previous month end), zero at day -1. Cheap minus dear over 20 days: Brexit "
        f"{_w('REV', 'Brexit vote', 20)['car']:+.1%}, vaccine {_w('REV', 'Vaccine news', 20)['car']:+.1%}, mini-budget {_w('REV', 'Mini-budget', 20)['car']:+.1%}. Empirical p-values are in the comparison chart.",
    )
    for i, e in enumerate(("Brexit vote", "Vaccine news", "Mini-budget")):
        ax = fig.add_axes((0.05 + 0.325 * i, 0.13, 0.28, 0.56))
        for k in NAMES:
            ar, _ = K.abnormal(b.factors[k], b.x["mkt"], K.EVENTS[e])
            cum = ar.cumsum() - ar.loc[:-1].sum()
            ax.plot(cum.index, 100 * cum, color=COL[k], lw=1.8, label=NAMES[k])
        ax.axvline(0, color=PALETTE["muted"], ls="--", lw=0.8)
        ax.axhline(0, color=PALETTE["ink"], lw=0.6)
        tidy(ax, title=f"{e}, {K.EVENTS[e]:%d %b %Y}", xlabel="trading days", ylabel="CAR (%)" if i == 0 else None)
        if i == 0:
            ax.legend(loc="lower left", fontsize=8)
    caption(fig, SRC)
    return fig


def rolling_beta() -> Figure:
    b = _base()
    f = b.factors.copy()
    idx = b.closes[["^FTSE", "^FTMC"]].reindex(b.x.index).pct_change(fill_method=None)
    f["F250"] = idx["^FTMC"] - idx["^FTSE"]
    out = {}
    for k in ("MOM", "REV", "F250"):
        d = pd.concat([f[k].rename("y"), b.x[["mkt", "gbp"]]], axis=1).dropna()
        at = d.index.searchsorted(list(K.EVENTS.values()))
        d = d.drop(d.index[sorted({int(i) + j for i in at for j in (0, 1)})])  # an event day would set the beta for a year
        # two-regressor rolling OLS from rolling covariances
        w = 250
        cov = {
            (p, q): d[p].rolling(w).cov(d[q])
            for p, q in (("y", "mkt"), ("y", "gbp"), ("mkt", "gbp"), ("mkt", "mkt"), ("gbp", "gbp"))
        }
        det = cov["mkt", "mkt"] * cov["gbp", "gbp"] - cov["mkt", "gbp"] ** 2
        out[k] = (cov["y", "gbp"] * cov["mkt", "mkt"] - cov["y", "mkt"] * cov["mkt", "gbp"]) / det
    r = pd.DataFrame(out)
    pre = r.loc[: K.EVENTS["Brexit vote"]].iloc[-2]
    later = r.loc["2017-07":"2019-12"].mean()
    end = r.dropna().iloc[-1]
    fig = new_figure(14.5, 6.2)
    title_block(
        fig,
        f"The FTSE 250's sterling beta against the FTSE 100 was {pre['F250']:.2f} on the eve of the vote, {later['F250']:.2f} in 2017-19 and is {end['F250']:.2f} now",
        f"Sterling beta over 250 days, controlling for the All-Share, each event day and the day after left out: FTSE 250 minus FTSE 100, momentum and cheap minus dear. Momentum's ranges from {r['MOM'].min():+.2f} to {r['MOM'].max():+.2f}; "
        f"it was {pre['MOM']:+.2f} on the eve of the vote.",
    )
    ax = fig.add_axes((0.06, 0.13, 0.92, 0.58))
    for k, lab, c in (
        ("F250", "FTSE 250 minus FTSE 100", PALETTE["violet"]),
        ("MOM", "Momentum", PALETTE["blue"]),
        ("REV", "Cheap minus dear", PALETTE["green"]),
    ):
        ax.plot(r.index, r[k], color=c, lw=1.6, label=lab)
    for e, d in K.EVENTS.items():
        if e != "Bank rescue":
            ax.axvline(d, color=PALETTE["muted"], ls="--", lw=0.8)
            ax.text(d, 0.98, " " + SHORT[e], transform=ax.get_xaxis_transform(), va="top", fontsize=8, color=PALETTE["muted"])
    ax.axhline(0, color=PALETTE["ink"], lw=0.6)
    ax.legend(loc="lower left")
    tidy(ax, title="Rolling sterling beta (250 days)")
    caption(fig, SRC)
    return fig


@lru_cache(maxsize=1)
def _brexit() -> dict:
    """Brexit-day returns with sterling betas from before the vote and, in hindsight, from the year after it."""
    b = _base()
    d = K.EVENTS["Brexit vote"]
    end = pd.Timestamp("2017-08-31")
    if b.x.loc[:end].tail(250).index[0] <= d + pd.Timedelta(days=7):
        raise ValueError("the hindsight window must start after the vote")
    f = pd.DataFrame(
        {
            "r": b.stocks.loc[d],
            "pre": _last(b.by_month, d)["gbp"],
            "post": K.betas(b.stocks, b.x, end)["gbp"],
            "g": b.group.reindex(b.stocks.columns),
        }
    ).dropna(subset=["r", "pre", "post"])
    out: dict = {"frame": f, "both": float(f["pre"].corr(f["post"]))}
    for c in ("pre", "post"):
        out[c + "_slope"], out[c], _ = K.cross_section(f["r"], f[c])
    return out


def brexit_cross_section() -> Figure:
    b = _base()
    v = _brexit()
    f = v["frame"]
    fx = float(b.x.loc[K.EVENTS["Brexit vote"], "gbp"])
    by = f.groupby("g")[["pre", "r"]].mean()
    fig = new_figure(14.5, 6.4)
    title_block(
        fig,
        f"Sterling betas from before the vote did not rank Brexit-day returns (correlation {v['pre']:+.2f}); betas from the year after did ({v['post']:+.2f})",
        f"{len(f)} companies. Beta on sterling over 250 days, controlling for the market and gilts: to 31 May 2016, and in hindsight to 31 August 2017. Slopes {v['pre_slope']:+.3f} and {v['post_slope']:+.3f}; "
        f"sterling moved {fx:+.3f}. Basic materials had a pre-vote beta of {by.loc['Basic Materials', 'pre']:+.2f}, which predicted a loss; they returned {by.loc['Basic Materials', 'r']:+.1%} on the day.",
    )
    mat = f["g"] == "Basic Materials"
    for i, (c, lab) in enumerate((("pre", "Beta before the vote"), ("post", "Beta in the year after (hindsight)"))):
        ax = fig.add_axes((0.05 + 0.33 * i, 0.13, 0.28, 0.56))
        ax.scatter(f.loc[~mat, c], 100 * f.loc[~mat, "r"], s=14, color=PALETTE["slate"], alpha=0.6, label="other industries")
        ax.scatter(f.loc[mat, c], 100 * f.loc[mat, "r"], s=22, color=PALETTE["blue"], label="basic materials")
        k, m0 = np.polyfit(f[c], f["r"], 1)
        xs = np.array([f[c].min(), f[c].max()])
        ax.plot(xs, 100 * (k * xs + m0), color=PALETTE["ink"], lw=1.4)
        tidy(ax, title=lab, xlabel="sterling beta", ylabel="Brexit-day return (%)" if i == 0 else None)
        if i == 0:
            ax.legend(loc="lower right", fontsize=8)
    ax = fig.add_axes((0.71, 0.13, 0.27, 0.56))
    for j, (c, col) in enumerate((("pre", PALETTE["slate"]), ("post", PALETTE["blue"]))):
        q = f["r"].groupby(pd.qcut(f[c].rank(method="first"), 5, labels=False)).mean()
        ax.bar(
            np.arange(1, 6) + 0.4 * j - 0.2, 100 * q, width=0.38, color=col, label="before" if c == "pre" else "after (hindsight)"
        )
    ax.legend(fontsize=8, loc="lower left")
    tidy(ax, title="Mean return by quintile of beta (%)", xlabel="1 = lowest beta")
    caption(
        fig,
        SRC.replace(
            "Betas and portfolios use data before each event only.",
            "The hindsight betas are shown for comparison and used nowhere else.",
        ),
    )
    return fig


def slopes_all_days() -> Figure:
    b = _base()
    s = _slopes()
    fig = new_figure(14.5, 6.2)
    rg, rl = (np.corrcoef(s[c], b.x[c].loc[s.index])[0, 1] for c in ("gbp", "gilt"))
    slope_g = float(np.polyfit(b.x["gbp"].loc[s.index], s["gbp"], 1)[0])
    slope_l = float(np.polyfit(b.x["gilt"].loc[s.index], s["gilt"], 1)[0])
    d = K.EVENTS["Brexit vote"]
    title_block(
        fig,
        f"On the average day {slope_g:.0%} of a sterling move and {slope_l:.0%} of a gilt move reach shares through their betas; on Brexit day {s.loc[d, 'gbp'] / b.x.loc[d, 'gbp']:.0%}",
        f"Each dot is a day ({len(s):,} days): the cross-sectional slope of returns on last month end's betas, against the driver's own return. Correlation {rg:.2f} for sterling, {rl:.2f} for gilts. "
        f"With exact betas every dot would lie on the 45-degree line. Brexit day: slope {s.loc[d, 'gbp']:+.3f} for a sterling move of {b.x.loc[d, 'gbp']:+.3f}.",
    )
    for i, (c, lab) in enumerate((("gbp", "Sterling"), ("gilt", "Gilts"))):
        ax = fig.add_axes((0.06 + 0.49 * i, 0.13, 0.42, 0.58))
        x = b.x[c].loc[s.index]
        ax.scatter(100 * x, 100 * s[c], s=6, color=PALETTE["slate"], alpha=0.35)
        for e, dt in K.EVENTS.items():
            ax.scatter(100 * x[dt], 100 * s.loc[dt, c], s=40, color=PALETTE["blue"], zorder=5)
            ax.annotate(
                SHORT[e],
                (100 * x[dt], 100 * s.loc[dt, c]),
                textcoords="offset points",
                xytext=(5, 4),
                fontsize=8,
                color=PALETTE["blue"],
            )
        lim = 1.05 * 100 * float(x.abs().max())
        ax.plot([-lim, lim], [-lim, lim], color=PALETTE["muted"], ls="--", lw=0.8)
        ax.axhline(0, color=PALETTE["ink"], lw=0.6)
        tidy(
            ax,
            title=f"{lab}: cross-sectional slope and move",
            xlabel=f"{lab.lower()} return (%)",
            ylabel="slope (%)" if i == 0 else None,
        )
    caption(fig, SRC)
    return fig


def gilt_crisis() -> Figure:
    b = _base()
    c = b.closes.loc["2022-09-01":"2022-11-30"]
    base = b.closes.loc[:"2022-09-21"].iloc[-1]
    lv = 100 * c / base
    trough = lv.loc[:"2022-09-27"].iloc[-1]
    gb = 100 * b.gbp.loc["2022-09-01":"2022-11-30"] / b.gbp.loc[:"2022-09-21"].iloc[-1]
    s = _slopes()
    days = [pd.Timestamp(x) for x in ("2022-09-23", "2022-09-26", "2022-09-27", "2022-09-28")]
    cw = s["gilt"].loc["2022-09-22":"2022-10-17"]
    cc = float(np.corrcoef(cw, b.x["gilt"].loc[cw.index])[0, 1])
    ca = float(np.corrcoef(s["gilt"], b.x["gilt"].loc[s.index])[0, 1])
    fig = new_figure(14.5, 6.4)
    title_block(
        fig,
        f"In four sessions long gilts lost {1 - trough['GLTL.L'] / 100:.0%} and index-linked gilts {1 - trough['INXG.L'] / 100:.0%}; the FTSE 250 lost {1 - trough['^FTMC'] / 100:.0%} and the FTSE 100 {1 - trough['^FTSE'] / 100:.0%}",
        "Left: level from the close of 21 September 2022 = 100. Right: each day's cross-sectional slope of share returns on their gilt betas, and the gilt return itself. Slopes: "
        + ", ".join(f"{d:%d %b} {100 * s.loc[d, 'gilt']:+.2f}% (gilts {100 * b.x.loc[d, 'gilt']:+.1f}%)" for d in days)
        + f". From 22 September to 17 October the two correlate {cc:+.2f}, against {ca:+.2f} on all days.",
    )
    ax = fig.add_axes((0.05, 0.13, 0.52, 0.54))
    for k, col in (
        ("^FTSE", PALETTE["blue"]),
        ("^FTMC", PALETTE["violet"]),
        ("GLTL.L", PALETTE["green"]),
        ("INXG.L", PALETTE["red"]),
    ):
        ax.plot(lv.index, lv[k], color=col, lw=1.8, label=yahoo.INDICES[k])
    ax.plot(gb.index, gb, color=PALETTE["slate"], ls="--", lw=1.4, label="Sterling (USD)")
    for d in ("2022-09-23", "2022-09-28", "2022-10-17"):
        ax.axvline(pd.Timestamp(d), color=PALETTE["muted"], ls="--", lw=0.8)
    ax.legend(loc="lower right", fontsize=8)
    ax.tick_params(axis="x", labelsize=8)
    tidy(ax, title="Mini-budget, Bank rescue (28 Sep), reversal (17 Oct)")
    ax2 = fig.add_axes((0.64, 0.13, 0.34, 0.54))
    w = s["gilt"].loc["2022-09-12":"2022-10-28"]
    xg = b.x["gilt"].loc[w.index]
    pos = np.arange(len(w))
    ax2.bar(pos, 100 * xg, color=PALETTE["green"], alpha=0.45, label="gilt return")
    ax2.plot(pos, 100 * w, "o-", ms=3.5, color=PALETTE["blue"], label="slope on gilt betas")
    ax2.axhline(0, color=PALETTE["ink"], lw=0.6)
    ax2.set_xticks(pos[::7], [f"{d:%d %b}" for d in w.index[::7]])
    ax2.legend(loc="upper left", fontsize=8)
    tidy(ax2, title="Shares' response to gilts (%)")
    caption(fig, SRC)
    return fig


def comparison() -> Figure:
    w = _windows()
    fig = new_figure(14.5, 6.6)
    one = w[w["days"] == 1]
    twenty = w[w["days"] == 20]
    sig1, sig20 = int((one["p"] < 0.05).sum()), int((twenty["p"] < 0.05).sum())
    big = one.loc[one["car"].abs().idxmax()]
    naive = int((one["z"].abs() > 1.96).sum())
    title_block(
        fig,
        f"{sig1} of {len(one)} one-day factor moves and {sig20} of {len(twenty)} twenty-day moves lie outside 95% of ordinary windows",
        f"Market-model abnormal returns; shading is the z against the estimation window and p is the empirical share of {int(one['placebos'].iloc[0])} placebo windows at least as large. "
        f"The largest one-day move is {NAMES[big['factor']].lower()} on the {big['event'].lower()} ({big['car']:+.1%}). Normal z-tests would call {naive} of {len(one)} one-day moves significant.",
    )
    for i, (n, lab) in enumerate(((1, "Event day"), (20, "Twenty days"))):
        ax = fig.add_axes((0.16 + 0.43 * i, 0.14, 0.38, 0.56))
        t = w[w["days"] == n]
        z = t.pivot(index="factor", columns="event", values="z").loc[list(NAMES), list(K.EVENTS)]
        car = t.pivot(index="factor", columns="event", values="car").loc[z.index, z.columns]
        p = t.pivot(index="factor", columns="event", values="p").loc[z.index, z.columns]
        ax.imshow(z.to_numpy(), aspect="auto", cmap="RdBu", vmin=-6, vmax=6)
        ax.grid(False)
        for a in range(z.shape[0]):
            for c in range(z.shape[1]):
                ax.text(
                    c,
                    a,
                    f"{100 * car.iloc[a, c]:+.1f}%\np = {p.iloc[a, c]:.3f}",
                    ha="center",
                    va="center",
                    fontsize=8.5,
                    color="white" if abs(z.iloc[a, c]) > 4 else PALETTE["ink"],
                )
        ax.set_xticks(range(z.shape[1]), [SHORT[e] for e in z.columns], fontsize=8.5)
        ax.set_yticks(
            range(z.shape[0]),
            [NAMES[k].replace(" minus ", "\nminus ") for k in z.index] if i == 0 else [""] * z.shape[0],
            fontsize=8.5,
        )
        tidy(ax, title=lab)
    caption(fig, SRC)
    return fig


def wrong_side() -> Figure:
    a = _attribution()
    b = _base()
    mom = a.xs("MOM", level=1)
    gbp_gap = {}
    for e, d in K.EVENTS.items():
        long, short = _last(b.lists["MOM"], d)
        be = _last(b.by_month, d)
        gbp_gap[e] = be.reindex(long).mean() - be.reindex(short).mean()
    gap = pd.DataFrame(gbp_gap).T
    share = float((a["rest"].abs() / (a[["mkt", "gbp", "gilt", "rest"]].abs().sum(axis=1))).mean())
    fig = new_figure(14.5, 6.4)
    title_block(
        fig,
        f"Winners minus losers: sterling-beta gap {gap.loc['Brexit vote', 'gbp']:+.2f} before Brexit, gilt-beta gap {gap.loc['Mini-budget', 'gilt']:+.2f} before the mini-budget",
        f"Momentum's event-day return split into its pre-event betas times the day's market, sterling and gilt returns, and the rest. Brexit: total {mom.loc['Brexit vote', 'total']:+.1%}, sterling "
        f"{mom.loc['Brexit vote', 'gbp']:+.1%}. Vaccine news: total {mom.loc['Vaccine news', 'total']:+.1%}, rest {mom.loc['Vaccine news', 'rest']:+.1%}. "
        f"Across the four factors and five events the rest is {share:.0%} of the gross parts on average: the split is accounting, since the sterling betas did not rank Brexit-day returns.",
    )
    cols = {"mkt": PALETTE["slate"], "gbp": PALETTE["blue"], "gilt": PALETTE["green"], "rest": PALETTE["violet"]}
    labs = {"mkt": "market beta", "gbp": "sterling beta", "gilt": "gilt beta", "rest": "rest"}
    for i, k in enumerate(("MOM", "REV")):
        ax = fig.add_axes((0.05 + 0.33 * i, 0.13, 0.28, 0.54))
        t = a.xs(k, level=1).loc[list(K.EVENTS)]
        pos, neg = np.zeros(len(t)), np.zeros(len(t))
        for c in cols:
            v = 100 * t[c].to_numpy()
            bottom = np.where(v >= 0, pos, neg)
            ax.bar(range(len(t)), v, bottom=bottom, color=cols[c], label=labs[c], width=0.65)
            pos, neg = pos + np.where(v >= 0, v, 0), neg + np.where(v < 0, v, 0)
        ax.plot(range(len(t)), 100 * t["total"], "D", color=PALETTE["ink"], ms=6, label="total")
        ax.axhline(0, color=PALETTE["ink"], lw=0.6)
        ax.set_xticks(range(len(t)), [SHORT[e] for e in t.index], fontsize=8)
        tidy(ax, title=f"{NAMES[k]}: event-day return (%)")
        if i == 0:
            ax.legend(loc="lower left", fontsize=8)
    ax = fig.add_axes((0.71, 0.13, 0.27, 0.54))
    y = np.arange(len(gap))
    ax.barh(y + 0.2, gap["gbp"], height=0.36, color=PALETTE["blue"], label="sterling beta")
    ax.barh(y - 0.2, gap["gilt"], height=0.36, color=PALETTE["green"], label="gilt beta")
    ax.axvline(0, color=PALETTE["ink"], lw=0.6)
    ax.set_yticks(y, [SHORT[e] for e in gap.index], fontsize=8)
    ax.legend(fontsize=8)
    tidy(ax, title="Winners minus losers before each event")
    caption(fig, SRC)
    return fig


@lru_cache(maxsize=1)
def _retained() -> pd.DataFrame:
    b = _base()
    rows = []
    for k in ("MOM", "REV"):
        for side, lab in ((0, "long"), (1, "short")):
            for h in (1, 3, 6, 12):
                r = K.retained(b.lists[k], h, side)
                for e in ("Brexit vote", "Covid crash", "Vaccine news", "Mini-budget"):
                    t = max(x for x in r.index if x < K.EVENTS[e])
                    rows.append(
                        {
                            "factor": k,
                            "side": lab,
                            "months": h,
                            "event": e,
                            "kept": r[t],
                            "typical": r.median(),
                            "rank": float((r <= r[t]).mean()),
                        }
                    )
    return pd.DataFrame(rows)


def composition() -> Figure:
    t = _retained()
    fig = new_figure(14.5, 6.2)
    m = t[(t["factor"] == "MOM") & (t["months"] == 6)].set_index(["event", "side"])
    title_block(
        fig,
        f"Six months on, {m.loc[('Covid crash', 'long'), 'kept']:.0%} of pre-Covid winners and {m.loc[('Brexit vote', 'long'), 'kept']:.0%} of pre-Brexit winners were still winners; the usual share is {m.loc[('Covid crash', 'long'), 'typical']:.0%}",
        f"Share of momentum's winner and loser quintiles at the last month end before each event still on the list later; dashed: the median month. Pre-vaccine winners kept "
        f"{m.loc[('Vaccine news', 'long'), 'kept']:.0%} after six months, a share at or below {m.loc[('Vaccine news', 'long'), 'rank']:.0%} of all months' shares; pre-mini-budget winners {m.loc[('Mini-budget', 'long'), 'kept']:.0%}.",
    )
    cols = dict(
        zip(
            ("Brexit vote", "Covid crash", "Vaccine news", "Mini-budget"),
            (PALETTE["blue"], PALETTE["violet"], PALETTE["green"], PALETTE["red"]),
            strict=True,
        )
    )
    for i, side in enumerate(("long", "short")):
        ax = fig.add_axes((0.06 + 0.49 * i, 0.13, 0.42, 0.56))
        s = t[(t["factor"] == "MOM") & (t["side"] == side)]
        for e, c in cols.items():
            v = s[s["event"] == e]
            ax.plot(v["months"], 100 * v["kept"], "o-", color=c, label=e)
        ty = s[s["event"] == "Brexit vote"]
        ax.plot(ty["months"], 100 * ty["typical"], "--", color=PALETTE["ink"], label="median month")
        ax.set_xticks([1, 3, 6, 12])
        tidy(ax, title="Winners still winners (%)" if side == "long" else "Losers still losers (%)", xlabel="months after")
        if i == 0:
            ax.legend()
    caption(fig, SRC)
    return fig


def window_sensitivity() -> Figure:
    w = _windows()
    mom = w[w["factor"] == "MOM"].pivot(index="event", columns="days", values="car").loc[list(K.EVENTS)]
    flips = int(((np.sign(mom).max(axis=1) - np.sign(mom).min(axis=1)) > 0).sum())
    gb = w[(w["factor"] == "GBP") & (w["event"] == "Brexit vote")].set_index("days")["car"]
    fig = new_figure(14.5, 6.2)
    title_block(
        fig,
        f"The window decides the story: momentum's abnormal return changes sign across windows in {flips} of {len(mom)} events",
        f"Abnormal return over event days 0 to k-1 for k from 1 to 60. The sterling factor lost {-gb[1]:.1%} on Brexit day and {-gb[2]:.1%} over two days; by day 60 it stood at {gb[60]:+.1%}.",
    )
    for i, k in enumerate(("MOM", "REV", "GBP")):
        ax = fig.add_axes((0.05 + 0.325 * i, 0.13, 0.28, 0.58))
        t = w[w["factor"] == k].pivot(index="days", columns="event", values="car")[list(K.EVENTS)]
        for e, c in zip(
            K.EVENTS, (PALETTE["blue"], PALETTE["violet"], PALETTE["green"], PALETTE["red"], PALETTE["slate"]), strict=True
        ):
            ax.plot(range(len(t)), 100 * t[e], "o-", ms=4, color=c, label=SHORT[e])
        ax.axhline(0, color=PALETTE["ink"], lw=0.6)
        ax.set_xticks(range(len(t)), [str(n) for n in t.index])
        tidy(ax, title=NAMES[k], xlabel="window length (days)", ylabel="CAR (%)" if i == 0 else None)
        if i == 0:
            ax.legend(fontsize=8)
    caption(fig, SRC)
    return fig


def event_tests() -> Figure:
    rand, ind = _sim()
    fig = new_figure(14.5, 6.2)
    title_block(
        fig,
        f"When one industry shares an event day, the 5% cross-sectional test rejects a true null {ind.loc[0.0, 'cross-section']:.0%} of the time, the portfolio test {ind.loc[0.0, 'portfolio']:.0%}",
        f"{DRAWS:,} draws of real companies and real days with a planted abnormal return (Brown and Warner 1985). Random companies: cross-section {rand.loc[0.0, 'cross-section']:.0%}, portfolio "
        f"{rand.loc[0.0, 'portfolio']:.0%}, each company on its own day {rand.loc[0.0, 'separate days']:.0%}. The dashed line is the nominal 5%. A test that over-rejects cannot be read as power.",
    )
    cols = {"cross-section": PALETTE["violet"], "portfolio": PALETTE["blue"], "separate days": PALETTE["slate"]}
    for i, (t, lab) in enumerate(((rand, "40 random companies"), (ind, "Up to 15 companies of one industry"))):
        ax = fig.add_axes((0.06 + 0.49 * i, 0.13, 0.42, 0.58))
        for c, col in cols.items():
            ax.plot(100 * t.index, 100 * t[c], "o-", color=col, label=c)
        ax.axhline(5, color=PALETTE["muted"], ls="--", lw=0.8)
        tidy(ax, title=lab, xlabel="planted abnormal return (%)", ylabel="rejections (%)" if i == 0 else None)
        if i == 0:
            ax.legend()
    caption(fig, SRC)
    return fig


# --- tables for the note --------------------------------------------------------------------------


def tables() -> dict[str, pd.DataFrame]:
    b = _base()
    r = b.closes.pct_change(fill_method=None)
    g = b.gbp.pct_change()
    out = {"days": pd.DataFrame({e: pd.concat([r.loc[d], pd.Series({"GBP": g[d]})]) for e, d in K.EVENTS.items()}).T}
    w = _windows()
    out["windows"] = w.pivot_table(index=["factor", "event"], columns="days", values="car")
    out["p"] = w.pivot_table(index=["factor", "event"], columns="days", values="p")
    out["z"] = w.pivot_table(index=["factor", "event"], columns="days", values="z")
    out["attribution"] = _attribution()
    v = _brexit()
    out["brexit"] = pd.Series({k: v[k] for k in v if k != "frame"}).to_frame("value")
    out["brexit_ind"] = v["frame"].groupby("g")[["pre", "post", "r"]].mean().assign(n=v["frame"].groupby("g").size())
    cs = []
    for e, d in K.EVENTS.items():
        be = _last(b.by_month, d)
        for c in ("gbp", "gilt"):
            s, corr, n = K.cross_section(b.stocks.loc[d], be[c])
            cs.append(
                {"event": e, "beta": c, "slope": s, "corr": corr, "n": n, "driver": b.x.loc[d, c], "joint": _slopes().loc[d, c]}
            )
    out["cross"] = pd.DataFrame(cs)
    out["retained"] = _retained()
    rand, ind = _sim()
    out["size_random"], out["size_industry"] = rand, ind
    g5 = b.group[b.group.map(b.group.value_counts()) >= 5]
    out["sectors"] = pd.DataFrame({e: b.stocks.loc[d, g5.index].groupby(g5).mean() for e, d in K.EVENTS.items()})
    out["sample"] = pd.DataFrame(
        {e: {"returns": b.stocks.loc[d].notna().sum(), "betas": len(_last(b.by_month, d))} for e, d in K.EVENTS.items()}
    ).T
    return out
