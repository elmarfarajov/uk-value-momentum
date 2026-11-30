"""Day 11 charts: short sellers and the UK cross-section.

Public short positions from the FCA's disclosures (0.5% of shares or more, November 2012 to July
2026), matched by name to today's FTSE 350 operating companies (survivor sample, ADR 0021), with
Yahoo month-end and daily returns. Every number in a title or subtitle is computed.
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from .. import industry, survivorship
from .. import shorts as S
from ..data import fca, yahoo
from .anatomy import LAST_COMPLETE
from .style import PALETTE, caption, new_figure, tidy, title_block

SRC = (
    "FCA short-position disclosures (0.5% of shares or more), matched by name to today's FTSE 350 operating companies (survivor sample); "
    "Yahoo Finance prices. Short interest is the sum of public positions, a lower bound."
)
FUNDS = "Investment Trust|Equity Investment|Collective|Closed"
MONTHS = pd.date_range("2012-11-30", "2026-06-30", freq="ME")
DRAWS = 500  # placebo shuffles; the tests lower it
COL = {"none": PALETTE["slate"], "0.5-2%": PALETTE["teal"], "2-5%": PALETTE["blue"], "over 5%": PALETTE["violet"]}


@lru_cache(maxsize=1)
def _base() -> dict[str, object]:
    raw = fca.load()
    d, info = fca.clean(raw)
    sp = fca.spells(d)
    c = yahoo.constituents()
    op = c[~c["sector"].astype(str).str.contains(FUNDS)]
    isin = fca.match(op, d)
    ret = survivorship.clean(yahoo.prices(), LAST_COMPLETE).returns
    ret = ret[[t for t in op["yahoo"] if t in ret.columns]]
    keyed = pd.Series({t: isin.get(t, f"none:{t}") for t in ret.columns})
    m = S.monthly(sp, keyed, MONTHS)
    log = np.log1p(ret)
    sig = {
        "mom": log.rolling(11).sum().shift(1),  # months t-11..t-1 at month end t: the 12-1 signal for month t+1
        "ltr": -log.rolling(48).sum().shift(12),  # long-term reversal, the value stand-in (ADR 0015)
    }
    try:
        liq = yahoo.liquidity()
        v = liq.pivot(index="date", columns="ticker", values="value_gbp").reindex(columns=ret.columns)
        sig["size"] = np.log(v.rolling(12, min_periods=6).median())
    except FileNotFoundError:  # pragma: no cover - fetched with the prices
        pass
    r = ret.loc["2012-12":"2026-07"]
    return {
        "d": d,
        "info": info,
        "sp": sp,
        "isin": isin,
        "op": op,
        "ret": ret,
        "r": r,
        "mkt": r.mean(axis=1),
        **m,
        **sig,
        "matched_isins": set(isin.to_numpy()),
    }


def _df(k: str) -> pd.DataFrame:
    return _base()[k]  # type: ignore[return-value]


@lru_cache(maxsize=1)
def _groups() -> pd.DataFrame:
    return S.group_returns(_df("r"), S.bins(_df("si")))


@lru_cache(maxsize=1)
def _shorted() -> pd.DataFrame:
    return S.group_returns(_df("r"), (_df("si") > 0).astype(float), ("none", "shorted"))


@lru_cache(maxsize=1)
def _events() -> tuple[pd.DataFrame, pd.DataFrame]:
    d = _df("d")
    isin: pd.Series = _base()["isin"]
    back = pd.Series(isin.index, index=isin.to_numpy())
    ev = fca.events(d)
    ev = ev[ev["isin"].isin(back.index)].copy()
    ev["ticker"] = ev["isin"].map(back)
    # was another holder's public position open in the company on the day? (first short seller in or not)
    sp = _df("sp")
    others = []
    for isn, dt, h in zip(ev["isin"], ev["date"], ev["holder"], strict=True):
        s = sp[(sp["isin"] == isn) & (sp["holder"] != h)]
        others.append(bool(((s["start"] < dt) & (s["end"].fillna(pd.Timestamp.max) > dt)).any()))
    ev["others"] = others
    daily = yahoo.daily().loc[:"2026-07-31"]
    daily = daily[[t for t in _df("ret").columns if t in daily.columns]]
    return ev, daily


@lru_cache(maxsize=8)
def _car(kind: str, subset: str = "all") -> pd.DataFrame:
    ev, daily = _events()
    e = ev[ev["kind"] == kind]
    if subset == "first":
        e = e[~e["others"]]
    elif subset == "joining":
        e = e[e["others"]]
    elif subset == "large":
        e = e[e["position"] >= 1.0]
    elif subset == "small":
        e = e[e["position"] < 1.0]
    return S.car(daily, e)


@lru_cache(maxsize=1)
def _fm() -> dict[str, pd.DataFrame]:
    r = _df("r")
    si = _df("si").reindex(r.index)
    preds = {
        "short interest": si.shift(1),
        "shorted (0/1)": (si > 0).astype(float).shift(1),
        "holders": _df("holders").reindex(r.index).shift(1),
        "momentum 12-1": _df("mom").reindex(r.index).shift(1),
        "long-term reversal": _df("ltr").reindex(r.index).shift(1),
    }
    if "size" in _base():
        preds["log value traded"] = _df("size").reindex(r.index).shift(1)
    out = {}
    for name, keep in (("all", slice(None)), ("to 2019", slice(None, "2019-12")), ("2020 on", slice("2020-01", None))):
        rr = r.loc[keep]
        for k in ("single", "joint"):
            use = (
                {"short interest": preds["short interest"]}
                if k == "single"
                else {n: v for n, v in preds.items() if n != "shorted (0/1)" and n != "holders"}
            )
            out[f"{name}|{k}"] = industry.fama_macbeth(rr, {n: v.loc[rr.index] for n, v in use.items()}, min_stocks=50).frame()
    return out


@lru_cache(maxsize=1)
def _losers() -> pd.DataFrame:
    si, mom = _df("si"), _df("mom")
    grp = pd.DataFrame(np.nan, index=si.index, columns=si.columns)
    for t in si.index:
        s = mom.loc[t].dropna() if t in mom.index else pd.Series(dtype=float)
        if len(s) < 50:
            continue
        q = s.rank(pct=True)
        los, win = q[q <= 0.1].index, q[q > 0.9].index
        grp.loc[t, los] = np.where(si.loc[t, los] > 0, 1, 0)
        grp.loc[t, win] = np.where(si.loc[t, win] > 0, 3, 2)
    return S.group_returns(_df("r"), grp, ("losers, not shorted", "losers, shorted", "winners, not shorted", "winners, shorted"))


@lru_cache(maxsize=1)
def _placebo() -> np.ndarray:
    return S.placebo(_df("r"), _df("si"), draws=DRAWS)


def _sp(a: str, b: str) -> S.Spread:
    g = _groups() if a in S.BIN_LABELS else _shorted()
    return S.spread(g[a], g[b], _df("mkt"))


# --- charts -------------------------------------------------------------------------------------------


def over_time() -> Figure:
    si = _df("si")
    share = (si > 0).mean(axis=1)
    mean = si.mean(axis=1)
    conc = S.concentration(_df("sp")[_df("sp")["isin"].isin(_base()["matched_isins"])], MONTHS)
    peak = share["2015":"2019"].idxmax()
    low = share["2020":"2022"].idxmin()
    fig = new_figure(14.5, 6.4)
    title_block(
        fig,
        f"Companies with a public short: {share[peak]:.0%} in {peak:%b %Y}, {share[low]:.0%} in {low:%b %Y}, {share.iloc[-1]:.0%} by June 2026",
        f"Month end, today's FTSE 350 operating companies ({si.shape[1]}). Left: share with at least one disclosed position of 0.5% or more, and the mean public short interest "
        f"(% of shares, zeros included). Right: holders and positions open across these companies. Positions open rose from {conc['positions'].loc['2025-01':'2025-12'].mean():.0f} "
        f"a month in 2025 to {conc['positions'].iloc[-1]:.0f} in June 2026, before individual disclosures ended in July.",
    )
    ax = fig.add_axes((0.06, 0.13, 0.5, 0.58))
    ax.plot(share.index, 100 * share, color=PALETTE["blue"], lw=2, label="companies with a public short (%)")
    ax.plot(mean.index, 100 * mean / 2, color=PALETTE["violet"], lw=1.5, label="mean short interest (% of shares, ×50)")
    for d0, lab in (("2020-03-01", "COVID"), ("2022-09-23", "mini-budget")):
        ax.axvline(pd.Timestamp(d0), color=PALETTE["muted"], ls="--", lw=0.8)
        ax.text(
            pd.Timestamp(d0), 0.98, " " + lab, transform=ax.get_xaxis_transform(), va="top", fontsize=8, color=PALETTE["muted"]
        )
    ax.legend(loc="upper left")
    tidy(ax, title="Short interest in the FTSE 350")
    ax2 = fig.add_axes((0.64, 0.13, 0.34, 0.58))
    ax2.plot(conc.index, conc["positions"], color=PALETTE["blue"], lw=1.8, label="positions open")
    ax2.plot(conc.index, conc["holders"], color=PALETTE["slate"], lw=1.5, label="holders")
    ax2.legend(loc="upper left")
    tidy(ax2, title="Open public positions and holders")
    caption(fig, SRC)
    return fig


def _deciles(ax: Axes, sig: str, title: str, xlabel: str) -> pd.DataFrame:
    t = S.by_decile(_df("si"), _df(sig))
    ax.bar(t.index, 100 * t["shorted"], color=PALETTE["blue"], alpha=0.8, label="share shorted (%)")
    ax.plot(t.index, 100 * t["si"], "o-", color=PALETTE["violet"], label="mean short interest (% of shares, ×100)")
    ax.set_xticks(range(1, 11))
    ax.legend(loc="upper center", fontsize=8)
    tidy(ax, title=title, xlabel=xlabel)
    return t


def by_signal() -> Figure:
    fig = new_figure(14.5, 6.2)
    ax = fig.add_axes((0.06, 0.13, 0.42, 0.56))
    m = _deciles(ax, "mom", "By momentum decile (1 = past losers)", "decile of 12-1 return")
    ax2 = fig.add_axes((0.56, 0.13, 0.42, 0.56))
    v = _deciles(ax2, "ltr", "By long-term reversal decile (10 = cheapest)", "decile of minus the 60-13 return")
    title_block(
        fig,
        f"Short sellers target past losers and cheap shares: {m.loc[1, 'shorted']:.0%} of momentum losers are shorted against {m.loc[10, 'shorted']:.0%} of winners",
        f"Time-averaged share of companies with a public short, and mean short interest, by cross-sectional decile each month. Mean short interest {m.loc[1, 'si']:.2f}% of shares in the "
        f"loser decile, {m.loc[10, 'si']:.2f}% in the winners. By long-term reversal (the value stand-in, ADR 0015), {v.loc[10, 'shorted']:.0%} of the cheapest decile is shorted and "
        f"{v.loc[1, 'shorted']:.0%} of the dearest: short sellers bet on value traps, not against glamour.",
    )
    caption(fig, SRC)
    return fig


def by_size_and_industry() -> Figure:
    fig = new_figure(14.5, 6.4)
    t = S.by_decile(_df("si"), _df("size"))
    groups = industry.groups(_df("op"))
    si = _df("si")
    ind = (
        pd.DataFrame({"si": si.mean(), "shorted": (si > 0).mean(), "g": groups.reindex(si.columns)})
        .groupby("g")
        .mean()
        .sort_values("si")
    )
    ind = ind[~ind.index.str.contains("Trust")]  # trusts the sector filter misses: too few to show
    title_block(
        fig,
        f"Shorts sit in mid-sized companies and in {ind.index[-1].lower()}: {ind['si'].iloc[-1]:.2f}% of shares on average, against {ind['si'].iloc[0]:.2f}% in {ind.index[0].lower()}",
        f"Left: by decile of 12-month median daily value traded; decile 1 has {t.loc[1, 'shorted']:.0%} shorted, decile 5 {t.loc[5, 'shorted']:.0%}, decile 10 {t.loc[10, 'shorted']:.0%}. "
        "The largest companies need a far larger position to reach 0.5% of their shares. Right: mean short interest by industry (Day 3's twelve groups), company-months.",
    )
    ax = fig.add_axes((0.06, 0.13, 0.4, 0.56))
    ax.bar(t.index, 100 * t["shorted"], color=PALETTE["blue"], alpha=0.8, label="share shorted (%)")
    ax.plot(t.index, 100 * t["si"], "o-", color=PALETTE["violet"], label="mean short interest (×100)")
    ax.set_xticks(range(1, 11))
    ax.legend(loc="upper left", fontsize=8)
    tidy(ax, title="By liquidity decile (10 = most traded)", xlabel="decile of value traded")
    ax2 = fig.add_axes((0.64, 0.13, 0.34, 0.56))
    ax2.barh(ind.index, ind["si"], color=PALETTE["blue"])
    tidy(ax2, title="Mean short interest (% of shares)")
    caption(fig, SRC)
    return fig


def portfolios() -> Figure:
    g = _groups()
    labs = list(S.BIN_LABELS)
    sp = {k: _sp(k, "none") for k in labs[1:]}
    sh = _sp("shorted", "none")
    fig = new_figure(14.5, 6.4)
    title_block(
        fig,
        f"Shorted companies lag the unshorted by {-sh.mean:.1%} a year (t = {sh.t:.1f}), alpha {sh.alpha:+.1%} (t = {sh.alpha_t:.1f}); above 5% the sign flips",
        f"Equal-weighted next-month returns by month-end public short interest, December 2012-July 2026. Against no short: 0.5-2% {sp['0.5-2%'].mean:+.1%} a year (t = {sp['0.5-2%'].t:.1f}), "
        f"2-5% {sp['2-5%'].mean:+.1%} (t = {sp['2-5%'].t:.1f}), over 5% {sp['over 5%'].mean:+.1%} (t = {sp['over 5%'].t:.1f}, {sp['over 5%'].months} months with three or more such companies). "
        "Newey-West t; alpha on the equal-weighted universe.",
    )
    ax = fig.add_axes((0.06, 0.13, 0.38, 0.58))
    means = 12 * g.mean()
    ses = [12 * g[k].std() / np.sqrt(g[k].count()) for k in labs]
    ax.bar(range(4), 100 * means[labs], yerr=196 * np.array(ses), color=[COL[k] for k in labs], capsize=3)
    ax.set_xticks(range(4), labs)
    tidy(ax, title="Mean return (% a year, 95% CI)", xlabel="public short interest")
    ax2 = fig.add_axes((0.52, 0.13, 0.46, 0.58))
    for k in labs:
        x = np.log1p(g[k].fillna(0)).cumsum()
        ax2.plot(x.index, x, color=COL[k], lw=1.8 if k != "none" else 1.4, label=k)
    ax2.legend(loc="upper left")
    tidy(ax2, title="Cumulative log return")
    caption(fig, SRC)
    return fig


def fama_macbeth() -> Figure:
    fm = _fm()
    full = fm["all|joint"]
    single = fm["all|single"].loc["short interest"]
    fig = new_figure(14.5, 6.2)
    title_block(
        fig,
        f"In Fama-MacBeth regressions short interest predicts nothing on its own (t = {single['t_nw']:.1f}) or beside momentum, reversal and size (t = {full.loc['short interest', 't_nw']:.1f})",
        "Monthly cross-sectional regressions of next-month returns on standardised predictors, averaged; Newey-West t. The portfolio spread comes from the mid-range "
        "of short interest and is non-monotone: a linear slope across all companies, most with no public short, does not capture it.",
    )
    for i, per in enumerate(("all", "to 2019", "2020 on")):
        f = fm[f"{per}|joint"]
        ax = fig.add_axes((0.14 + 0.29 * i, 0.15, 0.24, 0.54))
        y = np.arange(len(f))[::-1]
        ax.barh(y, f["t_nw"], color=[PALETTE["blue"] if n == "short interest" else PALETTE["slate"] for n in f.index])
        for v in (-1.96, 1.96):
            ax.axvline(v, color=PALETTE["muted"], ls="--", lw=0.8)
        ax.axvline(0, color=PALETTE["ink"], lw=0.6)
        ax.set_yticks(y, list(f.index) if i == 0 else [""] * len(f))
        tidy(ax, title=f"{per} ({int(f['months'].iloc[0])} months)", xlabel="Newey-West t")
    caption(fig, SRC)
    return fig


def _car_axes(ax: Axes, c: pd.DataFrame, label: str, color: str) -> None:
    ax.fill_between(c.index, 100 * (c["car"] - 1.96 * c["se"]), 100 * (c["car"] + 1.96 * c["se"]), color=color, alpha=0.15, lw=0)
    ax.plot(c.index, 100 * c["car"], color=color, lw=2, label=f"{label} ({int(c['n'].iloc[0]):,})")


def events() -> Figure:
    o, c = _car("open"), _car("close")
    fig = new_figure(14.5, 6.2)
    title_block(
        fig,
        f"A new short position follows a {-o.loc[-10, 'car']:+.1%} slide and precedes a further {o.loc[60, 'car'] - o.loc[1, 'car']:+.1%} drift over 60 days after it is published",
        f"Mean cumulative return less the equal-weighted universe, from the day before the position date (day 0; the FCA publishes on day 1). Openings: {o.loc[0, 'car']:+.2%} on day 0, "
        f"{o.loc[60, 'car']:+.2%} by day 60. Closings (a position falls below 0.5%): {c.loc[0, 'car']:+.2%} on day 0 and {c.loc[60, 'car']:+.2%} by day 60. Bands ±1.96 standard errors across events.",
    )
    ax = fig.add_axes((0.06, 0.13, 0.92, 0.58))
    _car_axes(ax, o, "position opened", PALETTE["blue"])
    _car_axes(ax, c, "position closed", PALETTE["slate"])
    ax.axhline(0, color=PALETTE["ink"], lw=0.6)
    for x in (0, 1):
        ax.axvline(x, color=PALETTE["muted"], ls="--", lw=0.8)
    ax.legend(loc="lower left")
    tidy(ax, title="Cumulative abnormal return (%)", xlabel="trading days from the position date")
    caption(fig, SRC + " Daily returns from Yahoo adjusted closes.")
    return fig


def event_split() -> Figure:
    f, j = _car("open", "first"), _car("open", "joining")
    lg, sm = _car("open", "large"), _car("open", "small")
    fig = new_figure(14.5, 6.2)
    title_block(
        fig,
        f"The first short seller in a company and one joining a crowd are followed by similar drifts after publication: {f.loc[60, 'car'] - f.loc[1, 'car']:+.1%} and {j.loc[60, 'car'] - j.loc[1, 'car']:+.1%}",
        f"Openings split by whether another holder's public position was already open in the company, and by the size of the opening disclosure. Day 1 to day 60: "
        f"openings of 1% or more {lg.loc[60, 'car'] - lg.loc[1, 'car']:+.2%}, smaller ones {sm.loc[60, 'car'] - sm.loc[1, 'car']:+.2%}.",
    )
    ax = fig.add_axes((0.06, 0.13, 0.42, 0.58))
    _car_axes(ax, f, "first public short", PALETTE["blue"])
    _car_axes(ax, j, "joining others", PALETTE["slate"])
    ax.axhline(0, color=PALETTE["ink"], lw=0.6)
    ax.legend(loc="lower left")
    tidy(ax, title="First in, or joining", xlabel="trading days")
    ax2 = fig.add_axes((0.56, 0.13, 0.42, 0.58))
    _car_axes(ax2, lg, "opened at 1% or more", PALETTE["violet"])
    _car_axes(ax2, sm, "opened below 1%", PALETTE["teal"])
    ax2.axhline(0, color=PALETTE["ink"], lw=0.6)
    ax2.legend(loc="lower left")
    tidy(ax2, title="By size of the opening position", xlabel="trading days")
    caption(fig, SRC)
    return fig


def momentum_leg() -> Figure:
    g = _losers()
    mkt = _df("mkt")
    d = S.spread(g["losers, shorted"], g["losers, not shorted"], mkt)
    w = S.spread(g["winners, shorted"], g["winners, not shorted"], mkt)
    means = 12 * g.mean()
    fig = new_figure(14.5, 6.2)
    title_block(
        fig,
        f"Shorted losers earn {means['losers, shorted']:.1%} a year and unshorted losers {means['losers, not shorted']:.1%}: a gap of {d.mean:+.1%} (t = {d.t:.1f}), too noisy to rely on",
        f"Momentum's bottom and top deciles each month, split by whether the company had a public short at month end; equal-weighted next-month returns. Shorted winners against "
        f"unshorted winners {w.mean:+.1%} (t = {w.t:.1f}). In a survivor sample the losers that stayed in the FTSE 350 recovered, so every loser group looks good.",
    )
    ax = fig.add_axes((0.06, 0.13, 0.4, 0.58))
    cols = [PALETTE["slate"], PALETTE["blue"], PALETTE["slate"], PALETTE["blue"]]
    ax.bar(range(4), 100 * means.to_numpy(), color=cols, alpha=0.85)
    ax.set_xticks(range(4), [c.replace(", ", ",\n") for c in g.columns], fontsize=8.5)
    tidy(ax, title="Mean return (% a year)")
    ax2 = fig.add_axes((0.54, 0.13, 0.44, 0.58))
    for k, col in zip(g.columns, cols, strict=True):
        x = np.log1p(g[k].fillna(0)).cumsum()
        ax2.plot(x.index, x, color=col, lw=1.8, ls="-" if "losers" in k else "--", label=k)
    ax2.legend(loc="upper left", fontsize=8)
    tidy(ax2, title="Cumulative log return")
    caption(fig, SRC)
    return fig


def concentration() -> Figure:
    sp = _df("sp")
    sp = sp[sp["isin"].isin(_base()["matched_isins"])]
    conc = S.concentration(sp, MONTHS)
    d = _df("d")
    top = (
        d[d["isin"].isin(_base()["matched_isins"]) & (d["position"] >= fca.THRESHOLD)]
        .groupby("holder")["isin"]
        .nunique()
        .nlargest(12)
    )
    fig = new_figure(14.5, 6.4)
    title_block(
        fig,
        f"Ten holders carry {conc['top10'].mean():.0%} of disclosed short interest; the most active has shorted {top.iloc[0]} of these companies",
        f"Left: share of all public short interest in the matched companies held by the ten largest holders, and its Herfindahl index, month end. Range of the top-ten share "
        f"{conc['top10'].min():.0%}-{conc['top10'].max():.0%}. Right: holders by the number of these companies in which they ever disclosed a position of 0.5% or more.",
    )
    ax = fig.add_axes((0.06, 0.13, 0.4, 0.58))
    ax.plot(conc.index, 100 * conc["top10"], color=PALETTE["blue"], lw=2, label="ten largest holders (%)")
    ax.plot(conc.index, 100 * conc["hhi"], color=PALETTE["violet"], lw=1.5, label="Herfindahl index (×100)")
    ax.legend(loc="upper left")
    tidy(ax, title="Concentration of short interest")
    ax2 = fig.add_axes((0.66, 0.13, 0.32, 0.58))
    ax2.barh([h[:34] for h in top.index[::-1]], top.to_numpy()[::-1], color=PALETTE["slate"])
    tidy(ax2, title="Companies ever shorted, by holder")
    caption(fig, SRC)
    return fig


def placebo() -> Figure:
    pl = _placebo()
    sh = _sp("shorted", "none")
    rank = float((pl <= sh.mean).mean())
    r = _shorted()
    mkt = _df("mkt")
    sub = {
        k: S.spread(r["shorted"].loc[a:b], r["none"].loc[a:b], mkt)
        for k, (a, b) in {
            "2012-2016": ("2012", "2016"),
            "2017-2019": ("2017", "2019"),
            "2020-2022": ("2020", "2022"),
            "2023-2026": ("2023", "2026"),
        }.items()
    }
    fig = new_figure(14.5, 6.2)
    title_block(
        fig,
        f"Shuffled short interest gives a spread of {pl.mean():+.1%} ± {pl.std():.1%}; the actual {sh.mean:+.1%} is lower than {1 - rank:.1%} of {len(pl)} shuffles",
        "Left: shorted-minus-unshorted spread when each month's shorted flags are shuffled across the companies with a return next month. Right: the actual spread by period, "
        "Newey-West 95% intervals: " + ", ".join(f"{k} {v.mean:+.1%}" for k, v in sub.items()) + ".",
    )
    ax = fig.add_axes((0.06, 0.13, 0.42, 0.58))
    ax.hist(100 * pl, bins=30, color=PALETTE["slate"], alpha=0.7)
    ax.axvline(100 * sh.mean, color=PALETTE["blue"], lw=2, label=f"actual {sh.mean:+.1%}")
    ax.legend()
    tidy(ax, title="Placebo: shuffled short interest", xlabel="spread (% a year)", ylabel="shuffles")
    ax2 = fig.add_axes((0.58, 0.13, 0.4, 0.58))
    ks = list(sub)
    ax2.errorbar(
        range(len(ks)),
        [100 * sub[k].mean for k in ks],
        yerr=[196 * abs(sub[k].mean / sub[k].t) for k in ks],
        fmt="o",
        color=PALETTE["blue"],
        capsize=4,
    )
    ax2.axhline(0, color=PALETTE["ink"], lw=0.6)
    ax2.set_xticks(range(len(ks)), ks)
    tidy(ax2, title="Shorted minus unshorted by period (% a year)")
    caption(fig, SRC)
    return fig


# --- tables for the note ------------------------------------------------------------------------


def tables() -> dict[str, pd.DataFrame]:
    out: dict[str, pd.DataFrame] = {"cleaning": pd.Series(_base()["info"]).to_frame("count")}
    si = _df("si")
    out["by_year"] = (
        pd.DataFrame({"shorted": (si > 0).mean(axis=1), "mean si": si.mean(axis=1), "holders": _df("holders").sum(axis=1)})
        .resample("YE")
        .mean()
    )
    out["mom"] = S.by_decile(si, _df("mom"))
    out["ltr"] = S.by_decile(si, _df("ltr"))
    rows = []
    for k in [*S.BIN_LABELS[1:], "shorted"]:
        x = _sp(k, "none")
        rows.append({"group": k, "spread": x.mean, "t": x.t, "alpha": x.alpha, "alpha t": x.alpha_t, "months": x.months})
    out["spreads"] = pd.DataFrame(rows)
    out["group_means"] = (12 * _groups().mean()).to_frame("mean a year")
    out["fm"] = pd.concat({k: v for k, v in _fm().items()})
    ev, _ = _events()
    out["events"] = ev.groupby(["kind", "others"]).size().to_frame("n")
    out["cars"] = pd.DataFrame(
        {
            k: _car(*k.split("/"))["car"].loc[[-10, -1, 0, 1, 5, 20, 60]]
            for k in ("open/all", "close/all", "open/first", "open/joining", "open/large", "open/small")
        }
    )
    out["losers"] = (12 * _losers().mean()).to_frame("mean a year")
    names = _df("op").set_index("yahoo")["company"]
    out["most_shorted"] = (
        pd.DataFrame({"mean si": si.mean(), "months shorted": (si > 0).sum()}).nlargest(15, "mean si").rename(index=names)
    )
    out["unmatched"] = _df("op").loc[~_df("op")["yahoo"].isin(pd.Series(_base()["isin"]).index), ["company"]]
    return out
