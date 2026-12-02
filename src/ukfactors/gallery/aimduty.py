"""Day 10 charts: the AIM stamp-duty experiment.

AIM companies against main-market companies of today's FTSE 350 (both survivor samples, ADR
0020), from Yahoo daily bars reduced to monthly measures. Every number in a title or subtitle is
computed.
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from .. import aim as A
from .. import stats
from ..data import yahoo
from .style import PALETTE, caption, new_figure, tidy, title_block

SRC = (
    "62 AIM companies on AIM in all five London Stock Exchange lists, Jan 2012-Oct 2016, and 181 main-market operating companies of today's FTSE 350 "
    "(survivor samples); "
    "Yahoo Finance daily bars reduced to monthly measures. Standard errors clustered by company."
)
# Treated companies in the Exchange's Mining or Oil & Gas Producers sectors in February 2014
RESOURCES_AIM = {f"{t}.L" for t in "BKY CAML GGP PAF CHAR IOF PANR PMG RKH SOU TRP".split()}
EVENTS = {
    "Budget announcement (20 Mar 2013)": A.ANNOUNCE,
    "ISA eligibility (5 Aug 2013)": A.ISA,
    "Abolition (28 Apr 2014)": A.EFFECTIVE,
}
COL = {"AIM": PALETTE["blue"], "matched": PALETTE["green"], "all": PALETTE["slate"]}
PLACEBO_DATES = list(pd.date_range("2011-01-31", "2012-02-29", freq="ME")) + list(
    pd.date_range("2015-05-31", "2016-12-31", freq="ME")
)


@lru_cache(maxsize=1)
def _data() -> dict[str, object]:
    raw = yahoo.event_panel()
    p = A.prepare(raw)
    aim = set(p.loc[p["aim"] == 1, "ticker"])
    main = set(p["ticker"]) - aim
    matched = A.matched_controls(p)
    try:
        c = yahoo.constituents()
        res_main = set(c.loc[c["sector"].astype(str).str.contains("Mining|Oil|Metals"), "yahoo"])
    except FileNotFoundError:  # pragma: no cover - constituents are fetched with the prices
        res_main = set()
    return {
        "raw": raw,
        "p": p,
        "aim": aim,
        "main": main,
        "matched": matched,
        "resources": (RESOURCES_AIM | res_main) & set(p["ticker"]),
    }


def _p() -> pd.DataFrame:
    return _data()["p"]  # type: ignore[return-value]


def _set(name: str) -> set[str]:
    return _data()[name]  # type: ignore[return-value]


def _lines(ax, labels: bool = True) -> None:  # type: ignore[no-untyped-def]
    for i, (lab, d) in enumerate(EVENTS.items()):
        ax.axvline(d, color=PALETTE["muted"], lw=0.9, ls="--")
        if labels:
            ax.text(
                d,
                0.98 - 0.07 * i,
                " " + lab.split(" (")[0],
                transform=ax.get_xaxis_transform(),
                fontsize=8,
                color=PALETTE["muted"],
                va="top",
            )


@lru_cache(maxsize=32)
def _did(outcome: str = "lvalue", spec: str = "baseline") -> A.Fit:
    p = _p()
    aim, matched, res = _set("aim"), _set("matched"), _set("resources")
    if spec == "baseline":
        return A.did(p, outcome)
    if spec == "matched":
        return A.did(p, outcome, tickers=aim | matched)
    if spec == "no resources":
        return A.did(p, outcome, tickers=set(p["ticker"]) - res)
    if spec == "ISA-clean":
        return A.did(p, outcome, ("2013-08", "2014-03"), ("2014-05", "2014-12"))
    if spec == "one year":
        return A.did(p, outcome, ("2013-04", "2014-03"), ("2014-05", "2015-04"))
    if spec == "April as post":
        return A.did(p, outcome, ("2012-05", "2014-03"), ("2014-04", "2016-04"))
    if spec == "AIM trend":
        return A.did(p, outcome, ("2010-01", "2014-03"), ("2014-05", "2017-12"), trend=True)
    if spec == "announcement":
        return A.did(p, outcome, ("2012-03", "2013-02"), ("2013-04", "2014-03"))
    raise ValueError(spec)


SPECS = ("baseline", "matched", "no resources", "ISA-clean", "one year", "April as post", "AIM trend", "announcement")
SPEC_LABELS = {
    "baseline": "Baseline: May 2012-Mar 2014 vs May 2014-Apr 2016",
    "matched": "Matched main-market controls",
    "no resources": "Without mining and oil companies",
    "ISA-clean": "ISA-clean: Aug 2013-Mar 2014 vs May-Dec 2014",
    "one year": "One year each side",
    "April as post": "April 2014 counted as treated",
    "AIM trend": "With an AIM-specific trend, 2010-2017",
    "announcement": "Announcement instead: Mar 2013, one year each side",
}


@lru_cache(maxsize=8)
def _es(outcome: str) -> pd.DataFrame:
    return A.event_study(_p(), outcome)


@lru_cache(maxsize=4)
def _cars(control: str = "matched") -> dict[str, pd.DataFrame]:
    daily = yahoo.event_daily()
    return {k: A.car(daily, _set("aim"), _set(control), d) for k, d in EVENTS.items()}


@lru_cache(maxsize=1)
def _synth() -> tuple[A.Synth, pd.Series]:
    tr, don = A.synth_panel(_p())
    return A.synth(tr, don, "2013-02"), A.placebos_in_space(tr, don, "2013-02")


@lru_cache(maxsize=1)
def _placebo_dates() -> tuple[pd.Series, float]:
    p = _p()
    return A.placebo_dates(p, "lvalue", PLACEBO_DATES), _did("lvalue", "one year")["did"][0]


@lru_cache(maxsize=1)
def _terciles() -> dict[str, set[str]]:
    p = _p()
    pre = p[(p["date"] >= "2012-01") & (p["date"] <= "2012-12-31")].groupby("ticker")["lvalue"].mean()
    a = pre[pre.index.isin(_set("aim"))]
    t = pd.qcut(a, 3, labels=["least liquid", "middle", "most liquid"])
    return {str(k): set(t[t == k].index) for k in t.cat.categories}


@lru_cache(maxsize=1)
def _momentum() -> dict[str, pd.Series]:
    raw = _data()["raw"]
    return {g: A.momentum(raw, g) for g in ("AIM", "Main")}  # type: ignore[arg-type]


def _pct(x: float) -> str:
    return f"{100 * (np.exp(x) - 1):+.0f}%"


# --- charts -------------------------------------------------------------------------------------------


def paths() -> Figure:
    p = _p()
    f = _did("lvalue")
    fig = new_figure(14.5, 6.4)
    b, se = f["did"]
    title_block(
        fig,
        f"AIM trading did not rise when the tax went: value traded {_pct(b)} against the main market (95% CI {_pct(b - 1.96 * se)} to {_pct(b + 1.96 * se)})",
        "Each company's log median daily value traded less its own 2012 average, averaged by group (three-month mean). AIM's survivors grew faster than the main market "
        "through 2010-2012, the signature of a sample of today's winners; from 2012 the paths run together, and nothing changes at abolition.",
    )
    ax = fig.add_axes((0.06, 0.13, 0.92, 0.6))
    for lab, key in (("AIM", "aim"), ("Main market, matched", "matched"), ("Main market, all", "main")):
        s = A.normalised_path(p, "lvalue", _set(key)).rolling(3).mean()
        ax.plot(
            s.index,
            s,
            color=COL["AIM" if key == "aim" else ("matched" if key == "matched" else "all")],
            lw=2 if key == "aim" else 1.4,
            label=lab,
        )
    ax.axhline(0, color=PALETTE["ink"], lw=0.6)
    _lines(ax)
    ax.legend(loc="lower right")
    tidy(ax, title="Log value traded relative to 2012", ylabel="log points")
    caption(fig, SRC)
    return fig


def _event_axes(ax, es: pd.DataFrame, label: str) -> None:  # type: ignore[no-untyped-def]
    x = pd.PeriodIndex(es.index).to_timestamp(how="end")
    ax.fill_between(x, es["coef"] - 1.96 * es["se"], es["coef"] + 1.96 * es["se"], color=PALETTE["blue"], alpha=0.15, lw=0)
    ax.plot(x, es["coef"], "o-", color=PALETTE["blue"], ms=4, label=label)
    ax.axhline(0, color=PALETTE["ink"], lw=0.6)
    _lines(ax, labels=False)


def event_study() -> Figure:
    es = _es("lvalue")
    pre = es.loc["2012Q1":"2013Q1", "coef"]
    post = es.loc["2014Q3":"2016Q2", "coef"]
    early = float(es["coef"].iloc[0])  # 2010 Q1, the first quarter
    fig = new_figure(14.5, 6.2)
    title_block(
        fig,
        f"Event study: AIM's gap to the main market stood at {early:+.2f} log points in early 2010, then within ±{es.loc['2012Q1':'2016Q2', 'coef'].abs().max():.2f} from 2012 to mid-2016",
        f"AIM-minus-main difference in log value traded by quarter, relative to 2012 Q4, with company and month effects and 95% intervals clustered by company. "
        f"Mean coefficient 2012 Q1-2013 Q1 {pre.mean():+.2f}, 2014 Q3-2016 Q2 {post.mean():+.2f}. Dashed lines: announcement, ISA eligibility, abolition.",
    )
    ax = fig.add_axes((0.06, 0.13, 0.92, 0.6))
    _event_axes(ax, es, "log value traded")
    tidy(ax, title="AIM minus main market, log value traded", ylabel="log points relative to 2012 Q4")
    caption(fig, SRC)
    return fig


def amihud() -> Figure:
    fig = new_figure(14.5, 6.4)
    fa, fz = _did("lamihud"), _did("zero")
    title_block(
        fig,
        f"Amihud did not improve ({_pct(fa['did'][0])}, s.e. {fa['did'][1]:.2f} log); zero-return days fell {-100 * fz['did'][0]:.1f} points (s.e. {100 * fz['did'][1]:.1f}), in a drift from 2013",
        "Event studies by quarter, relative to 2012 Q4. Left: log Amihud illiquidity (mean |daily return| per £1 million traded). Right: share of days with no trade or no "
        "price change (Lesmond, Ogden and Trzcinka 1999). A lower value means a more liquid share.",
    )
    for i, (o, t) in enumerate((("lamihud", "Log Amihud illiquidity"), ("zero", "Share of zero-return days"))):
        ax = fig.add_axes((0.06 + 0.49 * i, 0.13, 0.43, 0.58))
        _event_axes(ax, _es(o), t)
        tidy(ax, title=f"AIM minus main market: {t.lower()}")
    caption(fig, SRC)
    return fig


def spreads() -> Figure:
    p = _p()
    fa = _did("ar")
    s = {
        k: A.pooled_spread(p, _set(k)).rolling(3).mean()["2011":] for k in ("aim", "matched", "main")
    }  # Yahoo's 2010 AIM bars are defective (ADR 0019)
    pre = {k: v["2012-05":"2014-03"].mean() for k, v in s.items()}
    post = {k: v["2014-05":"2016-04"].mean() for k, v in s.items()}
    fig = new_figure(14.5, 6.2)
    title_block(
        fig,
        f"AIM spreads went from {pre['aim']:.2%} to {post['aim']:.2%} and matched main-market spreads from {pre['matched']:.2%} to {post['matched']:.2%}: no narrowing from the tax cut",
        f"Effective spread from daily high, low and close (Abdi-Ranaldo 2017), pooled across each group's companies each month (ADR 0019), three-month mean. "
        f"Two years before against two years after abolition. Company-level DiD on the monthly spread {100 * fa['did'][0]:+.2f} points (s.e. {100 * fa['did'][1]:.2f}).",
    )
    ax = fig.add_axes((0.06, 0.13, 0.92, 0.6))
    for k, lab in (("aim", "AIM"), ("matched", "Main market, matched"), ("main", "Main market, all")):
        ax.plot(
            s[k].index,
            100 * s[k],
            color=COL["AIM" if k == "aim" else ("matched" if k == "matched" else "all")],
            lw=2 if k == "aim" else 1.4,
            label=lab,
        )
    _lines(ax)
    ax.legend(loc="upper right")
    tidy(ax, title="Pooled effective spread (%)")
    caption(fig, SRC)
    return fig


def announcement() -> Figure:
    cars = _cars()
    end = {k: c[c["day"] == 5].iloc[0] for k, c in cars.items()}
    ann, isa, eff = (end[k] for k in EVENTS)
    fig = new_figure(14.5, 6.0)
    title_block(
        fig,
        f"Prices moved on ISA eligibility ({isa['car']:+.1%} in six days, t = {isa['car'] / isa['se']:.1f}), not on the announcement of abolition ({ann['car']:+.1%})",
        f"Cumulative equal-weighted return of AIM less matched main-market companies, from day 0 (first trading day on or after the date); band ±1.96 standard errors from the 120 days "
        f"before. Capitalising the tax should lift prices when it becomes known, in March 2013; at abolition itself {eff['car']:+.1%} in six days (t = {eff['car'] / eff['se']:.1f}).",
    )
    for i, (k, c) in enumerate(cars.items()):
        ax = fig.add_axes((0.05 + 0.325 * i, 0.13, 0.28, 0.58))
        ax.fill_between(
            c["day"],
            100 * (c["car"] - 1.96 * c["se"]),
            100 * (c["car"] + 1.96 * c["se"]),
            color=PALETTE["blue"],
            alpha=0.15,
            lw=0,
        )
        ax.plot(c["day"], 100 * c["car"], color=PALETTE["blue"], lw=2)
        ax.axhline(0, color=PALETTE["ink"], lw=0.6)
        ax.axvline(0, color=PALETTE["muted"], ls="--", lw=0.8)
        tidy(ax, title=k, xlabel="trading days", ylabel="CAR (%)" if i == 0 else None)
    caption(fig, SRC.replace("monthly measures", "daily returns from adjusted closes"))
    return fig


def synthetic() -> Figure:
    s, pl = _synth()
    rank = int((pl >= pl["AIM"]).sum())
    gap13 = s.gap["2013-03":"2014-03"].mean()
    gap_post = s.gap["2014-05":"2016-04"].mean()
    top = s.weights.nlargest(3)
    fig = new_figure(14.5, 6.4)
    title_block(
        fig,
        f"The synthetic AIM falls behind from 2013, before abolition: gap {gap13:+.2f} log points in the year before, {gap_post:+.2f} after",
        f"Synthetic control (Abadie, Diamond and Hainmueller 2010): AIM's mean log value traded against a weighted average of main-market companies (weights non-negative, summing to one) "
        f"fitted on January 2010-February 2013. Pre-fit error {s.pre_rmspe:.3f}; {int((s.weights > 0.01).sum())} donors above 1%, largest "
        + ", ".join(f"{str(k).removesuffix('.L')} {v:.0%}" for k, v in top.items())
        + f". AIM ranks {rank} of {len(pl)} in placebos (p = {rank / len(pl):.2f}).",
    )
    ax = fig.add_axes((0.06, 0.13, 0.55, 0.58))
    ax.plot(s.treated.index, s.treated, color=PALETTE["blue"], lw=2, label="AIM")
    ax.plot(s.synthetic.index, s.synthetic, color=PALETTE["slate"], lw=1.5, ls="--", label="synthetic AIM")
    _lines(ax, labels=False)
    ax.legend(loc="upper left")
    tidy(ax, title="Log value traded less its 2010-2013 mean")
    ax2 = fig.add_axes((0.67, 0.13, 0.31, 0.58))
    ax2.plot(s.gap.index, s.gap.rolling(3).mean(), color=PALETTE["blue"])
    ax2.axhline(0, color=PALETTE["ink"], lw=0.6)
    _lines(ax2, labels=False)
    tidy(ax2, title="Gap, AIM minus synthetic (3-month mean)")
    caption(fig, SRC)
    return fig


def placebo() -> Figure:
    _, pl = _synth()
    dates, actual = _placebo_dates()
    rank = int((pl >= pl["AIM"]).sum())
    below = int((dates <= actual).sum())
    fig = new_figure(14.5, 6.2)
    title_block(
        fig,
        f"Placebos: the synthetic-control gap is ordinary (rank {rank} of {len(pl)}); the DiD at abolition ({actual:+.2f}) is below {len(dates) - below} of {len(dates)} fake dates",
        f"Left: post/pre fit-error ratio when each main-market company in turn is the treated unit. Right: one-year-each-side DiD on log value traded at {len(dates)} fake dates "
        f"(2011-12 and 2015-16). The fake estimates average {dates.mean():+.2f}, not zero: AIM's survivors outgrow the main market at most dates, so the "
        "abolition window is unusual only for being weak.",
    )
    ax = fig.add_axes((0.06, 0.13, 0.42, 0.58))
    ax.hist(pl.drop("AIM"), bins=30, color=PALETTE["slate"], alpha=0.7)
    ax.axvline(pl["AIM"], color=PALETTE["blue"], lw=2, label=f"AIM {pl['AIM']:.1f}")
    ax.legend()
    tidy(ax, title="Placebos in space: post/pre RMSPE ratio", xlabel="ratio", ylabel="companies")
    ax2 = fig.add_axes((0.56, 0.13, 0.42, 0.58))
    ax2.hist(dates, bins=15, color=PALETTE["slate"], alpha=0.7)
    ax2.axvline(actual, color=PALETTE["blue"], lw=2, label=f"abolition {actual:+.2f}")
    ax2.axvline(0, color=PALETTE["ink"], lw=0.6)
    ax2.legend()
    tidy(ax2, title="Placebos in time: DiD on log value traded", xlabel="estimate (log points)", ylabel="dates")
    caption(fig, SRC)
    return fig


@lru_cache(maxsize=1)
def _hetero() -> dict[str, A.Fit]:
    g = _terciles()
    return {o: A.did(_p(), o, groups=g) for o in ("lvalue", "lamihud", "lvol", "zero")}


def by_liquidity() -> Figure:
    h = _hetero()
    hi, lo = h["lvalue"]["most liquid"], h["lvalue"]["least liquid"]
    pre = _p()[(_p()["date"] >= "2012-01") & (_p()["date"] <= "2012-12-31")]
    spread = {k: np.sqrt(max(pre.loc[pre["ticker"].isin(v), "ar2"].mean(), 0)) for k, v in _terciles().items()}
    fig = new_figure(14.5, 6.2)
    title_block(
        fig,
        f"The most liquid AIM third, where the tax mattered most, traded {_pct(hi[0])} (s.e. {hi[1]:.2f} log); the least liquid {_pct(lo[0])}",
        "DiD by tercile of 2012 value traded within AIM, each against all main-market companies, two years either side of abolition; 95% intervals clustered by company. "
        f"Pooled 2012 spreads: {spread['most liquid']:.2%} in the most liquid third, {spread['least liquid']:.2%} in the least, so the 0.5% duty was a larger share of a round trip's "
        "cost in the liquid third. The prediction is the opposite of the result.",
    )
    labels = {"lvalue": "Log value traded", "lamihud": "Log Amihud", "lvol": "Log volatility", "zero": "Zero-return share"}
    for i, (o, f) in enumerate(h.items()):
        ax = fig.add_axes((0.05 + 0.245 * i, 0.15, 0.2, 0.55))
        names = list(f.names)
        ax.errorbar(range(3), f.coef, yerr=1.96 * f.se, fmt="o", color=PALETTE["blue"], capsize=3)
        ax.axhline(0, color=PALETTE["ink"], lw=0.6)
        ax.set_xticks(range(3), [n.replace(" ", "\n") for n in names], fontsize=8)
        ax.set_xlim(-0.5, 2.5)
        tidy(ax, title=labels[o])
    caption(fig, SRC)
    return fig


def _mom_stats() -> pd.DataFrame:
    m = _momentum()
    rows = []
    for g, s in m.items():
        for lab, (a, b) in (("before", ("2010-01", "2014-04")), ("after", ("2014-05", "2018-12"))):
            x = s[a:b].dropna().to_numpy()
            rows.append({"market": g, "period": lab, "mean": 12 * x.mean(), "t": stats.nw_tstat(x), "months": x.size})
    d = (m["AIM"] - m["Main"]).dropna()
    for lab, (a, b) in (("before", ("2010-01", "2014-04")), ("after", ("2014-05", "2018-12"))):
        x = d[a:b].to_numpy()
        rows.append({"market": "AIM minus Main", "period": lab, "mean": 12 * x.mean(), "t": stats.nw_tstat(x), "months": x.size})
    return pd.DataFrame(rows)


def momentum() -> Figure:
    t = _mom_stats().set_index(["market", "period"])
    m = _momentum()
    raw: pd.DataFrame = _data()["raw"]  # type: ignore[assignment]
    n_aim = raw.loc[raw["group"] == "AIM", "ticker"].nunique()
    d = (m["AIM"] - m["Main"]).dropna()
    post = (d.index >= "2014-05").astype(float)
    x = np.column_stack([np.ones(d.size), post])
    beta = np.linalg.lstsq(x, d.to_numpy(), rcond=None)[0]
    e = d.to_numpy() - x @ beta
    se = np.sqrt(stats.long_run_variance(e * (post - post.mean())) / d.size) / post.var()
    fig = new_figure(14.5, 6.2)
    title_block(
        fig,
        f"Momentum earned {t.loc[('AIM', 'before'), 'mean']:.0%} a year in AIM before abolition and {t.loc[('AIM', 'after'), 'mean']:.0%} after; the change against the main market is {12 * beta[1]:+.1%} (s.e. {12 * se:.1%})",
        f"Equal-weighted 12-1 momentum within each market: top minus bottom third of past winners, monthly. Main market {t.loc[('Main', 'before'), 'mean']:.0%} before and "
        f"{t.loc[('Main', 'after'), 'mean']:.0%} after. Four and a half years either side, in {n_aim} AIM names, cannot tell a two-point change from zero.",
    )
    ax = fig.add_axes((0.06, 0.13, 0.38, 0.58))
    for i, g in enumerate(("AIM", "Main")):
        for j, per in enumerate(("before", "after")):
            r = t.loc[(g, per)]
            ax.bar(
                i * 3 + j,
                100 * r["mean"],
                color=PALETTE["blue"] if g == "AIM" else PALETTE["slate"],
                alpha=1.0 if per == "after" else 0.55,
            )
            ax.errorbar(i * 3 + j, 100 * r["mean"], yerr=196 * r["mean"] / r["t"], color=PALETTE["ink"], capsize=3)
    ax.set_xticks([0, 1, 3, 4], ["AIM\nbefore", "AIM\nafter", "Main\nbefore", "Main\nafter"])
    ax.axhline(0, color=PALETTE["ink"], lw=0.6)
    tidy(ax, title="Mean momentum return (% a year, 95% CI)")
    ax2 = fig.add_axes((0.52, 0.13, 0.46, 0.58))
    for g, col in (("AIM", PALETTE["blue"]), ("Main", PALETTE["slate"])):
        ax2.plot(m[g].index, np.cumsum(np.log1p(m[g])), color=col, lw=1.8, label=g)
    _lines(ax2, labels=False)
    ax2.legend()
    tidy(ax2, title="Cumulative log momentum return")
    caption(fig, SRC + " Momentum from 2010 to 2018.")
    return fig


def robustness() -> Figure:
    fig = new_figure(14.5, 7.0)
    v = [_did("lvalue", s)["did"] for s in SPECS]
    a = [_did("lamihud", s)["did"] for s in SPECS]
    sig = sum(abs(b) > 1.96 * se for b, se in v[:-1])
    title_block(
        fig,
        f"Across {len(SPECS) - 1} specifications of abolition, value traded never rises significantly; "
        + (f"{sig} shows a significant fall" if sig == 1 else f"{sig} show a significant fall"),
        "Difference-in-differences estimates with 95% intervals clustered by company. The last row is the announcement, which bundled abolition with ISA eligibility. "
        "The AIM-trend row measures abolition as a break from AIM's own 2010-2014 trend, which makes the result depend on extrapolating survivor growth.",
    )
    for i, (vals, t) in enumerate(((v, "Log value traded"), (a, "Log Amihud illiquidity"))):
        ax = fig.add_axes((0.30 + 0.36 * i, 0.12, 0.3, 0.64))
        y = np.arange(len(SPECS))[::-1]
        b = np.array([x[0] for x in vals])
        se = np.array([x[1] for x in vals])
        ax.errorbar(b, y, xerr=1.96 * se, fmt="o", color=PALETTE["blue"], capsize=3)
        ax.axvline(0, color=PALETTE["ink"], lw=0.6)
        ax.set_yticks(y, [SPEC_LABELS[s] for s in SPECS] if i == 0 else [""] * len(SPECS), fontsize=8.5)
        tidy(ax, title=t, xlabel="AIM x post (log points)")
    caption(fig, SRC)
    return fig


# --- tables for the note --------------------------------------------------------------------------


def tables() -> dict[str, pd.DataFrame]:
    p = _p()
    out: dict[str, pd.DataFrame] = {"balance": A.balance(p, _set("matched"))}
    rows = []
    for o, lab in A.OUTCOMES.items():
        r = {"outcome": lab}
        for s in ("baseline", "matched", "ISA-clean", "announcement"):
            b, se = _did(o, s)["did"]
            r[s] = f"{b:+.3f} ({se:.3f})"
        rows.append(r)
    out["did"] = pd.DataFrame(rows)
    out["robust"] = pd.DataFrame(
        [
            {
                "specification": SPEC_LABELS[s],
                **{o: "{:+.3f} ({:.3f})".format(*_did(o, s)["did"]) for o in ("lvalue", "lamihud", "ar", "lvol")},
                "N": _did("lvalue", s).nobs,
            }
            for s in SPECS
        ]
    )
    out["event"] = pd.concat({o: _es(o)["coef"] for o in ("lvalue", "lamihud", "zero")}, axis=1)
    out["cars"] = pd.concat({c: A.car_table(yahoo.event_daily(), _set("aim"), _set(c), EVENTS) for c in ("matched", "main")})
    sc, pl = _synth()
    out["synth"] = sc.weights[sc.weights > 0.01].sort_values(ascending=False).to_frame("weight")
    out["synth_gap"] = sc.gap.resample("YE").mean().to_frame("gap")
    dates, actual = _placebo_dates()
    out["placebo"] = pd.DataFrame(
        {
            "AIM ratio": [pl["AIM"]],
            "rank": [(pl >= pl["AIM"]).sum()],
            "of": [len(pl)],
            "date mean": [dates.mean()],
            "date sd": [dates.std()],
            "actual": [actual],
            "dates below actual": [(dates <= actual).sum()],
            "dates": [len(dates)],
        }
    )
    h = _hetero()
    out["hetero"] = pd.DataFrame(
        {o: [f"{b:+.3f} ({se:.3f})" for b, se in zip(f.coef, f.se, strict=True)] for o, f in h.items()},
        index=list(h["lvalue"].names),
    )
    out["momentum"] = _mom_stats()
    return out
