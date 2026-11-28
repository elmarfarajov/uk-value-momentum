"""Day 9 charts: costs and stamp duty.

Stock-level strategies on the survivor sample of today's FTSE 350 (Yahoo month-end closes, ADR
0003), traded at spreads estimated from Yahoo daily high, low and close prices (ADR 0019), with
the 0.5% stamp duty on purchases. AQR's and Exeter's survivorship-free momentum factors are set
against the replica's costs. Every number in a subtitle is computed.
"""

from __future__ import annotations

from functools import lru_cache
from typing import cast

import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from .. import costs as C
from .. import survivorship
from ..data import yahoo
from .anatomy import LAST_COMPLETE
from .foundation import _panel
from .style import PALETTE, SERIES, caption, new_figure, tidy, title_block

SRC = "Today's FTSE 350 (survivor sample), Yahoo Finance month-end closes; spreads from Yahoo daily high, low and close (Abdi-Ranaldo, pooled by liquidity decile)."
START = "2005-01"  # Yahoo's daily bars before 2005 are too sparse and defective for spread estimates (ADR 0019)
SIM_DAYS = 6000  # simulated days per point in the estimator chart; the tests lower it
NAMES = {"MOM": "Momentum (12-1)", "STR": "Short-term reversal (1 month)", "LTR": "Long-term reversal (60-13)"}
COL = {"MOM": PALETTE["blue"], "STR": PALETTE["violet"], "LTR": PALETTE["green"]}
BANDS = (0.1, 0.15, 0.2, 0.3, 0.4, 0.5)
HOLDS = (1, 2, 3, 6, 12)
STAMP_HISTORY = {"2% (to March 1984)": 0.02, "1% (to October 1986)": 0.01, "0.5% (since)": 0.005}


@lru_cache(maxsize=1)
def _base() -> dict[str, pd.DataFrame]:
    ret = survivorship.clean(yahoo.prices(), LAST_COMPLETE).returns
    liq = yahoo.liquidity()
    piv = {
        c: liq.pivot(index="date", columns="ticker", values=c).reindex(columns=ret.columns)
        for c in ("ar", "ar2", "cs", "value_gbp")
    }
    piv = {c: v.loc["2003":] for c, v in piv.items()}  # two years of history before the first estimate used
    spread = C.pooled_spread(piv["ar2"], piv["value_gbp"])
    rank = piv["value_gbp"].rolling(12, min_periods=1).median().rank(axis=1, pct=True)
    decile = np.ceil(rank * 10).clip(1, 10)
    log = cast(pd.DataFrame, np.log1p(ret))
    signals = {
        "MOM": log.rolling(11).sum().shift(1),
        "STR": -ret,
        "LTR": -log.rolling(48).sum().shift(12),
    }
    return {"ret": ret, "spread": spread, "decile": decile, **piv, **signals}


@lru_cache(maxsize=64)
def _net(
    name: str = "MOM", band: float = 0.0, hold: int = 1, stamp: float = C.STAMP, cover: bool = False, scale: float = 1.0
) -> C.Net:
    b = _base()
    wl, ws = C.legs(b[name], 0.1, band=band or None)
    if hold > 1:
        wl, ws = C.smooth(wl, hold), C.smooth(ws, hold)
    wl, ws = wl.loc[START:], ws.loc[START:]
    return C.long_short(wl, ws, b["ret"], b["spread"], stamp=stamp, stamp_on_cover=cover, spread_scale=scale)


def _pct(x: float) -> str:
    """A spread, or 'below resolution' where the pooled estimate is zero."""
    return f"{x:.2%}" if x >= 5e-5 else "below the estimator's resolution"


def _ann(x: pd.Series) -> float:
    return float(12 * x.mean())


# ------------------------------------------------------------------ 1-3. spreads


