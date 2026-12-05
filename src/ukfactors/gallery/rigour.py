"""Day 14 charts: combining UK factors, timing them, and testing whether the project's results survive multiple testing.

AQR UK factors in sterling (HML, UMD, QMJ, SMB, MKT) and Day 4's diversified time-series momentum
on UK assets, July 1993 to January 2026; Day 2's J x K momentum grid and Day 13's machine-learning
portfolios for the overfitting tests. Every number in a title or subtitle is computed.
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from scipy.stats import norm

from .. import rigour as R
from .. import stats
from .. import tsmom as T
from .style import PALETTE, caption, new_figure, tidy, title_block

REPS = 2000  # bootstrap draws for the reality check; the tests lower it
FACTORS = ("HML", "UMD", "QMJ", "SMB", "MKT", "TSMOM")
FIRST, LAST = "1993-07", "2026-01"
SRC = "AQR UK factors in sterling (ADR 0004), Day 4 time-series momentum on UK assets; long/short excess returns, July 1993 to January 2026."
COL = {
    "HML": PALETTE["blue"],
    "UMD": PALETTE["green"],
    "QMJ": PALETTE["violet"],
    "SMB": PALETTE["slate"],
    "MKT": PALETTE["muted"],
    "TSMOM": PALETTE["teal"],
    "Equal weight": PALETTE["ink"],
    "Inverse volatility": PALETTE["teal"],
    "Risk parity": PALETTE["green"],
    "Max Sharpe": PALETTE["red"],
}
JS = (1, 3, 6, 9, 12)
LOOKBACKS, HOLDS = (1, 3, 6, 9, 12, 18, 24), (1, 3, 6, 12)


def _plain_log(ax) -> None:  # type: ignore[no-untyped-def]
    from matplotlib.ticker import FuncFormatter, NullFormatter

    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f"£{y:g}"))
    ax.yaxis.set_minor_formatter(NullFormatter())


def _sr(x: pd.Series) -> float:
    return stats.annual_sharpe(x.dropna().to_numpy(dtype=np.float64))


@lru_cache(maxsize=1)
def _f() -> pd.DataFrame:
    from .foundation import _panel
    from .trend import _base

    p = _panel()
    f = p[["HML", "UMD", "QMJ", "SMB", "MKT"]].copy()
    f["TSMOM"] = _base().portfolio
    return f.loc[FIRST:LAST].dropna()


@lru_cache(maxsize=1)
def _combos() -> dict[str, tuple[pd.Series, pd.DataFrame]]:
    return {m: R.combine(_f(), m) for m in R.METHODS}


def _combo_frame() -> pd.DataFrame:
    return pd.DataFrame({m: c[0] for m, c in _combos().items()}).dropna()


@lru_cache(maxsize=1)
def _timing() -> pd.DataFrame:
    f = _f()
    rows = []
    for c in FACTORS:
        v = R.vol_scaled(f[c])
        rows.append(
            {"factor": c, "static": _sr(f[c].loc[v.index]), "vol_scaled": _sr(v), "t_diff": R.t_stat(v - f[c].loc[v.index])}
        )
    return pd.DataFrame(rows).set_index("factor")


@lru_cache(maxsize=1)
def _fmom() -> tuple[pd.Series, pd.Series]:
    f = _f()[list(FACTORS[:5])]
    fm, _ = R.factor_momentum(f)
    return fm, f.mean(axis=1).loc[fm.index].rename("Equal weight")


@lru_cache(maxsize=1)
def _spread() -> dict[int, pd.DataFrame]:
    from .foundation import _panel

    hml = _panel()["HML"].dropna()
    sp = R.value_spread_proxy(hml)
    return {h: R.predictive_oos(hml, sp, h) for h in (1, 12, 36)}


@lru_cache(maxsize=1)
def _jk() -> pd.DataFrame:
    from .anatomy import _jt

    cols = {f"J{j} K{k}{' skip' if s else ''}": _jt(j, k, s).wml for j in JS for k in JS for s in (0, 1)}
    return pd.DataFrame(cols).loc["2001-01":"2026-08"].dropna()


@lru_cache(maxsize=1)
def _ts() -> pd.DataFrame:
    from .trend import _assets

    a = _assets()
    cols = {f"L{j} H{k}": T.tsmom(a, j, k).portfolio for j in LOOKBACKS for k in HOLDS}
    return pd.DataFrame(cols).loc["1975-01":].dropna()


@lru_cache(maxsize=1)
def _ml() -> pd.DataFrame:
    from . import learning

    n = learning._nets()
    return pd.DataFrame({k: v.net for k, v in n.items()}).loc[learning._common()]


@lru_cache(maxsize=1)
def _ml_gross() -> pd.DataFrame:
    from . import learning

    n = learning._nets()
    return pd.DataFrame({k: v.gross for k, v in n.items()}).loc[learning._common()]


UNIVERSES = {
    "Day 2: momentum J x K (survivors)": _jk,
    "Day 4: TSMOM lookback x hold": _ts,
    "Day 13: ML portfolios, net of costs": _ml,
}


@lru_cache(maxsize=1)
def _ledger() -> pd.DataFrame:
    """Every strategy reconstructed here, with its own sample, Sharpe ratio and Newey-West t."""
    from .foundation import _panel

    p = _panel()
    series: list[tuple[str, str, pd.Series]] = []
    for c in ("VAL", "MOM", "MKT", "SMB", "HML", "HML_DEVIL", "UMD", "QMJ", "EX_SMB", "EX_HML", "EX_UMD"):
        series.append(("Days 1-8: published factors", c, p[c]))
    series += [("Day 2: momentum J x K", c, _jk()[c]) for c in _jk()]
    series += [("Day 4: TSMOM grid", c, _ts()[c]) for c in _ts()]
    series += [("Day 13: ML long/short, gross", c, _ml_gross()[c]) for c in _ml_gross()]
    series += [("Day 14: combinations", c, s) for c, s in _combo_frame().items()]
    tm = {f"{c} vol-scaled": R.vol_scaled(_f()[c]) for c in ("HML", "UMD", "QMJ")}
    tm["Factor momentum"] = _fmom()[0]
    series += [("Day 14: timing", c, s) for c, s in tm.items()]
    rows = []
    for g, name, s in series:
        s = s.dropna()
        rows.append(
            {"group": g, "name": name, "months": len(s), "sharpe": _sr(s), "sr_m": float(s.mean() / s.std()), "t": R.t_stat(s)}
        )
    out = pd.DataFrame(rows)
    pv = 2 * norm.sf(out["t"].abs().to_numpy())
    adj = R.adjusted_pvalues(pv)
    out["p"] = pv
    for c in adj:
        out[c] = adj[c].to_numpy()
    return out


@lru_cache(maxsize=1)
def _pbo() -> dict[str, R.PBO]:
    return {k: R.cscv(f().to_numpy()) for k, f in UNIVERSES.items()}


@lru_cache(maxsize=1)
def _rc() -> dict[str, R.RealityCheck]:
    return {k: R.reality_check(f().to_numpy(), reps=REPS, seed=14) for k, f in UNIVERSES.items()}


def _headline() -> dict[str, pd.Series]:
    jk, ts = _jk(), _ts()
    return {
        "UMD (AQR, since 1987)": _panel_col("UMD"),
        "Equal-weight combination": _combo_frame()["Equal weight"],
        f"Best TSMOM ({_best(ts)})": ts[_best(ts)],
        f"Best J x K ({_best(jk)})": jk[_best(jk)],
        "Random forest, net (Day 13)": _ml()["Random forest"],
    }


def _panel_col(c: str) -> pd.Series:
    from .foundation import _panel

    return _panel()[c].dropna()


def _best(m: pd.DataFrame) -> str:
    return str((m.mean() / m.std()).idxmax())


@lru_cache(maxsize=1)
def _deflated() -> pd.DataFrame:
    led = _ledger()
    n, sr = len(led), led["sr_m"].to_numpy()
    rows = []
    fam = {"TSMOM": _ts(), "J x K": _jk(), "Random forest": _ml()}
    for name, s in _headline().items():
        d = R.deflated_sharpe(s, n)
        e = R.deflated_sharpe(s, n, sr)
        row = {
            "strategy": name,
            "months": int(s.dropna().size),
            "sharpe": d.sharpe,
            "threshold": d.threshold,
            "psr": d.psr,
            "dsr": d.dsr,
        }
        row["dsr_pooled"] = e.dsr  # trial variance from all strategies' Sharpe ratios
        own = next((m for k, m in fam.items() if k in name), None)
        row["dsr_family"] = (
            R.deflated_sharpe(s, own.shape[1], (own.mean() / own.std()).to_numpy()).dsr if own is not None else np.nan
        )
        rows.append(row)
    return pd.DataFrame(rows).set_index("strategy")


# ------------------------------------------------------------------ charts


def frontier() -> Figure:
    f = _f()
    c = _combo_frame()
    fr = R.frontier(f.loc[c.index])
    single = {k: (12 * f[k].loc[c.index].mean(), np.sqrt(12) * f[k].loc[c.index].std()) for k in FACTORS}
    comb = {k: (12 * c[k].mean(), np.sqrt(12) * c[k].std()) for k in c}
    tan = (fr["mean"] / fr["vol"]).max()
    fig = new_figure(14.5, 6.4)
    title_block(
        fig,
        f"Simple mixes beat optimised ones: out-of-sample Sharpe {_sr(c['Risk parity']):.2f} for risk parity, {_sr(c['Equal weight']):.2f} for equal weights, "
        f"{_sr(c['Max Sharpe']):.2f} for maximum Sharpe; best single factor {max(_sr(f[k].loc[c.index]) for k in FACTORS):.2f}",
        f"Annualised mean and volatility, {c.index[0]:%B %Y} to {c.index[-1]:%B %Y}. Line: the long-only frontier fitted with hindsight on these same months (best Sharpe {tan:.2f}). "
        f"Squares: combinations re-estimated monthly from past data only; the estimated maximum-Sharpe portfolio reaches {_sr(c['Max Sharpe']):.2f}.",
    )
    ax = fig.add_axes((0.07, 0.13, 0.9, 0.67))
    ax.plot(100 * fr["vol"], 100 * fr["mean"], color=PALETTE["muted"], lw=1.6, label="in-sample frontier (hindsight)")
    for k, (m, v) in single.items():
        ax.scatter(100 * v, 100 * m, s=60, color=COL[k], zorder=3)
        ax.annotate(k, (100 * v, 100 * m), xytext=(6, 4), textcoords="offset points", fontsize=9)
    for k, (m, v) in comb.items():
        ax.scatter(100 * v, 100 * m, s=80, marker="s", color=COL[k], zorder=4, label=f"{k} (out of sample)")
    ax.axhline(0, color=PALETTE["ink"], lw=0.6)
    tidy(ax, xlabel="volatility, % a year", ylabel="mean excess return, % a year")
    ax.legend(loc="lower right")
    ax.set_xlim(left=0)
    caption(fig, SRC)
    return fig


def combination() -> Figure:
    c = _combo_frame()
    f = _f().loc[c.index]
    show = {**{k: c[k] for k in c}, "UMD": f["UMD"], "HML": f["HML"]}
    dd = {k: stats.max_drawdown((0.10 / (np.sqrt(12) * s.std()) * s).to_numpy()) for k, s in show.items()}
    fig = new_figure(14.5, 6.4)
    title_block(
        fig,
        f"Equal-weight mix at 10% volatility: worst drawdown {abs(dd['Equal weight']):.0%}, against {abs(dd['UMD']):.0%} for momentum and {abs(dd['HML']):.0%} for value",
        f"Growth of one pound, log scale, {c.index[0]:%B %Y} to {c.index[-1]:%B %Y}; each series is scaled after the fact to 10% annual volatility so the lines are comparable "
        "(the scaling changes no Sharpe ratio). Combinations of HML, UMD, QMJ, SMB, MKT and TSMOM, weights set from past data only.",
    )
    ax = fig.add_axes((0.07, 0.13, 0.9, 0.67))
    for k, s in show.items():
        g = (1 + 0.10 / (np.sqrt(12) * s.std()) * s).cumprod()
        single = k in ("UMD", "HML")
        ax.plot(
            g.index, g, color=COL[k], lw=1.4 if single else 2.0, ls="--" if single else "-", label=f"{k} (Sharpe {_sr(s):.2f})"
        )
    _plain_log(ax)
    tidy(ax, ylabel="growth of one pound at 10% volatility (log)")
    ax.legend(loc="upper left", ncol=2)
    caption(fig, SRC)
    return fig


def correlations() -> Figure:
    f = _f()
    pairs = (("HML", "UMD"), ("HML", "QMJ"), ("UMD", "QMJ"), ("UMD", "TSMOM"))
    roll = {f"{a}-{b}": f[a].rolling(36).corr(f[b]) for a, b in pairs}
    full = {f"{a}-{b}": f[a].corr(f[b]) for a, b in pairs}
    r = pd.DataFrame(roll).dropna()
    hu = r["HML-UMD"]
    fig = new_figure(14.5, 6.0)
    title_block(
        fig,
        f"Value and momentum hedge each other: full-sample correlation {full['HML-UMD']:.2f}, below zero in {(hu < 0).mean():.0%} of three-year windows",
        f"Rolling 36-month correlations. Full sample: HML-QMJ {full['HML-QMJ']:.2f}, UMD-QMJ {full['UMD-QMJ']:.2f}, UMD-TSMOM {full['UMD-TSMOM']:.2f}. "
        f"HML-UMD ranged from {hu.min():.2f} (window ending {hu.idxmin():%B %Y}) to {hu.max():.2f} ({hu.idxmax():%B %Y}).",
    )
    ax = fig.add_axes((0.07, 0.13, 0.9, 0.67))
    cols = (PALETTE["blue"], PALETTE["violet"], PALETTE["green"], PALETTE["teal"])
    for (k, s), col in zip(r.items(), cols, strict=True):
        ax.plot(s.index, s, color=col, lw=2.0 if k == "HML-UMD" else 1.3, label=k)
    ax.axhline(0, color=PALETTE["ink"], lw=0.7)
    tidy(ax, ylabel="correlation over the last 36 months")
    ax.legend(loc="lower left", ncol=4)
    caption(fig, SRC)
    return fig


def weights() -> Figure:
    w = _combos()["Max Sharpe"][1]
    rp = _combos()["Risk parity"][1]
    turn = w.diff().abs().sum(axis=1).mean()
    fig = new_figure(14.5, 6.4)
    title_block(
        fig,
        f"Estimated weights drift with the sample: maximum-Sharpe weight on UMD runs from {w['UMD'].min():.0%} to {w['UMD'].max():.0%}, on HML from {w['HML'].min():.0%} to {w['HML'].max():.0%}",
        f"Long-only weights set each month from all earlier months (Ledoit-Wolf covariance, expanding mean), left; equal-risk-contribution weights from the last 60 months, right. "
        f"Mean monthly change in the maximum-Sharpe weights: {turn:.1%} of capital.",
    )
    for i, (ww, name) in enumerate(((w, "Maximum Sharpe"), (rp, "Risk parity"))):
        ax = fig.add_axes((0.07 + 0.46 * i, 0.17, 0.42, 0.61))
        ax.stackplot(ww.index, *[100 * ww[c] for c in ww], colors=[COL[c] for c in ww], labels=list(ww.columns), alpha=0.9)
        ax.set_ylim(0, 100)
        tidy(ax, title=name, ylabel="weight, %" if i == 0 else None)
        if i == 1:
            fig.legend(
                *ax.get_legend_handles_labels(),
                loc="lower center",
                ncol=6,
                fontsize=9,
                bbox_to_anchor=(0.5, 0.045),
                frameon=False,
            )
    caption(fig, SRC)
    return fig


def timing() -> Figure:
    t = _timing()
    fm, eq = _fmom()
    fig = new_figure(14.5, 6.4)
    title_block(
        fig,
        f"Volatility timing works for momentum (Sharpe {t.loc['UMD', 'static']:.2f} to {t.loc['UMD', 'vol_scaled']:.2f}); factor momentum does not beat equal weights ({_sr(fm):.2f} vs {_sr(eq):.2f})",
        "Left: Sharpe ratio of each factor held constantly and scaled each month by its target over trailing six-month volatility (leverage capped at 3). "
        f"Right: long a factor after a positive past 12-month return, short after a negative one (Ehsani-Linnainmaa), against holding all five; difference t {R.t_stat(fm - eq):.2f}.",
    )
    ax = fig.add_axes((0.07, 0.13, 0.55, 0.65))
    x = np.arange(len(t))
    ax.bar(x - 0.2, t["static"], 0.4, color=PALETTE["muted"], label="static")
    ax.bar(x + 0.2, t["vol_scaled"], 0.4, color=PALETTE["blue"], label="volatility-scaled")
    for i, f in enumerate(t.index):
        ax.text(i + 0.2, max(t.loc[f, "vol_scaled"], 0) + 0.03, f"t {t.loc[f, 't_diff']:+.1f}", ha="center", fontsize=8)
    ax.set_xticks(x, t.index)
    ax.axhline(0, color=PALETTE["ink"], lw=0.7)
    tidy(ax, ylabel="Sharpe ratio")
    ax.legend(loc="upper right")
    a2 = fig.add_axes((0.69, 0.13, 0.28, 0.65))
    for s, col, lab in ((eq, PALETTE["ink"], "equal weight, five factors"), (fm, PALETTE["teal"], "factor momentum")):
        a2.plot(s.index, (1 + s).cumprod(), color=col, lw=1.8, label=lab)
    _plain_log(a2)
    tidy(a2, ylabel="growth of one pound (log)")
    a2.legend(loc="upper left", fontsize=8)
    caption(fig, SRC + " Label: Newey-West t of the monthly difference, timed minus static.")
    return fig


def value_spread() -> Figure:
    from .foundation import _panel

    hml = _panel()["HML"].dropna()
    sp = R.value_spread_proxy(hml)
    fwd = pd.concat([hml.shift(-k) for k in range(1, 37)], axis=1).sum(axis=1, min_count=36) / 3
    d = pd.concat({"sp": sp, "fwd": fwd}, axis=1).dropna()
    corr = d.corr().iloc[0, 1]
    oos = {h: R.r2_oos(f) for h, f in _spread().items()}
    fig = new_figure(14.5, 6.4)
    title_block(
        fig,
        f"The value-spread proxy fails out of sample: R-squared {oos[1]:.2%} at 1 month, {oos[12]:.1%} at 12, {oos[36]:.1%} at 36",
        f"Proxy: minus HML's log return over the past five years (high when value has lagged, so value stocks have cheapened). In sample its correlation with the next three years' HML "
        f"return is {corr:.2f} ({len(d)} overlapping months); expanding-window regressions forecasting out of sample lose to the historical mean.",
    )
    ax = fig.add_axes((0.07, 0.13, 0.5, 0.65))
    ax.scatter(d["sp"], 100 * d["fwd"], s=10, color=PALETTE["blue"], alpha=0.5)
    b = np.polyfit(d["sp"], d["fwd"], 1)
    xs = np.linspace(d["sp"].min(), d["sp"].max(), 10)
    ax.plot(xs, 100 * np.polyval(b, xs), color=PALETTE["ink"], lw=1.2)
    ax.axhline(0, color=PALETTE["muted"], lw=0.6)
    tidy(ax, xlabel="spread proxy (minus five-year HML log return)", ylabel="HML over the next three years, % a year")
    a2 = fig.add_axes((0.65, 0.13, 0.32, 0.65))
    a2.bar(["1 month", "12 months", "36 months"], [100 * oos[h] for h in (1, 12, 36)], color=PALETTE["slate"], width=0.55)
    a2.axhline(0, color=PALETTE["ink"], lw=0.7)
    tidy(a2, ylabel="out-of-sample R-squared, %")
    caption(
        fig,
        "AQR UK HML in sterling, July 1988 onwards; forecasts start after ten years of data. No book values are available (ADR 0015).",
    )
    return fig


def tstats() -> Figure:
    led = _ledger().sort_values("t").reset_index(drop=True)
    n = len(led)
    bonf = norm.isf(0.025 / n)
    groups = list(dict.fromkeys(_ledger()["group"]))
    gcol = dict(
        zip(
            groups,
            (PALETTE["blue"], PALETTE["slate"], PALETTE["teal"], PALETTE["violet"], PALETTE["ink"], PALETTE["green"]),
            strict=True,
        )
    )
    fig = new_figure(14.5, 6.6)
    title_block(
        fig,
        f"{n} strategies tested in this project: {(led['t'].abs() > 1.96).sum()} clear the usual t of 1.96, {(led['t'].abs() > R.HLZ).sum()} clear Harvey-Liu-Zhu's 3.0, "
        f"{(led['holm'] < 0.05).sum()} survive Holm",
        f"Newey-West t of each strategy's mean monthly return over its own sample, sorted. Bonferroni threshold for {n} tests at 5%: {bonf:.2f}. "
        f"Benjamini-Hochberg-Yekutieli keeps {(led['bhy'] < 0.05).sum()}. The strategies overlap heavily, so these corrections are conservative.",
    )
    ax = fig.add_axes((0.07, 0.13, 0.9, 0.67))
    ax.bar(np.arange(n), led["t"], color=[gcol[g] for g in led["group"]], width=0.85)
    for lvl, lab, ls in ((1.96, "1.96", ":"), (R.HLZ, "3.0 (HLZ)", "--"), (bonf, f"{bonf:.2f} (Bonferroni)", "-")):
        ax.axhline(lvl, color=PALETTE["accent"] if lvl == R.HLZ else PALETTE["muted"], lw=1.0, ls=ls)
        ax.text(1, lvl + 0.08, lab, fontsize=8, color=PALETTE["ink"])
    ax.axhline(0, color=PALETTE["ink"], lw=0.6)
    from matplotlib.patches import Patch

    ax.legend(
        handles=[Patch(color=gcol[g], label=g) for g in groups], loc="upper left", ncol=2, fontsize=8, bbox_to_anchor=(0.1, 1.0)
    )
    ax.set_xticks([])
    tidy(ax, xlabel="strategies, sorted by t", ylabel="Newey-West t-statistic")
    caption(
        fig,
        "Factors over their full samples; Day 2 grid 2001-2026 (survivors); Day 4 grid 1975-2026; Day 13 portfolios 2011-2026 before costs; Day 14 combinations and timing 1993-2026.",
    )
    return fig


def deflated() -> Figure:
    d = _deflated()
    led = _ledger()
    ns = np.unique(np.round(np.logspace(0, 3, 60)).astype(int))
    fig = new_figure(14.5, 6.4)
    short = dict(
        zip(d.index, ("UMD", "the equal-weight mix", "the best TSMOM", "the best J x K", "the random forest"), strict=True)
    )
    passed = [short[k] for k in d.index[d["dsr"] > 0.95]]
    failed = [f"{short[k]} ({d.loc[k, 'dsr']:.2f})" for k in d.index[d["dsr"] <= 0.95]]
    title_block(
        fig,
        f"Deflated for {len(led)} trials: {', '.join(passed) or 'nothing'} pass at 95%; "
        + (" and ".join(failed) + " do not" if failed else "all pass"),
        "Probability that the true Sharpe ratio beats the best of N independent worthless trials of the same length (Bailey-Lopez de Prado), allowing for skewness and kurtosis. "
        f"With N = {len(led)} the bar ranges from {d['threshold'].min():.2f} (longest sample) to {d['threshold'].max():.2f} (shortest).",
    )
    ax = fig.add_axes((0.07, 0.13, 0.9, 0.67))
    cols = (PALETTE["green"], PALETTE["ink"], PALETTE["teal"], PALETTE["blue"], PALETTE["violet"])
    for (name, s), col in zip(_headline().items(), cols, strict=True):
        v = s.dropna().to_numpy(dtype=np.float64)
        sr = v.mean() / v.std(ddof=1)
        z = (v - v.mean()) / v.std()
        sk, ku = float(np.mean(z**3)), float(np.mean(z**4))
        p = [R.probabilistic_sharpe(sr, R.expected_max_sharpe(int(n), 1 / (v.size - 1)), v.size, sk, ku) for n in ns]
        ax.plot(ns, p, color=col, lw=1.8, label=f"{name}: Sharpe {d.loc[name, 'sharpe']:.2f}, DSR {d.loc[name, 'dsr']:.2f}")
    ax.axhline(0.95, color=PALETTE["muted"], lw=0.8, ls="--")
    ax.axvline(len(led), color=PALETTE["accent"], lw=1.0)
    ax.text(len(led) * 1.05, 0.03, f"N = {len(led)}", fontsize=9)
    ax.set_xscale("log")
    tidy(ax, xlabel="number of independent trials N (log)", ylabel="deflated Sharpe ratio (probability)")
    ax.legend(loc="lower left", fontsize=8)
    caption(
        fig,
        "Independent trials overstate N for overlapping strategies, which makes the test conservative; it says nothing about the survivor sample behind the J x K and ML results.",
    )
    return fig


def pbo() -> Figure:
    res = _pbo()
    fig = new_figure(14.5, 6.0)
    title_block(
        fig,
        "Probability of backtest overfitting: " + ", ".join(f"{k.split(':')[0]} {v.pbo:.0%}" for k, v in res.items()),
        "Combinatorially symmetric cross-validation: months cut into 16 blocks, every choice of 8 as in-sample (12,870 splits). Logit of the out-of-sample rank of the in-sample winner; "
        "below zero means it fell under the out-of-sample median. PBO is the share of splits below zero.",
    )
    for i, (k, v) in enumerate(res.items()):
        ax = fig.add_axes((0.06 + 0.32 * i, 0.13, 0.27, 0.62))
        bins = np.linspace(min(-4.0, float(v.logits.min())), max(4.0, float(v.logits.max())), 30)
        ax.hist(v.logits[v.logits <= 0], bins=bins, color=PALETTE["red"], alpha=0.8)
        ax.hist(v.logits[v.logits > 0], bins=bins, color=PALETTE["blue"], alpha=0.8)
        ax.axvline(0, color=PALETTE["ink"], lw=0.8)
        n = UNIVERSES[k]().shape
        tidy(
            ax,
            title=f"{k}\n{n[1]} strategies, {n[0]} months, PBO {v.pbo:.0%}",
            xlabel="logit of OOS rank",
            ylabel="splits" if i == 0 else None,
        )
    caption(
        fig,
        "Day 2 grid 2001-2026 (survivors, before costs); Day 4 grid 1975-2026; Day 13 portfolios net of the Day 9 cost model, 2011-2026.",
    )
    return fig


def degradation() -> Figure:
    res = _pbo()
    fig = new_figure(14.5, 6.0)
    title_block(
        fig,
        "Selection haircut: the in-sample winner's Sharpe falls from "
        + ", ".join(f"{v.is_best.mean():.2f} to {v.oos_of_best.mean():.2f} ({k.split(':')[0]})" for k, v in res.items()),
        "Each dot is one of 12,870 CSCV splits: the annualised Sharpe ratio of the best strategy on its in-sample half against the same strategy on the other half. "
        "The downward slope is partly mechanical (the halves share one full-sample mean), so the gap between the averages is the measure of selection.",
    )
    for i, (k, v) in enumerate(res.items()):
        ax = fig.add_axes((0.06 + 0.32 * i, 0.13, 0.27, 0.62))
        ax.scatter(v.is_best, v.oos_of_best, s=3, color=PALETTE["blue"], alpha=0.15)
        b = np.polyfit(v.is_best, v.oos_of_best, 1)
        xs = np.linspace(v.is_best.min(), v.is_best.max(), 10)
        ax.plot(xs, np.polyval(b, xs), color=PALETTE["ink"], lw=1.2)
        ax.axhline(0, color=PALETTE["muted"], lw=0.6)
        tidy(ax, title=k, xlabel="in-sample Sharpe of the winner", ylabel="out-of-sample Sharpe" if i == 0 else None)
    caption(fig, "Stripes are individual strategies chosen in many splits. Line: least-squares fit across splits.")
    return fig


def reality() -> Figure:
    res = _rc()
    fig = new_figure(14.5, 6.0)
    title_block(
        fig,
        "Does the best strategy beat zero after the search? White p-values "
        + ", ".join(f"{k.split(':')[0]} {v.white_p:.3f}" for k, v in res.items()),
        "Bootstrap distribution of the best strategy's scaled mean return when every strategy is centred on zero (stationary bootstrap, mean block 6 months, "
        f"{REPS} draws), with the observed value. Hansen's SPA p-values: "
        + ", ".join(f"{k.split(':')[0]} {v.spa_p:.3f}" for k, v in res.items())
        + ".",
    )
    for i, (k, v) in enumerate(res.items()):
        ax = fig.add_axes((0.06 + 0.32 * i, 0.13, 0.27, 0.62))
        ax.hist(v.null_max, bins=40, color=PALETTE["muted"])
        ax.axvline(v.statistic, color=PALETTE["accent"], lw=1.6)
        tidy(ax, title=k, xlabel="max over strategies of sqrt(T) x mean", ylabel="draws" if i == 0 else None)
    caption(
        fig,
        "H0: no strategy in the set has a positive expected return. The reality check guards against the search but not against the survivor sample.",
    )
    return fig


def tables() -> dict[str, pd.DataFrame]:
    f = _f()
    c = _combo_frame()
    single = pd.DataFrame(
        {
            k: {"mean": 12 * f[k].mean(), "vol": np.sqrt(12) * f[k].std(), "sharpe": _sr(f[k]), "t": R.t_stat(f[k])}
            for k in FACTORS
        }
    ).T
    comb = pd.DataFrame(
        {
            k: {
                "mean": 12 * c[k].mean(),
                "vol": np.sqrt(12) * c[k].std(),
                "sharpe": _sr(c[k]),
                "t": R.t_stat(c[k]),
                "max_dd_10vol": stats.max_drawdown((0.10 / (np.sqrt(12) * c[k].std()) * c[k]).to_numpy()),
            }
            for k in c
        }
    ).T
    led = _ledger()
    summary = led.groupby("group", sort=False).agg(
        strategies=("name", "size"),
        median_sharpe=("sharpe", "median"),
        t_above_196=("t", lambda t: int((t.abs() > 1.96).sum())),
        t_above_3=("t", lambda t: int((t.abs() > R.HLZ).sum())),
        holm=("holm", lambda p: int((p < 0.05).sum())),
        bhy=("bhy", lambda p: int((p < 0.05).sum())),
    )
    tests = pd.DataFrame(
        {
            k: {
                "strategies": UNIVERSES[k]().shape[1],
                "months": UNIVERSES[k]().shape[0],
                "best": _best(UNIVERSES[k]()),
                "best_sharpe": float((UNIVERSES[k]().mean() / UNIVERSES[k]().std()).max() * np.sqrt(12)),
                "pbo": _pbo()[k].pbo,
                "white_p": _rc()[k].white_p,
                "spa_p": _rc()[k].spa_p,
            }
            for k in UNIVERSES
        }
    ).T
    spread = pd.DataFrame({h: {"months": len(v), "r2_oos": R.r2_oos(v)} for h, v in _spread().items()}).T
    return {
        "factors": single,
        "combinations": comb,
        "timing": _timing(),
        "spread": spread,
        "ledger": summary,
        "overfitting": tests,
        "deflated": _deflated(),
    }
