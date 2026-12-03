"""Day 13 charts: machine learning in the UK cross-section.

Twenty price and trading signals of today's FTSE 350 operating companies (survivor sample, ADR
0023), ranked each month; six models refitted every December and tuned by purged cross-validation;
forecasts, portfolios and SHAP values out of sample only. Every number in a title or subtitle is
computed.
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from .. import costs as C
from .. import industry, ml, survivorship
from ..data import yahoo
from ..stats import nw_tstat
from .anatomy import LAST_COMPLETE
from .style import PALETTE, caption, new_figure, tidy, title_block

SRC = (
    "Today's FTSE 350 operating companies (survivor sample): Yahoo Finance month-end closes and daily value traded. "
    "Models refitted each December on earlier months only; every number is out of sample."
)
SETTINGS = ml.Settings()  # the tests shrink it
MODELS = ("OLS-3", "OLS", "Elastic net", "Random forest", "Gradient boosting", "Neural network")
COL = {
    "OLS-3": PALETTE["muted"],
    "OLS": PALETTE["slate"],
    "Elastic net": PALETTE["teal"],
    "Random forest": PALETTE["green"],
    "Gradient boosting": PALETTE["blue"],
    "Neural network": PALETTE["violet"],
    "Momentum": PALETTE["red"],
}


@lru_cache(maxsize=1)
def _base() -> dict[str, pd.DataFrame]:
    c = yahoo.constituents()
    op = c[~c["sector"].astype(str).str.contains("|".join(yahoo.FUND_SECTORS))]
    ret = survivorship.clean(yahoo.prices(), LAST_COMPLETE).returns
    ret = ret[[t for t in op["yahoo"] if t in ret.columns]]
    liq = yahoo.liquidity()
    feats = ml.features(ret, liq, industry.groups(op))
    data = ml.panel(feats, ret)
    piv = {
        k: liq.pivot(index="date", columns="ticker", values=k).reindex(columns=ret.columns).loc["2003":]
        for k in ("ar2", "value_gbp")
    }
    spread = C.pooled_spread(piv["ar2"], piv["value_gbp"])
    return {"ret": ret, "data": data, "spread": spread, "mom": feats["mom_2_12"]}


@lru_cache(maxsize=1)
def _wf() -> ml.WalkForward:
    return ml.cached_walk_forward(_base()["data"], SETTINGS)


@lru_cache(maxsize=1)
def _nets() -> dict[str, C.Net]:
    b, p = _base(), _wf().pred
    signals = {m: ml.wide(p, m) for m in MODELS}
    months = signals["OLS-3"].index
    signals["Momentum"] = b["mom"].reindex(index=months).where(signals["OLS-3"].reindex(columns=b["mom"].columns).notna())
    out = {}
    for name, sig in signals.items():
        sig = sig.reindex(columns=b["ret"].columns)
        wl, ws = C.legs(sig, 0.1)
        out[name] = C.long_short(wl, ws, b["ret"], b["spread"].reindex(index=sig.index))
    return out


@lru_cache(maxsize=1)
def _scores() -> pd.DataFrame:
    p = _wf().pred
    rows = []
    for m in MODELS:
        gain, t = ml.diebold_mariano(p, m, "OLS-3") if m != "OLS-3" else (0.0, np.nan)
        rows.append({"model": m, "r2": ml.r2_oos(p["y_dm"], p[m]), "dm_gain": gain, "dm_t": t})
    return pd.DataFrame(rows).set_index("model")


def _sr(x: pd.Series) -> float:
    return float(x.mean() / x.std() * np.sqrt(12))


def _common() -> pd.DatetimeIndex:
    """Months in which every portfolio holds positions (the elastic net forecast zero for every stock in 2008-2010)."""
    idx = None
    for n in _nets().values():
        idx = n.gross.index if idx is None else idx.intersection(n.gross.index)
    return pd.DatetimeIndex(idx)


def _perf(common: bool = True) -> pd.DataFrame:
    rows = {}
    for m, n in _nets().items():
        k = _common() if common else n.gross.index
        g, net = n.gross.loc[k], n.net.loc[k]
        rows[m] = {
            "gross": 12 * g.mean(),
            "gross_t": nw_tstat(g.to_numpy()),
            "sr_gross": _sr(g),
            "cost": 12 * n.cost.loc[k].mean(),
            "net": 12 * net.mean(),
            "net_t": nw_tstat(net.to_numpy()),
            "sr_net": _sr(net),
            "turnover": n.turnover.loc[k].mean(),
            "months": len(k),
            "start": k[0],
        }
    return pd.DataFrame(rows).T


# --- charts -------------------------------------------------------------------------------------------


def purged_cv() -> Figure:
    months = np.arange(120)
    folds = ml.purged_folds(months, k=5, purge=1, embargo=12)
    fig = new_figure(14.5, 5.2)
    title_block(
        fig,
        "Purged cross-validation: the months next to each validation fold are dropped from training",
        "Five contiguous folds of a 120-month training window. Training months 1 month before a fold (labels overlap) and 12 months after it "
        "(their momentum signals contain the fold's returns) are removed. Ordinary K-fold would leak those returns into training.",
    )
    ax = fig.add_axes((0.07, 0.14, 0.9, 0.62))
    for i, (tr, va) in enumerate(folds):
        y = len(folds) - i
        dropped = np.setdiff1d(months, np.union1d(tr, va))
        ax.scatter(tr, np.full(tr.size, y), marker="s", s=14, color=PALETTE["blue"], label="training" if i == 0 else None)
        ax.scatter(va, np.full(va.size, y), marker="s", s=14, color=PALETTE["accent"], label="validation" if i == 0 else None)
        ax.scatter(
            dropped,
            np.full(dropped.size, y),
            marker="s",
            s=14,
            color=PALETTE["grid"],
            label="purged or embargoed" if i == 1 else None,
        )
    ax.set_yticks(range(1, 6), [f"fold {5 - i}" for i in range(5)])
    tidy(ax, xlabel="month of the training window")
    ax.grid(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.13), ncol=3)
    caption(fig, "Lopez de Prado (2018), chapter 7. Used to choose hyperparameters inside each December refit.")
    return fig


def oos_r2() -> Figure:
    s = _scores()
    best = s["r2"].idxmax()
    fig = new_figure(14.5, 6.0)
    title_block(
        fig,
        f"Out-of-sample R-squared: {str(best).lower()} {s.loc[best, 'r2']:.2%}, OLS-3 {s.loc['OLS-3', 'r2']:.2%}, OLS on all twenty signals {s.loc['OLS', 'r2']:.2%}",
        "Monthly cross-sectional R-squared of each model's forecast of next month's return less the cross-sectional mean, against a forecast of zero, "
        f"pooled over {_wf().pred['date'].nunique()} months from {_wf().pred['date'].min():%B %Y}. Label: Diebold-Mariano t of the gain over OLS-3 (Newey-West).",
    )
    ax = fig.add_axes((0.07, 0.13, 0.9, 0.68))
    x = np.arange(len(s))
    ax.bar(x, 100 * s["r2"], color=[COL[m] for m in s.index], width=0.6)
    for i, m in enumerate(s.index):
        v = 100 * s.loc[m, "r2"]
        lab = "benchmark" if m == "OLS-3" else f"DM t {s.loc[m, 'dm_t']:+.1f}"
        ax.text(i, max(v, 0) + 0.008, lab, ha="center", va="bottom", fontsize=9, color=PALETTE["ink"])
    ax.axhline(0, color=PALETTE["ink"], lw=0.7)
    ax.set_xticks(x, s.index)
    tidy(ax, ylabel="out-of-sample R-squared, %")
    caption(fig, SRC)
    return fig


def r2_time() -> Figure:
    p = _wf().pred
    show = ("OLS-3", "Elastic net", "Gradient boosting", "Neural network")
    roll = {}
    for m in show:
        g = ml.monthly_r2(p, m)
        roll[m] = 1 - g["sse"].rolling(36, min_periods=36).sum() / g["sst"].rolling(36, min_periods=36).sum()
    r = pd.DataFrame(roll)
    pos = (r > 0).mean()
    fig = new_figure(14.5, 6.0)
    title_block(
        fig,
        f"Predictability comes and goes: rolling R-squared is above zero {pos['Gradient boosting']:.0%} of the time for boosting, {pos['OLS-3']:.0%} for OLS-3",
        f"Three-year rolling out-of-sample R-squared. Lowest three-year window for boosting {100 * r['Gradient boosting'].min():.2f}% (ending {r['Gradient boosting'].idxmin():%B %Y}), "
        f"highest {100 * r['Gradient boosting'].max():.2f}% (ending {r['Gradient boosting'].idxmax():%B %Y}).",
    )
    ax = fig.add_axes((0.07, 0.13, 0.9, 0.68))
    for m in show:
        ax.plot(r.index, 100 * r[m], color=COL[m], lw=1.8, label=m)
    ax.axhline(0, color=PALETTE["ink"], lw=0.7)
    tidy(ax, ylabel="R-squared over the last 36 months, %")
    ax.legend(loc="lower right", ncol=4)
    caption(fig, SRC)
    return fig


def decile_returns() -> Figure:
    p = _wf().pred
    show = ("OLS-3", "Elastic net", "Gradient boosting", "Neural network")
    d = {m: 12 * ml.deciles(p, m).mean() for m in show}
    mono = {m: float(pd.Series(v.to_numpy()).corr(pd.Series(np.arange(10)), method="spearman")) for m, v in d.items()}
    fig = new_figure(14.5, 6.0)
    title_block(
        fig,
        f"Top minus bottom decile: boosting {d['Gradient boosting'][10] - d['Gradient boosting'][1]:.1%} a year, elastic net {d['Elastic net'][10] - d['Elastic net'][1]:.1%}, OLS-3 {d['OLS-3'][10] - d['OLS-3'][1]:.1%}",
        "Equal-weighted next-month return of each decile of forecasts, annualised (raw returns, survivor sample, before costs). Rank correlation of decile with return: "
        + ", ".join(f"{m} {v:.2f}" for m, v in mono.items())
        + ".",
    )
    ax = fig.add_axes((0.07, 0.13, 0.9, 0.68))
    w = 0.2
    for i, m in enumerate(show):
        ax.bar(np.arange(1, 11) + (i - 1.5) * w, 100 * d[m].to_numpy(), w, color=COL[m], label=m)
    ax.set_xticks(range(1, 11), ["1\nlowest"] + [str(i) for i in range(2, 10)] + ["10\nhighest"])
    tidy(ax, xlabel="forecast decile", ylabel="mean return, % a year")
    ax.legend(loc="upper left", ncol=4)
    caption(fig, SRC)
    return fig


def cumulative() -> Figure:
    n = _nets()
    show = ("OLS-3", "Elastic net", "Random forest", "Gradient boosting", "Neural network", "Momentum")
    perf = _perf()
    fig = new_figure(14.5, 6.4)
    title_block(
        fig,
        f"Long/short top and bottom deciles, gross: boosting Sharpe {perf.loc['Gradient boosting', 'sr_gross']:.2f}, neural network {perf.loc['Neural network', 'sr_gross']:.2f}, "
        f"momentum alone {perf.loc['Momentum', 'sr_gross']:.2f}",
        f"Growth of one pound, log scale, before costs, {_common()[0]:%B %Y} to {_common()[-1]:%B %Y} (the elastic net forecast zero for every stock in 2008-2010, so all start "
        "when it trades). Equal-weighted deciles rebalanced monthly. Momentum alone is the 12-1 signal sorted the same way.",
    )
    ax = fig.add_axes((0.07, 0.13, 0.9, 0.68))
    for m in show:
        g = (1 + n[m].gross.loc[_common()]).cumprod()
        ax.plot(
            g.index, g, color=COL[m], lw=2.2 if m == "Gradient boosting" else 1.5, ls="--" if m == "Momentum" else "-", label=m
        )
    ax.set_yscale("log")
    tidy(ax, ylabel="growth of one pound (log)")
    ax.legend(loc="upper left", ncol=3)
    caption(fig, SRC)
    return fig


def shap_summary() -> Figure:
    sh = _wf().shap
    d = _base()["data"].set_index(["date", "ticker"])
    share = ml.shap_share(sh)
    top = list(share.index[:10])
    fig = new_figure(14.5, 7.0)
    title_block(
        fig,
        f"What boosting uses: {top[0]} {share.iloc[0]:.0%}, {top[1]} {share.iloc[1]:.0%} and {top[2]} {share.iloc[2]:.0%} of the mean absolute SHAP value",
        f"Exact TreeSHAP contributions of each signal to LightGBM's out-of-sample forecasts ({len(sh):,} stock-months). Left: share of mean |SHAP|. "
        "Right: each point is a stock-month's contribution, coloured by the signal's rank (blue low, red high); a random 4,000 are shown.",
    )
    a1 = fig.add_axes((0.12, 0.1, 0.3, 0.72))
    a1.barh(range(10)[::-1], 100 * share.iloc[:10].to_numpy(), color=PALETTE["blue"])
    a1.set_yticks(range(10)[::-1], top)
    tidy(a1, xlabel="share of mean |SHAP|, %")
    a2 = fig.add_axes((0.55, 0.1, 0.42, 0.72))
    rng = np.random.default_rng(0)
    pick = rng.choice(len(sh), min(4000, len(sh)), replace=False)
    s = sh.iloc[pick]
    vals = d.reindex(pd.MultiIndex.from_frame(s[["date", "ticker"]]))
    for j, k in enumerate(top):
        y = 9 - j + rng.uniform(-0.3, 0.3, len(s))
        a2.scatter(1e4 * s[k], y, c=vals[k].to_numpy(), cmap="coolwarm", vmin=-0.5, vmax=0.5, s=4, alpha=0.6, linewidths=0)
    a2.set_yticks(range(10)[::-1], top)
    a2.axvline(0, color=PALETTE["ink"], lw=0.7)
    tidy(a2, xlabel="contribution to the forecast, basis points a month")
    caption(fig, SRC)
    return fig


def _interaction() -> pd.DataFrame:
    sh = _wf().shap
    d = _base()["data"].set_index(["date", "ticker"]).reindex(pd.MultiIndex.from_frame(sh[["date", "ticker"]]))
    x = pd.DataFrame(
        {
            "mom": d["mom_2_12"].to_numpy(),
            "vol": d["vol_12"].to_numpy(),
            "shap": sh["mom_2_12"].to_numpy(),
            "pred": _wf().pred.set_index(["date", "ticker"])["Gradient boosting"].reindex(d.index).to_numpy(),
        }
    )
    x["mq"] = np.ceil((x["mom"] + 0.5) * 10).clip(1, 10)
    x["vq"] = np.where(x["vol"] <= -0.5 + 1 / 3, "low", np.where(x["vol"] > 0.5 - 1 / 3, "high", "middle"))
    return x


def momentum_volatility() -> Figure:
    x = _interaction()
    g = x.groupby(["vq", "mq"])["shap"].mean().unstack(0)
    h = x.groupby(["vq", "mq"])["pred"].mean().unstack(0)
    fig = new_figure(14.5, 6.2)
    title_block(
        fig,
        f"Momentum's contribution by volatility: winners minus losers {1e4 * (g.loc[10, 'low'] - g.loc[1, 'low']):.0f} bp a month among calm stocks, "
        f"{1e4 * (g.loc[10, 'high'] - g.loc[1, 'high']):.0f} bp among volatile ones",
        "Left: mean SHAP contribution of 12-1 momentum by momentum decile, for the least and most volatile thirds (12-month volatility). "
        "Right: the whole boosting forecast by the same groups, so the volatility signal's own effect is included.",
    )
    for i, (frame, lab) in enumerate(((g, "momentum's SHAP contribution, bp a month"), (h, "boosting forecast, bp a month"))):
        ax = fig.add_axes((0.06 + 0.49 * i, 0.13, 0.43, 0.65))
        for v, c in (("low", PALETTE["blue"]), ("middle", PALETTE["muted"]), ("high", PALETTE["red"])):
            ax.plot(frame.index, 1e4 * frame[v], color=c, lw=1.8, marker="o", ms=3, label=f"{v} volatility")
        ax.axhline(0, color=PALETTE["ink"], lw=0.6)
        tidy(ax, xlabel="momentum decile (1 = losers)", ylabel=lab)
        if i == 0:
            ax.legend(loc="upper left")
    caption(fig, SRC)
    return fig


def stability() -> Figure:
    by = ml.shap_share(_wf().shap, by_year=True)
    top = list(ml.shap_share(_wf().shap).index[:12])
    m = by[top]
    first = m.idxmax(axis=1)
    lead = first.value_counts()
    fig = new_figure(14.5, 6.6)
    title_block(
        fig,
        f"The leading signal changes: {lead.index[0]} leads in {lead.iloc[0]} of {len(m)} refits"
        + (f", {lead.index[1]} in {lead.iloc[1]}" if len(lead) > 1 else ""),
        "Each signal's share of boosting's mean |SHAP| in the twelve months after each December refit (the twelve signals with the largest share overall).",
    )
    ax = fig.add_axes((0.1, 0.12, 0.86, 0.7))
    im = ax.imshow(100 * m.T.to_numpy(), aspect="auto", cmap="Blues", vmin=0)
    ax.set_yticks(range(len(top)), top)
    ax.set_xticks(range(len(m)), [str(y) for y in m.index], rotation=0, fontsize=8)
    for j, y in enumerate(m.index):
        ax.text(j, top.index(first[y]), "*", ha="center", va="center", color="white", fontsize=11)
    ax.grid(False)
    fig.colorbar(im, ax=ax, fraction=0.025, pad=0.01, label="share, %")
    caption(fig, SRC + " * = the year's largest share.")
    return fig


def turnover() -> Figure:
    perf = _perf()
    order = ["Momentum", *MODELS]
    fig = new_figure(14.5, 5.8)
    title_block(
        fig,
        f"Monthly turnover: boosting trades {perf.loc['Gradient boosting', 'turnover']:.0%} of the book a month, momentum alone {perf.loc['Momentum', 'turnover']:.0%}",
        "One-way traded value of both legs per pound of long capital, mean of the monthly rebalances. Annual cost of spreads, stamp duty (0.5% on purchases) "
        "and a 1% borrowing fee printed on each bar.",
    )
    ax = fig.add_axes((0.07, 0.13, 0.9, 0.68))
    x = np.arange(len(order))
    ax.bar(x, 100 * perf.loc[order, "turnover"], color=[COL[m] for m in order], width=0.6)
    for i, m in enumerate(order):
        ax.text(i, 100 * perf.loc[m, "turnover"] + 2, f"cost {perf.loc[m, 'cost']:.1%}/yr", ha="center", fontsize=9)
    ax.set_xticks(x, order)
    tidy(ax, ylabel="turnover, % of long capital a month")
    caption(fig, SRC)
    return fig


def net_sharpe() -> Figure:
    perf = _perf()
    order = ["Momentum", *MODELS]
    best = perf.loc[list(MODELS), "sr_net"].idxmax()
    fig = new_figure(14.5, 6.0)
    title_block(
        fig,
        f"After costs: best model {str(best).lower()} net Sharpe {perf.loc[best, 'sr_net']:.2f} (gross {perf.loc[best, 'sr_gross']:.2f}); momentum alone {perf.loc['Momentum', 'sr_net']:.2f}",
        "Sharpe ratios of the decile long/short portfolios before and after spreads, stamp duty and borrowing fees. "
        "Net returns a year: " + ", ".join(f"{m} {perf.loc[m, 'net']:.1%}" for m in order) + ".",
    )
    ax = fig.add_axes((0.07, 0.13, 0.9, 0.66))
    x = np.arange(len(order))
    ax.bar(x - 0.18, perf.loc[order, "sr_gross"], 0.36, color=PALETTE["blue"], label="gross")
    ax.bar(x + 0.18, perf.loc[order, "sr_net"], 0.36, color=PALETTE["slate"], label="net")
    ax.axhline(0, color=PALETTE["ink"], lw=0.7)
    ax.set_xticks(x, order)
    tidy(ax, ylabel="annualised Sharpe ratio")
    ax.legend(loc="upper right")
    caption(fig, SRC)
    return fig


def _spanning() -> dict[str, float]:
    n = _nets()
    z = pd.concat({k: n[k].gross for k in ("Gradient boosting", "OLS-3", "Elastic net")}, axis=1).dropna()
    y, xs = z["Gradient boosting"], z
    out: dict[str, float] = {"months": float(len(z))}
    for name in ("OLS-3", "Elastic net"):
        X = np.column_stack([np.ones(len(y)), xs[name].to_numpy()])
        b, *_ = np.linalg.lstsq(X, y.to_numpy(), rcond=None)
        e = y.to_numpy() - X @ b
        out[f"alpha_{name}"] = 12 * b[0]
        out[f"beta_{name}"] = b[1]
        out[f"t_{name}"] = nw_tstat(e + b[0])
        out[f"corr_{name}"] = float(np.corrcoef(y, xs[name])[0, 1])
    return out


def ml_vs_linear() -> Figure:
    n = _nets()
    sp = _spanning()
    z = pd.concat({k: n[k].gross for k in ("Gradient boosting", "Elastic net")}, axis=1).dropna()
    y, x = z["Gradient boosting"], z["Elastic net"]
    fig = new_figure(14.5, 6.4)
    title_block(
        fig,
        f"Boosting against the elastic net: correlation {sp['corr_Elastic net']:.2f}, alpha {sp['alpha_Elastic net']:.1%} a year (t {sp['t_Elastic net']:.1f})",
        f"Monthly gross long/short returns. Regressed on OLS-3's long/short instead, boosting's alpha is {sp['alpha_OLS-3']:.1%} a year (t {sp['t_OLS-3']:.1f}, correlation {sp['corr_OLS-3']:.2f}). "
        "Both are out of sample, but the t does not allow for six models having been compared.",
    )
    ax = fig.add_axes((0.07, 0.13, 0.42, 0.65))
    ax.scatter(100 * x, 100 * y, s=12, color=PALETTE["blue"], alpha=0.6)
    lim = 100 * max(abs(x).max(), abs(y).max())
    ax.plot([-lim, lim], [-lim, lim], color=PALETTE["muted"], lw=0.8, ls="--")
    tidy(ax, xlabel="elastic net, % a month", ylabel="gradient boosting, % a month")
    a2 = fig.add_axes((0.56, 0.13, 0.41, 0.65))
    diff = (y - x).rolling(36).mean() * 12
    a2.plot(diff.index, 100 * diff, color=PALETTE["blue"], lw=1.8)
    a2.axhline(0, color=PALETTE["ink"], lw=0.7)
    tidy(a2, ylabel="boosting minus elastic net, % a year (36-month mean)")
    caption(fig, SRC)
    return fig


def tables() -> dict[str, pd.DataFrame]:
    return {
        "scores": _scores(),
        "performance": _perf(),
        "performance_full": _perf(False),
        "spanning": pd.Series(_spanning()).to_frame("value"),
    }