def spreads() -> Figure:
    b = _base()
    sp, dec = b["spread"].loc[START:], b["decile"].loc[START:]
    fig = new_figure(14.5, 6.2)
    lines = {g: sp.where(dec == g).median(axis=1) for g in (1, 5, 10)}
    naive = b["ar"].loc[START:].median(axis=1).rolling(12, min_periods=6).mean()
    pooled = sp.median(axis=1)
    recent = {g: float(v.loc["2015":].median()) for g, v in lines.items()}
    gfc = float(pooled.loc["2008-09":"2009-06"].median())
    calm = float(pooled.loc["2014":"2019"].median())
    title_block(
        fig,
        f"UK spreads run from {recent[5]:.1%} in the middle of the FTSE 350 to {recent[1]:.1%} in its least liquid tenth, and widen in crises",
        f"Effective spread estimated from daily high, low and close, pooled within deciles of value traded over 24 months. Median since 2015: decile 10 {_pct(recent[10])}, "
        f"decile 5 {recent[5]:.2%}, decile 1 {recent[1]:.2%}. All-stock median {gfc:.2%} in Sep 2008-Jun 2009 against {calm:.2%} in 2014-2019. "
        f"Averaging each stock-month's clipped estimate instead gives {float(naive.loc['2015':].median()):.2%}: an upward bias.",
    )
    ax = fig.add_axes((0.06, 0.13, 0.92, 0.6))
    labels = {10: "most liquid decile", 5: "middle decile", 1: "least liquid decile"}
    for k, g in enumerate((10, 5, 1)):
        ax.plot(lines[g].index, 100 * lines[g], color=SERIES[k], lw=1.8, label=labels[g])
    ax.plot(
        naive.index, 100 * naive, color=PALETTE["muted"], lw=1.2, ls="--", label="per-stock clipped estimate, all stocks (biased)"
    )
    ax.set_ylim(bottom=0)
    ax.set_xlim(sp.index[0], sp.index[-1])
    ax.legend(loc="upper right")
    tidy(ax, title="Effective spread (%)")
    caption(fig, SRC)
    return fig


@lru_cache(maxsize=1)
def _sim() -> pd.DataFrame:
    rows = []
    for s in (0.0, 0.001, 0.002, 0.005, 0.01, 0.02):
        q = C.simulate_quotes(s, vol=0.02, days=SIM_DAYS, ticks=390, seed=11)
        f = {c: q[[c]].set_axis(["x"], axis=1) for c in ("high", "low", "close")}
        s2 = C.abdi_ranaldo(f["high"], f["low"], f["close"], squared=True)["x"]
        naive = C.abdi_ranaldo(f["high"], f["low"], f["close"])["x"]
        cs = C.corwin_schultz(f["high"], f["low"])["x"]
        se = float(s2.std(ddof=1) / np.sqrt(len(s2)))
        rows.append(
            {
                "true": s,
                "naive": float(naive.mean()),
                "cs": float(cs.mean()),
                "pooled": float(np.sqrt(max(s2.mean(), 0.0))),
                "se_s2": se,
            }
        )
    return pd.DataFrame(rows)


def estimator() -> Figure:
    t = _sim()
    floor = float(np.sqrt(2 * t["se_s2"].median()))
    z = t.loc[t["true"] == 0.0].iloc[0]
    fig = new_figure(14.5, 6.0)
    title_block(
        fig,
        f"Clipping makes high-low spread estimators read high; pooling removes the bias but not the noise (about a {floor:.1%} spread)",
        f"Simulated trades bouncing between bid and ask around a random walk with 2% daily volatility, {SIM_DAYS:,} days per point. With no spread at all, the per-month clipped "
        f"Abdi-Ranaldo estimate averages {z['naive']:.2%} and Corwin-Schultz {z['cs']:.2%}. Pooling the unclipped square first removes the bias, but its noise is still "
        f"about a {floor:.1%} spread over {SIM_DAYS:,} days.",
    )
    ax = fig.add_axes((0.06, 0.13, 0.55, 0.62))
    x = 100 * t["true"]
    ax.plot(x, x, color=PALETTE["ink"], lw=1, ls=":", label="truth")
    ax.plot(x, 100 * t["naive"], "o-", color=PALETTE["slate"], label="Abdi-Ranaldo, monthly, clipped then averaged")
    ax.plot(x, 100 * t["cs"], "o-", color=PALETTE["violet"], label="Corwin-Schultz, monthly, clipped then averaged")
    ax.plot(x, 100 * t["pooled"], "o-", color=PALETTE["blue"], lw=2, label="Abdi-Ranaldo, pooled then square-rooted")
    ax.legend(loc="upper left")
    tidy(ax, title="Estimated against true spread (%)", xlabel="true spread (%)")
    ax2 = fig.add_axes((0.69, 0.13, 0.29, 0.62))
    ax2.bar(range(len(t)), 100 * (t["pooled"] - t["true"]), color=PALETTE["blue"])
    ax2.axhline(0, color=PALETTE["ink"], lw=0.8)
    ax2.set_xticks(range(len(t)), [f"{v:.1%}" for v in t["true"]])
    tidy(ax2, title="Pooled estimate minus truth (pp)", xlabel="true spread")
    caption(
        fig,
        "Each day: 390 trades, each at mid x exp(±s/2) with equal probability; high, low and close of the trades. The estimators assume a continuous path and no noise in the mid.",
    )
    return fig


def spread_size() -> Figure:
    b = _base()
    since = "2015"
    sp, dec, val = b["spread"].loc[since:], b["decile"].loc[since:], b["value_gbp"].loc[since:]
    cs = b["cs"].loc[since:]
    rows = []
    for g in range(1, 11):
        m = dec == g
        rows.append(
            {
                "decile": g,
                "ar": float(np.nanmedian(sp.where(m))),
                "cs": float(np.nanmedian(cs.where(m))),
                "value": float(np.nanmedian(val.where(m))),
            }
        )
    t = pd.DataFrame(rows)
    fig = new_figure(14.5, 6.0)
    title_block(
        fig,
        f"Spreads fall from {t['ar'].iloc[0]:.1%} in the least liquid decile to {t['ar'].iloc[-2]:.2%} in the ninth; the two estimators agree on the order, not the level",
        f"Since {since}: median daily value traded from £{t['value'].iloc[0] / 1e6:.2f}m (decile 1) to £{t['value'].iloc[-1] / 1e6:.0f}m (decile 10). Pooled Abdi-Ranaldo "
        f"{t['ar'].iloc[0]:.2%} to {_pct(t['ar'].iloc[-1])} (decile 10); Corwin-Schultz monthly medians {t['cs'].iloc[0]:.2%} to {t['cs'].iloc[-1]:.2%}, high at the liquid end, as the simulation predicts.",
    )
    ax = fig.add_axes((0.06, 0.13, 0.55, 0.62))
    xs = np.arange(10)
    ax.bar(xs - 0.2, 100 * t["ar"], 0.4, color=PALETTE["blue"], label="Abdi-Ranaldo, pooled")
    ax.bar(xs + 0.2, 100 * t["cs"], 0.4, color=PALETTE["slate"], label="Corwin-Schultz, per stock-month median")
    ax.set_xticks(xs, [str(g) for g in t["decile"]])
    ax.legend()
    tidy(ax, title="Effective spread by liquidity decile (%)", xlabel="decile of value traded (1 = least liquid)")
    ax2 = fig.add_axes((0.69, 0.13, 0.29, 0.62))
    ax2.plot(t["value"] / 1e6, 100 * t["ar"], "o-", color=PALETTE["blue"])
    ax2.set_xscale("log")
    tidy(ax2, title="Spread (%) against value traded", xlabel="median daily value traded (£m, log)")
    caption(fig, SRC)
    return fig


# ------------------------------------------------------------------ 4-7. strategies


def turnover() -> Figure:
    nets = {k: _net(k) for k in NAMES}
    fig = new_figure(14.5, 6.0)
    to = {k: _ann(n.turnover) for k, n in nets.items()}
    title_block(
        fig,
        f"Momentum trades {to['MOM']:.0f} times its long capital a year, short-term reversal {to['STR']:.0f} times, long-term reversal {to['LTR']:.0f}",
        "Value bought plus value sold each year, both legs, per £1 in each leg. Deciles re-formed monthly, equally weighted; weights drift between rebalances. "
        f"Momentum's legs replace {100 * float(nets['MOM'].long.bought.mean()):.0f}% of the long and {100 * float(nets['MOM'].short.sold.mean()):.0f}% of the short book a month.",
    )
    ax = fig.add_axes((0.06, 0.13, 0.3, 0.62))
    ks = list(NAMES)
    ax.bar(range(3), [to[k] for k in ks], color=[COL[k] for k in ks])
    ax.set_xticks(range(3), ["Momentum", "Short-term\nreversal", "Long-term\nreversal"])
    tidy(ax, title="Turnover, × capital a year")
    ax2 = fig.add_axes((0.44, 0.13, 0.54, 0.62))
    for k in ks:
        s = (12 * nets[k].turnover).rolling(12).mean()
        ax2.plot(s.index, s, color=COL[k], lw=1.6, label=NAMES[k])
    ax2.legend(loc="upper left", ncol=3)
    ax2.set_ylim(bottom=0)
    tidy(ax2, title="Turnover, trailing 12 months (× capital a year)")
    caption(fig, SRC)
    return fig


def cost_stack() -> Figure:
    runs = {
        "Momentum": _net("MOM"),
        "Momentum, band 20%": _net("MOM", band=0.2),
        "Short-term reversal": _net("STR"),
        "Long-term reversal": _net("LTR"),
    }
    t = C.table(runs)
    fig = new_figure(14.5, 6.2)
    m = t.loc["Momentum"]
    title_block(
        fig,
        f"After spreads, stamp duty and borrowing, momentum's {m['gross']:.1%} gross premium becomes {m['net']:+.1%}; reversal strategies lose more",
        f"Annual averages, {int(m['months'])} months from {runs['Momentum'].gross.index[0]:%b %Y}. Momentum's costs: spread {m['spread']:.1%}, stamp duty {m['stamp']:.1%}, "
        f"borrowing {m['borrow']:.1%}. Short-term reversal's {t.loc['Short-term reversal', 'gross']:.1%} gross becomes {t.loc['Short-term reversal', 'net']:.1%}. "
        f"Holding winners until they leave the top 20% keeps {t.loc['Momentum, band 20%', 'gross']:.1%} gross and nets {t.loc['Momentum, band 20%', 'net']:+.1%}.",
    )
    ax = fig.add_axes((0.06, 0.13, 0.92, 0.6))
    xs = np.arange(len(t))
    ax.bar(xs - 0.2, 100 * t["gross"], 0.38, color=PALETTE["slate"], label="gross premium")
    bottom = np.zeros(len(t))
    for comp, col in (("spread", PALETTE["blue"]), ("stamp", PALETTE["accent"]), ("borrow", PALETTE["violet"])):
        ax.bar(
            xs + 0.2,
            100 * t[comp],
            0.38,
            bottom=bottom,
            color=col,
            label={"spread": "spread", "stamp": "stamp duty 0.5%", "borrow": "borrow 1%"}[comp],
        )
        bottom += 100 * t[comp].to_numpy()
    ax.scatter(xs, 100 * t["net"], color=PALETTE["ink"], zorder=4, s=50, marker="D", label="net premium")
    ax.axhline(0, color=PALETTE["ink"], lw=0.8)
    ax.set_xticks(xs, t.index)
    ax.legend(ncol=5, loc="lower left")
    tidy(ax, title="% a year: gross premium (left bar) and costs (right bar)")
    caption(fig, SRC + " Stamp duty on purchases in the long leg; covering shorts relieved.")
    return fig


def gross_net() -> Figure:
    fig = new_figure(14.5, 6.0)
    runs = {k: _net(k) for k in NAMES}
    title_block(
        fig,
        f"On paper every strategy makes money; after costs £1 in momentum ends at £{(1 + runs['MOM'].net).prod():.2f} and in banded momentum at £{(1 + _net('MOM', band=0.2).net).prod():.2f}",
        "Growth of £1 in each long/short strategy (long and short £1 each), gross and net of spreads, stamp duty and a 1% borrowing fee. "
        + "; ".join(f"{NAMES[k].split(' (')[0]} {_ann(n.gross):.1%} gross, {_ann(n.net):+.1%} net" for k, n in runs.items())
        + f"; banded momentum {_ann(_net('MOM', band=0.2).net):+.1%} net.",
    )
    ax = fig.add_axes((0.06, 0.13, 0.92, 0.62))
    for k, n in runs.items():
        ax.plot(n.gross.index, (1 + n.gross).cumprod(), color=COL[k], lw=1.8, label=f"{NAMES[k]}, gross")
        ax.plot(n.net.index, (1 + n.net).cumprod(), color=COL[k], lw=1.2, ls="--", label=f"{NAMES[k]}, net")
    bn = _net("MOM", band=0.2).net
    ax.plot(bn.index, (1 + bn).cumprod(), color=PALETTE["ink"], lw=1.6, label="Momentum, band 20%, net")
    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:g}")
    ax.legend(ncol=2, loc="upper left", fontsize=8)
    tidy(ax, title="Growth of £1 (log scale)")
    caption(fig, SRC)
    return fig


def break_even() -> Figure:
    scales = np.linspace(0, 2, 9)
    fig = new_figure(14.5, 6.0)
    runs = {k: _net(k) for k in NAMES}
    be = {k: C.break_even(n) for k, n in runs.items()}
    be_band = C.break_even(_net("MOM", band=0.2))
    title_block(
        fig,
        f"Momentum breaks even at {be['MOM']:.2f} times the estimated costs, banded momentum at {be_band:.2f}; reversal at {be['STR']:.2f}",
        "Net premium as spread and stamp-duty costs are scaled from zero to twice the estimate (borrowing fixed at 1%). The spread estimates are noisy, and read zero in "
        "the most liquid decile, so the break-even multiple is the robust statistic: the premium survives only if true costs are below this multiple of the estimate.",
    )
    ax = fig.add_axes((0.06, 0.13, 0.92, 0.62))
    for k, n in runs.items():
        y = [_ann(n.gross - s * (n.spread + n.stamp) - n.borrow) for s in scales]
        ax.plot(scales, 100 * np.array(y), "o-", color=COL[k], label=NAMES[k])
    nb = _net("MOM", band=0.2)
    ax.plot(
        scales,
        [100 * _ann(nb.gross - s * (nb.spread + nb.stamp) - nb.borrow) for s in scales],
        "o-",
        color=PALETTE["ink"],
        label="Momentum, band 20%",
    )
    ax.axhline(0, color=PALETTE["ink"], lw=0.8)
    ax.axvline(1, color=PALETTE["muted"], lw=0.8, ls="--")
    ax.legend()
    tidy(ax, title="Net premium (% a year)", xlabel="trading costs as a multiple of the estimate (1 = estimate)")
    caption(fig, SRC)
    return fig


# ------------------------------------------------------------------ 8-10. stamp duty, banding, published factors


def stamp() -> Figure:
    rates = np.array([0.0, 0.0025, 0.005, 0.01, 0.015, 0.02])
    fig = new_figure(14.5, 6.0)
    long_only = [_ann(_net("MOM", stamp=r).net) for r in rates]
    cover = [_ann(_net("MOM", stamp=r, cover=True).net) for r in rates]
    band = [_ann(_net("MOM", band=0.2, stamp=r).net) for r in rates]
    base = _net("MOM")
    title_block(
        fig,
        f"The 0.5% stamp duty alone costs momentum {_ann(base.stamp):.1%} a year; at the 2% rate of before 1984 it would cost {4 * _ann(base.stamp):.1%}",
        f"Net momentum premium against the stamp-duty rate. Duty on purchases in the long leg only (shorts via relieved intermediaries or CFDs), or also on buying back shorts: "
        f"at 0.5% net {long_only[2]:+.1%} and {cover[2]:+.1%}. With no duty at all, net {long_only[0]:+.1%}. Stamp duty is the one cost known exactly.",
    )
    ax = fig.add_axes((0.06, 0.13, 0.92, 0.62))
    ax.plot(
        100 * rates, 100 * np.array(long_only), "o-", color=PALETTE["blue"], lw=2, label="momentum, duty on long-leg purchases"
    )
    ax.plot(100 * rates, 100 * np.array(cover), "o-", color=PALETTE["violet"], label="momentum, duty also on covering shorts")
    ax.plot(100 * rates, 100 * np.array(band), "o-", color=PALETTE["ink"], label="momentum, band 20%, long-leg duty")
    for lab, r in STAMP_HISTORY.items():
        ax.axvline(100 * r, color=PALETTE["muted"], lw=0.8, ls="--")
        ax.text(100 * r, ax.get_ylim()[1], lab, rotation=90, va="top", ha="right", color=PALETTE["muted"], fontsize=8)
    ax.axhline(0, color=PALETTE["ink"], lw=0.8)
    ax.legend(loc="lower left")
    tidy(ax, title="Net premium (% a year)", xlabel="stamp duty rate (%)")
    caption(fig, SRC + " Spreads and a 1% borrowing fee included throughout.")
    return fig


def banding() -> Figure:
    fig = new_figure(14.5, 6.2)
    band_runs = {b: _net("MOM", band=b if b > 0.1 else 0.0) for b in BANDS}
    hold_runs = {k: _net("MOM", hold=k) for k in HOLDS}
    best = max(band_runs, key=lambda b: _ann(band_runs[b].net))
    title_block(
        fig,
        f"A {best:.0%} exit band gives momentum's best net premium ({_ann(band_runs[best].net):+.1%}); longer holding loses the signal faster than the costs",
        f"Gross and net premium against turnover. Banding: enter the top (bottom) 10%, leave only below the top (above the bottom) b. Holding: average of the last k months' "
        f"deciles. Turnover falls from {_ann(band_runs[0.1].turnover):.0f}× to {_ann(band_runs[0.5].turnover):.0f}× with bands and to {_ann(hold_runs[12].turnover):.0f}× with 12-month holding, "
        f"but the gross premium falls from {_ann(band_runs[0.1].gross):.1%} to {_ann(band_runs[0.5].gross):.1%} and {_ann(hold_runs[12].gross):.1%}.",
    )
    panels: list[tuple[dict[float, C.Net], str, str]] = [
        (dict(band_runs), "exit band b", "{:.0%}"),
        ({float(k): v for k, v in hold_runs.items()}, "holding period k", "{:.0f} m"),
    ]
    for k, (runs, lab, fmt) in enumerate(panels):
        ax = fig.add_axes((0.06 + 0.48 * k, 0.13, 0.42, 0.6))
        x = [_ann(n.turnover) for n in runs.values()]
        ax.plot(x, [100 * _ann(n.gross) for n in runs.values()], "o-", color=PALETTE["slate"], label="gross")
        ax.plot(x, [100 * _ann(n.net) for n in runs.values()], "o-", color=PALETTE["blue"], lw=2, label="net")
        for xi, key, n in zip(x, runs, runs.values(), strict=True):
            ax.annotate(
                fmt.format(key),
                (xi, 100 * _ann(n.net)),
                xytext=(4, -10),
                textcoords="offset points",
                fontsize=8,
                color=PALETTE["muted"],
            )
        ax.axhline(0, color=PALETTE["ink"], lw=0.8)
        ax.legend()
        tidy(ax, title=f"Momentum by {lab} (% a year)", xlabel="turnover (× capital a year)")
    caption(fig, SRC)
    return fig


def published() -> Figure:
    p = _panel()
    n = _net("MOM")
    nb = _net("MOM", band=0.2)
    cost = n.cost.rename("cost")
    data = pd.concat([p["UMD"].rename("AQR"), p["EX_UMD"].rename("Exeter"), cost, nb.cost.rename("cost_band")], axis=1).dropna(
        subset=["cost"]
    )
    fig = new_figure(14.5, 6.0)
    aqr = data[["AQR", "cost", "cost_band"]].dropna()
    ex = data[["Exeter", "cost"]].dropna()
    title_block(
        fig,
        f"Charged the replica's costs, AQR's UK momentum keeps {_ann(aqr['AQR'] - aqr['cost']):.1%} of its {_ann(aqr['AQR']):.1%} a year; Exeter's keeps {_ann(ex['Exeter'] - ex['cost']):.1%} of {_ann(ex['Exeter']):.1%}",
        f"Survivorship-free momentum factors, {aqr.index[0]:%b %Y}-{aqr.index[-1]:%b %Y} (AQR) and to {ex.index[-1]:%b %Y} (Exeter), less the cost the FTSE 350 decile replica paid each "
        f"month ({_ann(aqr['cost']):.1%} a year). Published factors are value-weighted terciles, so they trade less than the decile replica: an upper bound on their cost. "
        f"At the banded replica's cost AQR keeps {_ann(aqr['AQR'] - aqr['cost_band']):.1%}.",
    )
    ax = fig.add_axes((0.06, 0.13, 0.92, 0.62))
    for lab, s, col, ls in (
        ("AQR UMD, gross", aqr["AQR"], PALETTE["blue"], "-"),
        ("AQR UMD, less the replica's cost", aqr["AQR"] - aqr["cost"], PALETTE["blue"], "--"),
        ("AQR UMD, less the banded replica's cost", aqr["AQR"] - aqr["cost_band"], PALETTE["ink"], "-"),
        ("Exeter UMD, gross", ex["Exeter"], PALETTE["green"], "-"),
        ("Exeter UMD, less the replica's cost", ex["Exeter"] - ex["cost"], PALETTE["green"], "--"),
    ):
        ax.plot(s.index, (1 + s).cumprod(), color=col, ls=ls, lw=1.6, label=lab)
    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:g}")
    ax.legend(loc="upper left")
    tidy(ax, title="Growth of £1 (log scale)")
    caption(fig, "AQR (sterling, ADR 0002) and Exeter UMD; costs from the FTSE 350 replica: " + SRC)
    return fig
