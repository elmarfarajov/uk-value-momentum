"""Validation suite: every statistic and every data step held to an independent method or a published number.

``ukf validate`` runs it; ``ukf validate --out docs/VALIDATION.md`` records it. Checks that need the
local raw data are reported as SKIP where it is absent (in CI), never silently dropped.
"""

from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
import pandas as pd

from . import analysis, industry, momentum, stats, survivorship
from . import costs as tc
from . import crashes as cr
from . import lostdecade as ld
from . import pricing as pr
from . import quality as qm
from . import tsmom as tsm
from .data import store

Result = tuple[str, str, str, bool | None]  # reference, result, error, passed (None: skipped)


@dataclass
class Check:
    area: str
    check: str
    reference: str
    result: str
    error: str
    status: str
    seconds: float


def _ar1(n: int, phi: float, mu: float, sigma: float, rng: np.random.Generator) -> np.ndarray:
    e = rng.normal(0.0, sigma, n + 200)
    x = np.empty_like(e)
    x[0] = 0.0
    for t in range(1, e.size):
        x[t] = phi * x[t - 1] + e[t]
    return np.asarray(mu + x[200:])


def run_validation(fast: bool = False) -> pd.DataFrame:
    checks: list[Check] = []

    def add(area: str, name: str, fn: Callable[[], Result]) -> None:
        start = time.perf_counter()
        reference, result, error, passed = fn()
        status = "SKIP" if passed is None else ("PASS" if passed else "FAIL")
        checks.append(Check(area, name, reference, result, error, status, time.perf_counter() - start))

    def nw_vs_statsmodels() -> Result:
        try:
            import statsmodels.api as sm
        except ImportError:  # statsmodels is a development extra, not a dependency of the wheel
            return "statsmodels OLS on a constant, HAC (Bartlett) errors", "needs statsmodels", "-", None

        rng = np.random.default_rng(1)
        worst = 0.0
        for phi in (0.0, 0.2, 0.5):
            x = _ar1(500, phi, 0.005, 0.04, rng)
            lags = stats.nw_lags(x.size)
            fit = sm.OLS(x, np.ones_like(x)).fit(cov_type="HAC", cov_kwds={"maxlags": lags, "use_correction": False})
            worst = max(worst, abs(stats.nw_tstat(x, lags) - float(fit.tvalues[0])))
        return "statsmodels OLS on a constant, HAC (Bartlett) errors", "AR(1) phi = 0, 0.2, 0.5", f"{worst:.1e}", worst < 1e-8

    def sharpe_se_monte_carlo() -> Result:
        rng = np.random.default_rng(2)
        n, sims = 480, 1000 if fast else 4000
        draws = rng.normal(0.006, 0.04, (sims, n))
        estimates = np.sqrt(12) * draws.mean(axis=1) / draws.std(axis=1, ddof=1)
        empirical = float(estimates.std())
        lo = float(np.mean([stats.sharpe_se(d) for d in draws[:200]]))
        gap = abs(lo / empirical - 1)
        return (
            "Monte Carlo spread of the Sharpe ratio, i.i.d. normal",
            f"Lo SE {lo:.4f}, simulated {empirical:.4f}",
            f"{100 * gap:.1f}%",
            gap < 0.08,
        )

    def bootstrap_coverage() -> Result:
        rng = np.random.default_rng(3)
        sims, reps = (60, 200) if fast else (200, 400)
        mu, hits = 0.005, 0
        for k in range(sims):
            x = _ar1(300, 0.3, mu, 0.04, rng)
            boot = stats.stationary_bootstrap(x, lambda v: float(v.mean()), reps=reps, seed=k)
            lo, hi = np.percentile(boot, [2.5, 97.5])
            hits += lo <= mu <= hi
        rate = hits / sims
        return (
            "true mean of an AR(1), phi = 0.3",
            f"{sims} samples, nominal 95%",
            f"coverage {100 * rate:.0f}%",
            0.85 <= rate <= 0.99,
        )

    def drawdown_brute_force() -> Result:
        rng = np.random.default_rng(4)
        worst = 0.0
        for _ in range(50):
            x = rng.normal(0.004, 0.05, 240)
            w = np.concatenate([[1.0], np.cumprod(1 + x)])
            brute = max(1 - w[j] / w[: j + 1].max() for j in range(w.size))
            worst = max(worst, abs(stats.max_drawdown(x) - brute))
        return "brute force over every peak and trough", "50 random paths", f"{worst:.1e}", worst < 1e-12

    def unit_flips() -> Result:
        rng = np.random.default_rng(5)
        n = 300
        clean = pd.DataFrame(np.exp(np.cumsum(rng.normal(0.006, 0.08, (n, 40)), axis=0)) * 100.0)
        flipped = clean.copy()
        for j in range(10):
            months = rng.choice(np.arange(10, n), size=5, replace=False)
            factor = 100.0 if j % 2 else 10.0
            flipped.iloc[months, j] = flipped.iloc[months, j] / factor
        result = survivorship.clean(flipped)
        caught = set(result.excluded) == {str(j) for j in range(10)}
        false = survivorship.clean(clean).excluded
        return (
            "series with injected x10 and x100 flips",
            f"flagged {len(result.excluded)} of 10 corrupted; {len(false)} of 40 clean flagged",
            "exact" if caught and not false else "mismatch",
            caught and not false,
        )

    def no_look_ahead() -> Result:
        rng = np.random.default_rng(6)
        ret = pd.DataFrame(rng.normal(0, 0.05, (60, 5)))
        sig = survivorship.momentum_signal(ret)
        t = 30
        expected = np.expm1(np.log1p(ret.iloc[t - 12 : t - 1]).sum())
        gap = float(np.max(np.abs(sig.iloc[t] - expected)))
        later = ret.copy()
        later.iloc[t:] = 9.9  # changing returns from month t onwards must not change the signal at t
        unchanged = np.allclose(survivorship.momentum_signal(later).iloc[t], sig.iloc[t])
        return (
            "signal at t = return from t-12 to t-2",
            "synthetic returns, future perturbed",
            f"{gap:.1e}",
            gap < 1e-12 and unchanged,
        )

    def exeter_market_reproduces_paper() -> Result:
        if not store.available(["exeter_monthlyfactors.zip"]):
            return "Gregory, Tharyan and Christidis (2013), Table 1", "needs local data", "-", None
        from .gallery.foundation import PUBLISHED, exeter_moments

        ours = exeter_moments()["RMRF"]
        gaps = [abs(round(o, 2) - p) for o, p in zip(ours, PUBLISHED["RMRF"], strict=True)]
        return (
            "GTC (2013) Table 1, Oct 1980 - Dec 2010: market 0.51, 4.67, -1.00, 6.50",
            f"files: {ours[0]:.2f}, {ours[1]:.2f}, {ours[2]:.2f}, {ours[3]:.2f}",
            f"max {max(gaps):.2f} at the printed precision",
            max(gaps) <= 0.011,
        )

    def sterling_conversion() -> Result:
        if not store.available(["aqr_qmj_monthly.xlsx", "exeter_monthlyfactors.zip", "fred_gbpusd.csv", "fred_uk_rate.csv"]):
            return "Exeter's sterling market", "needs local data", "-", None
        from . import panel
        from .data import aqr, exeter, fred

        p = panel.build()
        j = p[["MKT", "EX_RMRF"]].dropna()
        converted = float(j["MKT"].corr(j["EX_RMRF"]))
        raw = pd.concat(
            [aqr.uk()["MKT"], exeter.factors()["RMRF"], fred.gbpusd().pct_change().rename("FX")], axis=1, sort=True
        ).dropna()
        slope = float(np.polyfit(raw["FX"], raw["MKT"] - raw["RMRF"], 1)[0])
        return (
            "Exeter's market in sterling; the unconverted gap loads 1:1 on GBP/USD",
            f"converted correlation {converted:.4f}; FX loading of the gap {slope:.3f}",
            f"{abs(slope - 1):.3f} from one",
            converted > 0.99 and abs(slope - 1) < 0.05,
        )

    def sources_agree_on_momentum() -> Result:
        if not store.available(["aqr_qmj_monthly.xlsx", "exeter_monthlyfactors.zip"]):
            return "Exeter UMD", "needs local data", "-", None
        from . import panel

        j = panel.build()[["UMD", "EX_UMD"]].dropna()
        c = float(j["UMD"].corr(j["EX_UMD"]))
        return (
            "Exeter's UMD, built from different data",
            f"{j.index[0]:%Y-%m} to {j.index[-1]:%Y-%m}",
            f"correlation {c:.3f}",
            c > 0.9,
        )

    def regression_vs_statsmodels() -> Result:
        try:
            import statsmodels.api as sm
        except ImportError:
            return "statsmodels OLS, HAC (Bartlett) errors", "needs statsmodels", "-", None
        rng = np.random.default_rng(7)
        x = pd.DataFrame(rng.normal(0, 0.04, (480, 3)), columns=["a", "b", "c"])
        y = pd.Series(0.004 + x @ np.array([0.3, -0.5, 0.1]) + _ar1(480, 0.3, 0.0, 0.02, rng))
        ours = analysis.regress(y, x)
        fit = sm.OLS(y, sm.add_constant(x)).fit(cov_type="HAC", cov_kwds={"maxlags": stats.nw_lags(480), "use_correction": False})
        gap = float(max(np.max(np.abs(ours.coef - fit.params.to_numpy())), np.max(np.abs(ours.tstat - fit.tvalues.to_numpy()))))
        return "statsmodels OLS with three regressors, HAC errors", "coefficients and t-statistics", f"{gap:.1e}", gap < 1e-8

    def acf_vs_statsmodels() -> Result:
        try:
            from statsmodels.tsa.stattools import acf as sm_acf
        except ImportError:
            return "statsmodels acf", "needs statsmodels", "-", None
        x = pd.Series(_ar1(600, 0.4, 0.0, 0.03, np.random.default_rng(8)))
        gap = float(np.max(np.abs(analysis.acf(x, 24).to_numpy() - sm_acf(x, nlags=24, fft=False)[1:])))
        return "statsmodels acf, lags 1-24", "AR(1) phi = 0.4", f"{gap:.1e}", gap < 1e-12

    def tangency_vs_grid() -> Result:
        rng = np.random.default_rng(9)
        z = rng.multivariate_normal([0.003, 0.006], [[0.0016, -0.0009], [-0.0009, 0.0020]], 600)
        a, b = pd.Series(z[:, 0]), pd.Series(z[:, 1])
        w = analysis.tangency_weight(a, b)
        grid = analysis.mix_frontier(a, b, np.linspace(0, 1, 10001))
        best = float(grid.index.to_numpy()[int(np.argmax(grid["sharpe"].to_numpy()))])
        return (
            "brute-force search over 10,001 weights",
            f"closed form {w:.4f}, search {best:.4f}",
            f"{abs(w - best):.1e}",
            abs(w - best) < 2e-4,
        )

    def exeter_factors_rebuild() -> Result:
        names = ["exeter_monthlyfactors.zip", "exeter_6ports_size_bm.zip", "exeter_6ports_size_mom.zip"]
        if not store.available(names):
            return "Exeter's six 2x3 portfolios", "needs local data", "-", None
        from .data import exeter

        f = exeter.factors()
        gaps = []
        for kind, ports in (("HML", "6ports_size_bm"), ("SMB", "6ports_size_bm"), ("UMD", "6ports_size_mom")):
            rebuilt = analysis.rebuild_factor(exeter.portfolios(ports), kind)
            j = pd.concat([rebuilt, f[kind]], axis=1).dropna()
            gaps.append(float((j.iloc[:, 0] - j.iloc[:, 1]).abs().max()))
        return (
            "HML, SMB and UMD rebuilt from the six portfolios",
            f"max monthly gap HML {gaps[0]:.1e}, SMB {gaps[1]:.1e}, UMD {gaps[2]:.1e}",
            f"{max(gaps):.1e}",
            max(gaps) < 1e-6,
        )

    def jt_vs_brute_force() -> Result:
        rng = np.random.default_rng(31)
        ret = pd.DataFrame(rng.normal(0.01, 0.08, (80, 60)), index=pd.date_range("2000-01-31", periods=80, freq="ME"))
        ret.iloc[5:15, 3] = np.nan  # a stock missing for a while
        j, k, skip = 6, 3, 1
        fast_ = momentum.jt(ret, j, k, skip).wml
        r = ret.to_numpy()
        n = r.shape[0]
        sig = np.full_like(r, np.nan)
        for h in range(n):
            lo, hi = h - j - skip, h - skip  # months lo .. hi - 1
            if lo >= 0:
                window = r[lo:hi]
                ok = np.isfinite(window).all(axis=0)
                sig[h, ok] = np.prod(1 + window[:, ok], axis=0) - 1
        slow = np.full(n, np.nan)
        for m in range(n):
            spreads = []
            for c in range(m - k + 1, m + 1):
                if c < 0 or np.isfinite(sig[c]).sum() < 30:
                    break
                s_ = sig[c]
                ranks = pd.Series(s_).rank(pct=True).to_numpy()
                win = ranks > 0.9
                lose = ranks <= 0.1
                rw, rl = r[m][win], r[m][lose]
                spreads.append(np.nanmean(rw) - np.nanmean(rl))
            if len(spreads) == k:
                slow[m] = float(np.mean(spreads))
        gap = float(np.nanmax(np.abs(fast_.to_numpy() - slow)))
        same = bool(np.array_equal(np.isfinite(fast_.to_numpy()), np.isfinite(slow)))
        return (
            "a loop over cohorts and months, written separately",
            "J = 6, K = 3, 60 stocks, 80 months",
            f"{gap:.1e}",
            gap < 1e-12 and same,
        )

    def residual_vs_statsmodels() -> Result:
        try:
            import statsmodels.api as sm
        except ImportError:
            return "statsmodels OLS residuals", "needs statsmodels", "-", None
        rng = np.random.default_rng(32)
        idx = pd.date_range("2000-01-31", periods=60, freq="ME")
        fac = pd.DataFrame(rng.normal(0, 0.04, (60, 3)), index=idx, columns=["m", "s", "v"])
        ret = pd.DataFrame(fac.to_numpy() @ rng.normal(1, 0.5, (3, 5)) + rng.normal(0, 0.05, (60, 5)), index=idx)
        sig = momentum.residual_signal(ret, fac, window=36, j=11, skip=1)
        h = 50
        y = ret.iloc[h - 36 : h, 2]
        fit = sm.OLS(y.to_numpy(), sm.add_constant(fac.iloc[h - 36 : h].to_numpy())).fit()
        form = fit.resid[36 - 12 : 36 - 1]
        expected = form.sum() / form.std(ddof=1)
        gap = abs(float(sig.to_numpy()[h, 2]) - expected)
        return "statsmodels OLS on the same 36 months, residuals t-12 to t-2", "one stock, one month", f"{gap:.1e}", gap < 1e-10

    def signals_no_look_ahead() -> Result:
        rng = np.random.default_rng(33)
        idx = pd.date_range("2000-01-31", periods=60, freq="ME")
        ret = pd.DataFrame(rng.normal(0.01, 0.06, (60, 8)), index=idx)
        mkt = pd.Series(rng.normal(0.006, 0.04, 60), index=idx)
        t = 40
        later = ret.copy()
        later.iloc[t:] = 0.5
        mlater = mkt.copy()
        mlater.iloc[t:] = -0.5
        same = [
            np.allclose(momentum.formation_return(ret, 11, 1).iloc[t], momentum.formation_return(later, 11, 1).iloc[t]),
            np.allclose(momentum.high_ratio(ret).iloc[t], momentum.high_ratio(later).iloc[t]),
        ]
        past = pd.Series(np.log1p(mkt.to_numpy()), index=idx).rolling(24).sum().shift(1)
        past_l = pd.Series(np.log1p(mlater.to_numpy()), index=idx).rolling(24).sum().shift(1)
        same.append(bool(np.isclose(past.iloc[t], past_l.iloc[t])))
        return (
            "signals at t unchanged when months t onwards change",
            "12-1, 52-week high, market state",
            f"{sum(same)}/3 unchanged",
            all(same),
        )

    def event_time_identity() -> Result:
        rng = np.random.default_rng(34)
        ret = pd.DataFrame(rng.normal(0.01, 0.08, (90, 50)), index=pd.date_range("2000-01-31", periods=90, freq="ME"))
        sig = momentum.formation_return(ret, 11, 1)
        e = momentum.event_time(ret, sig, horizon=1)
        k1 = momentum.overlapping(ret, sig, 1).wml.dropna()
        gap = abs(float(e["mean"].to_numpy()[0]) - float(k1.mean()))
        return "event time, month 1 = the K = 1 strategy's mean", "50 stocks, 90 months", f"{gap:.1e}", gap < 1e-12

    def stock_returns_clean() -> Result:
        if not store.available(["yahoo_ftse350_monthly.csv"]):
            return "pooled autocorrelation of monthly stock returns", "needs local data", "-", None
        from .data import yahoo

        ret = survivorship.clean(yahoo.prices(), pd.Timestamp("2026-09-30")).returns
        rho = []
        for lag in (1, 2, 3):
            j_ = pd.concat([ret.shift(lag).stack(), ret.stack()], axis=1).dropna()
            rho.append(float(j_.corr().iloc[0, 1]))
        worst = max(abs(x) for x in rho)
        return (
            "real monthly returns are close to serially uncorrelated (Yahoo's monthly bars gave -0.14 and +0.32)",
            f"lags 1-3: {rho[0]:+.3f}, {rho[1]:+.3f}, {rho[2]:+.3f}",
            f"max {worst:.3f}",
            worst < 0.05,
        )

    def unit_flip_pairs() -> Result:
        rng = np.random.default_rng(35)
        n = 200
        prices = pd.DataFrame(np.exp(np.cumsum(rng.normal(0.006, 0.07, (n, 30)), axis=0)) * 100.0)
        for c in range(5):  # five-fold unit flips lasting a few months, then reversing
            start = int(rng.integers(20, 150))
            prices.iloc[start : start + int(rng.integers(1, 30)), c] *= 5.0
        prices.iloc[100:, 10] *= 0.25  # a genuine 75% crash that never recovers
        prices.iloc[60:, 11] *= 2.8  # a genuine near-tripling that holds
        cleaned = survivorship.clean(prices)
        caught = {str(i) for i in range(5)} <= set(cleaned.excluded)
        kept = not ({"10", "11"} & set(cleaned.excluded))
        return (
            "five-fold flips that reverse are dropped; a lasting crash and rally are kept",
            f"excluded {cleaned.excluded}",
            "exact" if caught and kept else "mismatch",
            caught and kept,
        )

    def _toy() -> tuple[pd.DataFrame, pd.Series]:
        rng = np.random.default_rng(41)
        idx = pd.date_range("2000-01-31", periods=60, freq="ME")
        ret = pd.DataFrame(rng.normal(0.01, 0.06, (60, 40)), index=idx, columns=[f"s{i}" for i in range(40)])
        ret.iloc[:10, :3] = np.nan
        grp = pd.Series([f"g{i % 5}" for i in range(40)], index=ret.columns)
        return ret, grp

    def industry_returns_brute() -> Result:
        ret, grp = _toy()
        ir, _ = industry.industry_returns(ret, grp, min_members=1)
        gap = max(
            float(np.nanmax(np.abs(ir[g].to_numpy() - ret[grp.index[grp == g]].mean(axis=1).to_numpy()))) for g in ir.columns
        )
        return "industry return = mean of its members each month", "40 stocks, 5 groups, gaps", f"{gap:.1e}", gap < 1e-14

    def neutral_sums_to_zero() -> Result:
        ret, grp = _toy()
        n = industry.neutral_signal(ret, grp)
        sums = n.T.groupby(grp.to_numpy()).sum(min_count=1).T
        gap = float(np.nanmax(np.abs(sums.to_numpy())))
        return "industry-neutral signals sum to zero within each industry", "every month and group", f"{gap:.1e}", gap < 1e-12

    def fama_macbeth_vs_ols() -> Result:
        try:
            import statsmodels.api as sm
        except ImportError:
            return "statsmodels OLS each month", "needs statsmodels", "-", None
        ret, grp = _toy()
        own = momentum.formation_return(ret, 6, 1)
        fm = industry.fama_macbeth(ret, {"own": own}, min_stocks=10)
        date = fm.coef.index[5]
        d = pd.concat([ret.loc[date].rename("y"), own.loc[date].rename("x")], axis=1).dropna()
        x = (d["x"] - d["x"].mean()) / d["x"].std(ddof=0)
        ols = float(sm.OLS(d["y"].to_numpy(), sm.add_constant(x.to_numpy())).fit().params[1])
        gap = abs(float(fm.coef.loc[date, "own"]) - ols)
        return "Fama-MacBeth monthly slope = OLS on the standardised signal", "one cross-section", f"{gap:.1e}", gap < 1e-12

    def placebo_keeps_sizes() -> Result:
        _, grp = _toy()
        same = all(
            industry.random_groups(grp, k).value_counts().sort_index().equals(grp.value_counts().sort_index()) for k in range(20)
        )
        moved = float(np.mean([(industry.random_groups(grp, k) != grp).mean() for k in range(20)]))
        return "random groupings keep every group's size", "20 draws", f"{100 * moved:.0f}% of stocks moved", same and moved > 0.5

    def gilt_against_cash_flows() -> Result:
        # with 10 + 1/12 years at purchase, 20 whole coupons remain after a month: price = explicit sum of cash flows
        y = pd.Series([0.05, 0.05, 0.062, 0.031, 0.031])
        r = tsm.gilt_returns(y, maturity=10.0 + 1.0 / 12.0)
        worst = 0.0
        for t in range(1, len(y)):
            c, h = y[t - 1] / 2.0, y[t] / 2.0
            price = sum(c * (1 + h) ** -k for k in range(1, 21)) + (1 + h) ** -20
            worst = max(worst, abs(r.iloc[t - 1] - (price - 1 + y[t - 1] / 12.0)))
        flat = abs(r.iloc[0] - 0.05 / 12.0)
        return (
            "par-bond price against the sum of its cash flows; flat yield earns y/12",
            "4 months",
            f"{max(worst, flat):.1e}",
            max(worst, flat) < 1e-12,
        )

    def vol_target_hit() -> Result:
        # assets with 10% to 40% volatility end up with equal risk; the level overshoots the 10% target a little,
        # because 1 / (a short EWMA estimate) is biased upwards (Jensen's inequality)
        rng = np.random.default_rng(31)
        idx = pd.date_range("1950-01-31", periods=900, freq="ME")
        vols = np.array([0.1, 0.2, 0.3, 0.4])
        r = pd.DataFrame(rng.normal(0.0, 1.0, (900, 4)) * vols / np.sqrt(12), index=idx)
        realised = np.sqrt(12) * tsm.tsmom(r).by_asset.iloc[24:].std().to_numpy()
        spread = float(realised.max() / realised.min())
        return (
            "scaled positions carry equal risk whatever the asset's volatility",
            f"10-40% volatility -> {100 * realised.min():.1f}-{100 * realised.max():.1f}% (target 10%)",
            f"max/min {spread:.3f}",
            spread < 1.08 and 0.09 < realised.mean() < 0.135,
        )

    def planted_trend_found() -> Result:
        rng = np.random.default_rng(32)
        idx = pd.date_range("1950-01-31", periods=900, freq="ME")
        mu = np.zeros((900, 3))
        for t in range(1, 900):
            mu[t] = 0.97 * mu[t - 1] + rng.normal(0, 0.004, 3)
        trend = pd.DataFrame(mu + rng.normal(0, 0.04, (900, 3)), index=idx)
        noise = pd.DataFrame(rng.normal(0, 0.04, (900, 3)), index=idx)
        a = tsm.summary(tsm.tsmom(trend).portfolio)["sharpe"]
        b = tsm.summary(tsm.tsmom(noise).portfolio)["sharpe"]
        return (
            "persistent expected returns give a positive Sharpe; noise does not",
            "AR(1) drift vs iid",
            f"{a:.2f} vs {b:.2f}",
            a > 0.4 and abs(b) < 0.3,
        )

    def pooled_vs_statsmodels() -> Result:
        try:
            import statsmodels.api as sm
        except ImportError:
            return "pooled slope and month-clustered t against statsmodels", "needs statsmodels", "-", None

        rng = np.random.default_rng(33)
        idx = pd.date_range("1980-01-31", periods=300, freq="ME")
        r = pd.DataFrame(rng.normal(0.005, 0.05, (300, 3)), index=idx)
        ours = tsm.predictability(r, 1).iloc[0]
        vol = tsm.ex_ante_vol(r)
        z = r / vol.shift(1)
        st = pd.concat([z.stack().rename("y"), z.shift(1).stack().rename("x")], axis=1).dropna()
        g = st.index.get_level_values(0).astype("int64")
        fit = sm.OLS(st["y"], sm.add_constant(st["x"])).fit(cov_type="cluster", cov_kwds={"groups": g})
        n, k, groups = len(st), 2, len(set(g))
        t_ours = ours["t"] / np.sqrt(groups / (groups - 1) * (n - 1) / (n - k))  # statsmodels' small-sample factor
        gap = max(abs(ours["beta"] - fit.params["x"]), abs(t_ours - fit.tvalues["x"]))
        return "pooled slope and month-clustered t against statsmodels", "3 assets, 300 months", f"{gap:.1e}", gap < 1e-8

    def break_found() -> Result:
        rng = np.random.default_rng(41)
        idx = pd.date_range("1980-01-31", periods=480, freq="ME")
        x = pd.Series(np.r_[rng.normal(0.008, 0.03, 300), rng.normal(-0.004, 0.03, 180)], index=idx)
        _, date, stat = ld.sup_wald(x)
        gap = abs((date.year - idx[300].year) * 12 + date.month - idx[300].month)
        return (
            "sup-Wald locates a planted break in the mean",
            "break after month 300",
            f"{gap} months off, Wald {stat:.0f}",
            gap <= 12 and stat > 8.85,
        )

    def attribution_adds_up() -> Result:
        rng = np.random.default_rng(42)
        idx = pd.date_range("1990-01-31", periods=360, freq="ME")
        x = pd.DataFrame(rng.normal(0.005, 0.04, (360, 2)), index=idx, columns=["F1", "F2"])
        y = 0.002 + 0.5 * x["F1"] - 0.3 * x["F2"] + pd.Series(rng.normal(0, 0.01, 360), index=idx)
        a = ld.attribution(y, x, None, ("2005-01", "2014-12"))
        gap = abs(a.drop("total").sum() - a["total"])
        coef = analysis.regress(y, x).coef
        ref = coef[1] * x.loc["2005":"2014", "F1"].sum()
        return (
            "attribution parts sum to the total; loadings from OLS",
            "two factors",
            f"{max(gap, abs(a['F1'] - ref)):.1e}",
            max(gap, abs(a["F1"] - ref)) < 1e-12,
        )

    def loss_probability_exact() -> Result:
        from scipy.stats import norm

        rng = np.random.default_rng(43)
        z = rng.normal(0.004, 0.04, 40000)
        hist = pd.Series(np.expm1(z))
        loss = -0.2
        est = ld.loss_probability(hist, 60, loss, reps=4000 if not fast else 1500, seed=44, block=1.0)
        exact = float(norm.cdf((np.log1p(loss) - 60 * 0.004) / (0.04 * np.sqrt(60))))
        return f"{exact:.4f} (lognormal returns, exact)", f"{est:.4f}", f"{abs(est - exact):.4f}", abs(est - exact) < 0.02

    def rate_beta_recovered() -> Result:
        rng = np.random.default_rng(45)
        idx = pd.date_range("1990-01-31", periods=400, freq="ME")
        y_level = pd.Series(5 + np.cumsum(rng.normal(0, 0.2, 400)), index=idx) / 100
        y = 0.04 * (100 * y_level.diff()) + pd.Series(rng.normal(0, 0.005, 400), index=idx)
        r = ld.rate_beta(y, y_level)
        return "rate beta recovers a planted 4% per point", "400 months", f"{100 * r.coef[1]:.2f}%", abs(r.coef[1] - 0.04) < 0.003

    def mix_sharpe_closed_form() -> Result:
        rng = np.random.default_rng(46)
        idx = pd.date_range("1990-01-31", periods=360, freq="ME")
        v = pd.Series(rng.normal(0.005, 0.03, 360), index=idx)
        q = pd.Series(-0.4 * v.to_numpy() + rng.normal(0.004, 0.025, 360), index=idx)
        m = qm.mix(v, q, 0.5).to_numpy()
        mu = 0.5 * (v.mean() + q.mean())
        var = 0.25 * (v.var() + q.var() + 2 * v.cov(q))
        exact = float(np.sqrt(12) * mu / np.sqrt(var))
        got = stats.annual_sharpe(m)
        return (
            f"{exact:.4f} (from the two means and the covariance)",
            f"{got:.4f}",
            f"{abs(got - exact):.1e}",
            abs(got - exact) < 1e-10,
        )

    def quality_adjusted_alpha() -> Result:
        rng = np.random.default_rng(47)
        n = 12000
        idx = pd.date_range("1000-01-31", periods=n, freq="ME", unit="s")
        base = pd.DataFrame({"MKT": rng.normal(0.005, 0.045, n)}, index=idx)
        q = pd.Series(-0.5 * base["MKT"].to_numpy() + rng.normal(0.004, 0.02, n), index=idx)
        v = 0.008 + 0.1 * base["MKT"] - 0.45 * q + pd.Series(rng.normal(0, 0.02, n), index=idx)
        a = qm.adjusted_alpha(v, base, q)
        err = max(abs(a.with_quality.coef[0] - 0.008), abs(a.loading + 0.45) / 10)
        return (
            "planted alpha 0.8% a month, QMJ loading -0.45",
            f"{100 * a.with_quality.coef[0]:.3f}%, {a.loading:.3f}",
            f"{err:.4f}",
            err < 0.002,
        )

    def cheapness_no_look_ahead() -> Result:
        rng = np.random.default_rng(48)
        r = pd.DataFrame(rng.normal(0.01, 0.08, (90, 3)), index=pd.date_range("2000-01-31", periods=90, freq="ME"))
        c = qm.cheapness(r).to_numpy()
        t = 75
        x = r.to_numpy()
        brute = float(np.prod(1 + x[t - 60 : t - 12, 0]) - 1)  # months t-60 to t-13
        r2 = r.copy()
        r2.iloc[t - 12 :, 0] = 0.5  # change everything from t-12 on
        moved = abs(float(qm.cheapness(r2).to_numpy()[t, 0]) - float(c[t, 0]))
        err = max(abs(float(c[t, 0]) - brute), moved)
        return "product of returns t-60..t-13; later months ignored", f"{c[t, 0]:.4f}", f"{err:.1e}", err < 1e-12

    def trap_rate_follows_planted_risk() -> Result:
        rng = np.random.default_rng(49)
        n, months = 150, 120
        sig = np.linspace(0.03, 0.15, n)
        r = pd.DataFrame(rng.normal(0.008, 1.0, (months, n)) * sig, index=pd.date_range("2000-01-31", periods=months, freq="ME"))
        _, tab = qm.trap_buckets(r, min_stocks=100)
        rates = tab.loc[["V1", "V2", "V3"], "trap_rate"].to_numpy()
        ok = bool(np.all(np.diff(rates) > 0) and rates[2] > 2 * rates[0])
        return (
            "trap rate rises with planted volatility, riskiest above twice safest",
            "150 stocks, vol 10-52%",
            ", ".join(f"{x:.3f}" for x in rates),
            ok,
        )

    def gpd_recovers_student_t() -> Result:
        from scipy.stats import t as student

        x = pd.Series(student.rvs(4, size=40000 if not fast else 20000, random_state=50) * 0.04)
        tail = cr.pot(x, 0.95)
        return (
            "Student t with 4 degrees of freedom: xi = 1/4",
            f"{x.size:,} draws, losses above the 95th percentile",
            f"{tail.xi:.3f}",
            abs(tail.xi - 0.25) < 0.06,
        )

    def hill_recovers_pareto() -> Result:
        rng = np.random.default_rng(51)
        loss = (1.0 - rng.random(50000)) ** (-1.0 / 3.0)  # Pareto, tail index alpha = 3, xi = 1/3
        h = cr.hill(pd.Series(-loss), np.array([2000]))[0]
        return "Pareto with alpha = 3: xi = 1/3", "50,000 draws, k = 2,000", f"{h:.4f}", abs(h - 1.0 / 3.0) < 0.03

    def evt_var_against_exact_quantile() -> Result:
        from scipy.stats import t as student

        x = pd.Series(student.rvs(4, size=40000 if not fast else 20000, random_state=52) * 0.04)
        exact = float(-student.ppf(0.001, 4) * 0.04)
        est = cr.pot(x, 0.95).var(0.999)
        gap = abs(est / exact - 1.0)
        return f"exact 99.9% loss of the scaled t(4): {100 * exact:.2f}%", f"{100 * est:.2f}%", f"{100 * gap:.1f}%", gap < 0.1

    def short_call_recovered() -> Result:
        rng = np.random.default_rng(53)
        idx = pd.date_range("0100-01-31", periods=30000, freq="ME", unit="s")
        m = pd.Series(rng.normal(0.005, 0.05, 30000), index=idx)
        b = cr.bear(m)
        y = 0.005 - 0.8 * b.fillna(0) * (m > 0) * m + pd.Series(rng.normal(0, 0.02, 30000), index=idx)
        r = cr.optionality(y, m)
        got = float(r.coef[r.names.index("B_U_Rm")])
        return "planted bear-market up-beta -0.8", "30,000 months", f"{got:.3f}", abs(got + 0.8) < 0.05

    def grs_size() -> Result:
        rng = np.random.default_rng(54)
        sims, t, n = (300 if fast else 1000), 240, 6
        hits = 0
        for _ in range(sims):
            f = rng.normal(0.006, 0.045, (t, 1))
            y = f @ rng.uniform(0.6, 1.4, (1, n)) + rng.normal(0, 0.03, (t, n))
            hits += pr.grs(pd.DataFrame(y), pd.DataFrame(f, columns=["F"])).p < 0.05
        rate = hits / sims
        return (
            "rejection rate 5% when all alphas are zero",
            f"{sims} samples, T = 240, N = 6",
            f"{rate:.3f}",
            abs(rate - 0.05) < 0.025,
        )

    def fama_macbeth_recovers_means() -> Result:
        rng = np.random.default_rng(55)
        t, n = 600, 25
        f = pd.DataFrame(rng.normal([0.005, 0.003], [0.045, 0.03], (t, 2)), columns=["A", "B"])
        b = rng.uniform(0.2, 1.8, (n, 2))
        y = pd.DataFrame(f.to_numpy() @ b.T + rng.normal(0, 0.002, (t, n)))
        fm = pr.fama_macbeth(y, f)
        gap = float(np.max(np.abs(fm.lambdas[["A", "B"]].to_numpy() - f.mean().to_numpy())))
        return "traded factors without alphas: lambda = factor mean", "600 months, 25 assets", f"{gap:.1e}", gap < 5e-4

    def size_spreads_rebuild_umd() -> Result:
        if not store.available(["exeter_6ports_size_mom.zip", "exeter_monthlyfactors.zip"]):
            return "Exeter UMD = mean of small and big winner-minus-loser", "needs Exeter data", "-", None
        from .data import exeter

        sp = pr.spread_by_size(exeter.portfolios("6ports_size_mom"), 3)
        gap = float((sp.mean(axis=1) - exeter.factors()["UMD"]).abs().max())
        return "Exeter UMD = mean of small and big winner-minus-loser", "429 months", f"{gap:.1e}", gap < 1e-6

    def macro_units() -> Result:
        if not store.available(["fred_uk_rate.csv", "fred_gilt_yield.csv", "fred_gbpusd.csv"]):
            return "three-month rate rebuilt in points from the monthly return", "needs FRED data", "-", None
        from .data import fred

        raw = pd.read_csv(store.path("fred_uk_rate.csv"), na_values=".").dropna()
        raw.index = pd.to_datetime(raw.iloc[:, 0]) + pd.offsets.MonthEnd(0)
        rebuilt = 100.0 * ((1.0 + fred.uk_rate()) ** 12 - 1.0)
        gap = float((rebuilt - raw.iloc[:, 1].astype(float)).abs().max())
        return "three-month rate rebuilt in points from the monthly return", "FRED, all months", f"{gap:.1e}", gap < 1e-9

    def spread_recovered() -> Result:
        sims = []
        for i in range(8 if fast else 20):
            q = tc.simulate_quotes(0.01, vol=0.02, days=252, ticks=200, seed=300 + i)
            sims.append({c: q[c].rename(i) for c in ("high", "low", "close")})
        hi, lo, cl = (pd.concat([s[c] for s in sims], axis=1) for c in ("high", "low", "close"))
        s2 = tc.abdi_ranaldo(hi, lo, cl, squared=True)
        size = pd.DataFrame(1.0, s2.index, s2.columns)
        est = float(tc.pooled_spread(s2, size, groups=1, window=12).to_numpy()[-1, 0])
        n = s2.shape[1]
        return f"true spread 1.00%, {n} stocks, one liquidity group", "12 months pooled", f"{est:.3%}", abs(est - 0.01) < 0.001

    def pooling_unbiased_at_zero() -> Result:
        q = tc.simulate_quotes(0.0, vol=0.02, days=3000 if fast else 6000, ticks=390, seed=77)
        f = {c: q[[c]].set_axis(["x"], axis=1) for c in ("high", "low", "close")}
        s2 = tc.abdi_ranaldo(f["high"], f["low"], f["close"], squared=True)["x"]
        clipped = float(tc.abdi_ranaldo(f["high"], f["low"], f["close"])["x"].mean())
        z = float(s2.mean() / (s2.std(ddof=1) / np.sqrt(len(s2))))
        ok = abs(z) < 3 and clipped > 0.002
        return (
            "no spread: pooled s^2 is zero within 3 standard errors; clipped mean is biased up",
            f"z = {z:.2f}; clipped {clipped:.2%}",
            "-",
            ok,
        )

    def long_short_matches_momentum() -> Result:
        rng = np.random.default_rng(91)
        idx = pd.date_range("2000-01-31", periods=120, freq="ME")
        ret = pd.DataFrame(rng.normal(0.008, 0.08, (120, 60)), idx, [f"s{i}" for i in range(60)])
        sig = momentum.formation_return(ret, 11, 1)
        ref = momentum.overlapping(ret, sig, 1).wml
        wl, ws = tc.legs(sig.shift(-1), 0.1)  # momentum dates a signal by the month it is held
        net = tc.long_short(wl, ws, ret, ret * 0.0, stamp=0.0, borrow=0.0, warmup=0)
        both = pd.concat([ref, net.gross], axis=1).dropna()
        gap = float((both.iloc[:, 0] - both.iloc[:, 1]).abs().max())
        return "gross long/short return = momentum's decile WML", f"{len(both)} months, 60 stocks", f"{gap:.1e}", gap < 1e-12

    def buy_and_hold_trades_nothing() -> Result:
        rng = np.random.default_rng(92)
        idx = pd.date_range("2000-01-31", periods=60, freq="ME")
        ret = pd.DataFrame(rng.normal(0.01, 0.06, (60, 5)), idx)
        w = (1 + ret).cumprod()
        w = w.div(w.sum(axis=1), axis=0)  # each month's target is last month's weights grown by this month's returns
        leg = tc.run_leg(w, ret, ret * 0.0 + 0.01)
        after = float(leg.traded.iloc[2:].abs().max())
        net = tc.long_short(w, w * 0.0, ret, ret * 0.0 + 0.01, borrow=0.0, warmup=0)
        ident = float((net.net - (net.gross - net.spread - net.stamp)).abs().max())
        first_stamp = float(net.stamp.iloc[0])
        ok = after < 1e-12 and ident < 1e-15 and abs(first_stamp - 0.005) < 1e-12
        return (
            "a drifting leg trades only to build; net = gross - costs; duty 0.5% on the first purchase",
            "5 stocks, 60 months",
            f"{after:.1e}",
            ok,
        )

    def fe_vs_statsmodels() -> Result:
        try:
            import statsmodels.formula.api as smf
        except ImportError:
            return "statsmodels", "not installed", "", None
        from . import aim

        d = aim.simulate_panel(units=40, months=16, seed=4, missing=0.15)
        d["x"] = d["aim"] * (d["date"] >= d["date"].iloc[8]) + 0.3 * np.random.default_rng(1).normal(size=len(d))
        f = aim.twoway(d["y"].to_numpy(), d["x"].to_numpy(), d["ticker"].to_numpy(), d["date"].to_numpy())
        m = smf.ols("y ~ x + C(ticker) + C(date)", d).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(d["ticker"])[0]})
        err = max(abs(f.coef[0] - m.params["x"]), abs(f.se[0] - m.bse["x"]))
        return (
            "statsmodels OLS with dummies, clustered by company (unbalanced panel)",
            f"beta {f.coef[0]:.6f}, se {f.se[0]:.6f}",
            f"{err:.1e}",
            err < 1e-8,
        )

    def did_cluster_coverage() -> Result:
        from . import aim

        reps = 300 if fast else 1000
        hits, est = 0, []
        for i in range(reps):
            d = aim.simulate_panel(units=80, months=24, effect=0.2, rho=0.8, seed=100 + i)
            post = (d["date"] >= d["date"].iloc[12]).to_numpy(float)
            f = aim.twoway(d["y"].to_numpy(), post * d["aim"].to_numpy(), d["ticker"].to_numpy(), d["date"].to_numpy())
            est.append(f.coef[0])
            hits += abs(f.coef[0] - 0.2) < 1.96 * f.se[0]
        cover = hits / reps
        bias = float(np.mean(est)) - 0.2
        return (
            "95% clustered interval covers a planted 0.2 with AR(1) errors, rho 0.8",
            f"coverage {cover:.3f}, bias {bias:+.4f}",
            f"{abs(cover - 0.95):.3f}",
            abs(cover - 0.95) < (0.04 if fast else 0.02) and abs(bias) < 0.02,
        )

    def event_study_identity() -> Result:
        from . import aim

        d = aim.simulate_panel(units=30, months=24, seed=6)
        es = aim.event_study(d.rename(columns={"y": "v"}), "v", ref="2010Q4")
        q = d["date"].dt.to_period("Q")
        m = d.groupby([q, "aim"])["y"].mean().unstack()
        gap = m[1.0] - m[0.0]
        direct = gap - float(gap.to_numpy()[list(gap.index).index(pd.Period("2010Q4", "Q"))])
        err = float(np.max(np.abs(es["coef"] - direct)))
        return "difference of group means by quarter, balanced panel", f"{len(es)} quarters", f"{err:.1e}", err < 1e-9

    def synth_exact_donor() -> Result:
        from . import aim

        rng = np.random.default_rng(7)
        donors = rng.normal(size=(40, 12)).cumsum(axis=0)
        treated = 0.6 * donors[:, 2] + 0.4 * donors[:, 9]
        w = aim.synth_weights(treated, donors)
        target = np.zeros(12)
        target[[2, 9]] = [0.6, 0.4]
        err = float(np.max(np.abs(w - target)))
        return "weights 0.6 and 0.4 on two of twelve donors", f"{w[2]:.4f}, {w[9]:.4f}", f"{err:.1e}", err < 1e-4

    def synth_planted_effect() -> Result:
        from . import aim

        rng = np.random.default_rng(8)
        months = pd.date_range("2010-01-31", periods=96, freq="ME")
        f = rng.normal(size=(96, 3)).cumsum(axis=0)
        load = rng.uniform(0, 1, (30, 3))
        donors = pd.DataFrame(f @ load.T + rng.normal(0, 0.05, (96, 30)), index=months)
        w = rng.dirichlet(np.ones(30))
        treated = pd.Series(donors.to_numpy() @ w + rng.normal(0, 0.05, 96), index=months)
        treated[months > pd.Timestamp("2014-04-30")] += 0.5
        s = aim.synth(treated, donors, "2013-12", ("2014-05", "2016-04"))
        gap = float(s.gap["2014-05":"2016-04"].mean())
        return (
            "factor model, effect +0.5 from May 2014",
            f"mean post gap {gap:+.3f}",
            f"{abs(gap - 0.5):.3f}",
            abs(gap - 0.5) < 0.05,
        )

    def short_interest_brute_force() -> Result:
        from . import shorts
        from .data import fca

        d = shorts.simulate_disclosures(seed=3)
        dates = pd.bdate_range("2015-01-01", periods=300)[::5]
        a = fca.at_dates(fca.spells(d), dates).pivot(index="date", columns="isin", values="si")
        b = shorts.brute_force_interest(d, dates)
        a = a.reindex(index=dates, columns=b.columns).fillna(0.0)
        err = float(np.abs(a - b).to_numpy().max())
        return (
            "a plain loop over days on simulated disclosures (0.5% threshold, 0.1% steps)",
            f"{len(d)} disclosures, {b.shape[1]} shares",
            f"{err:.1e}",
            err < 1e-12,
        )

    def disclosure_cleaning() -> Result:
        from .data import fca

        base = pd.DataFrame(
            {
                "holder": ["A", "A", "A", "B"],
                "issuer": "X",
                "isin": "GB1",
                "position": [0.8, 0.8, 0.6, 1.0],
                "date": pd.to_datetime(["2020-01-02", "2020-01-02", "2020-01-02", "2020-01-03"]),
            }
        )
        raw = pd.concat([base, base.iloc[[3]]], ignore_index=True)
        d, info = fca.clean(raw)
        kept = float(d.loc[d["holder"] == "A", "position"].iloc[0])
        ok = info["exact duplicates"] == 2 and info["same-day conflicts"] == 1 and len(d) == 2 and kept == 0.8
        return "two exact duplicates, one same-day conflict (keep the larger)", str(info), "", ok

    def group_returns_brute_force() -> Result:
        from . import shorts

        rng = np.random.default_rng(5)
        idx = pd.date_range("2015-01-31", periods=40, freq="ME")
        r = pd.DataFrame(rng.normal(0.01, 0.05, (40, 30)), index=idx)
        r = r.mask(r > 0.09)
        si = pd.DataFrame(rng.choice([0.0, 0.0, 0.7, 3.0, 6.0], (40, 30)), index=idx)
        g = shorts.group_returns(r, shorts.bins(si), min_names=1)
        err = 0.0
        for t in range(1, 40):
            for k, lab in enumerate(shorts.BIN_LABELS):
                lo, hi = shorts.BINS[k], shorts.BINS[k + 1]
                members = []
                for j in range(30):
                    x = si.iloc[t - 1, j]
                    inside = (x == 0) if k == 0 else (lo <= x < hi)
                    if inside and not np.isnan(r.iloc[t, j]):
                        members.append(r.iloc[t, j])
                want = np.mean(members) if members else np.nan
                got = g[lab].iloc[t]
                if not (np.isnan(want) and np.isnan(got)):
                    err = max(err, abs(want - got))
        return "loop over months, groups and companies", "4 groups x 39 months", f"{err:.1e}", err < 1e-12

    def car_planted_drift() -> Result:
        from . import shorts

        rng = np.random.default_rng(6)
        days = pd.bdate_range("2015-01-01", periods=800)
        daily = pd.DataFrame(rng.normal(0, 0.01, (800, 40)), index=days, columns=[f"S{i}" for i in range(40)])
        ev = pd.DataFrame({"ticker": [f"S{i % 40}" for i in range(400)], "date": days[rng.integers(30, 700, 400)]})
        for tk, d in zip(ev["ticker"], ev["date"], strict=True):
            z = int(np.searchsorted(days, d))
            daily.iloc[z : z + 20, daily.columns.get_loc(tk)] -= 0.001  # -2% over days 0-19
        c = shorts.car(daily, ev)
        got = float(c["car"].to_numpy()[list(c.index).index(19)])
        want = -0.02 * (1 - 1 / 40)  # the equal-weighted benchmark carries 1/40 of each drift
        return (
            "-0.1% a day for 20 days after 400 events, against the equal-weighted universe",
            f"CAR(19) {got:+.4f}",
            f"{abs(got - want):.4f}",
            abs(got - want) < 0.002,
        )

    def market_model_vs_statsmodels() -> Result:
        try:
            import statsmodels.api as sm
        except ImportError:
            return "statsmodels", "not installed", "", None
        from . import shocks

        r, x, _ = shocks.simulate(n=2, days=600, seed=2)
        y, m, z = r["S0"], x["mkt"], 400
        ar, sd = shocks.abnormal(y, m, r.index[z])
        fit = sm.OLS(y.iloc[z - 250 : z - 10], sm.add_constant(m.iloc[z - 250 : z - 10])).fit()
        want = y.iloc[z - 10 : z + 61] - fit.predict(sm.add_constant(m.iloc[z - 10 : z + 61]))
        err = max(float(np.abs(ar.to_numpy() - want.to_numpy()).max()), abs(sd - float(np.sqrt(fit.scale))))
        return (
            "statsmodels OLS over the 240 days before day -10",
            f"{len(ar)} event days, s.d. {sd:.5f}",
            f"{err:.1e}",
            err < 1e-12,
        )

    def shock_betas_vs_statsmodels() -> Result:
        try:
            import statsmodels.api as sm
        except ImportError:
            return "statsmodels", "not installed", "", None
        from . import shocks

        r, x, _ = shocks.simulate(n=12, days=400, seed=3)
        r = r.mask(np.random.default_rng(1).random(r.shape) < 0.1)
        end = r.index[350]
        got = shocks.betas(r, x, end)
        err = 0.0
        for c in got.index:
            fit = sm.OLS(r[c].loc[:end].tail(250), sm.add_constant(x.loc[:end].tail(250)), missing="drop").fit()
            err = max(err, float(np.abs(fit.params[list(x.columns)].to_numpy() - got.loc[c].to_numpy()).max()))
        return (
            "statsmodels OLS on market, sterling and gilts, 10% of days missing",
            f"{len(got)} companies",
            f"{err:.1e}",
            err < 1e-12,
        )

    def shock_attribution_adds_up() -> Result:
        from . import shocks

        r, x, b = shocks.simulate(n=40, days=300, seed=4)
        lists = {pd.Timestamp("2014-06-30"): (list(b.index[:8]), list(b.index[8:16]))}
        f = shocks.daily_factor(r, lists)
        err = 0.0
        for t, v in f.items():
            a = shocks.attribution(r.loc[pd.Timestamp(str(t))], lists[pd.Timestamp("2014-06-30")], b, x.loc[pd.Timestamp(str(t))])
            err = max(err, abs(a["total"] - v), abs(a[["mkt", "gbp", "gilt", "rest"]].sum() - v))
        return "betas times drivers plus the rest equal the factor's return", f"{len(f)} days", f"{err:.1e}", err < 1e-14

    def event_test_size() -> Result:
        from . import shocks

        rng = np.random.default_rng(7)
        idx = pd.bdate_range("2014-01-01", periods=900)
        m = pd.Series(rng.normal(0, 0.01, 900), index=idx)
        common = rng.normal(0, 0.005, (900, 1))
        r = pd.DataFrame(
            m.to_numpy()[:, None] + common + rng.normal(0, 0.015, (900, 60)), index=idx, columns=[f"S{i}" for i in range(60)]
        )
        t = shocks.size_power(r, m, (0.0,), draws=300 if fast else 1000)
        port, cross = float(t["portfolio"].iloc[0]), float(t["cross-section"].iloc[0])
        ok = abs(port - 0.05) < (0.04 if fast else 0.025) and cross > 0.25
        return (
            "5% under a shared shock: portfolio test near 5%, cross-sectional test far above",
            f"portfolio {port:.3f}, cross-section {cross:.3f}",
            f"{abs(port - 0.05):.3f}",
            ok,
        )

    def brexit_day_published() -> Result:
        from .data import yahoo

        if not store.available([yahoo.INDEX_FILE]):
            return "FTSE 100 -3.15%, FTSE 250 -7.2% on 24 June 2016", "no local data", "", None
        day = yahoo.indices().pct_change(fill_method=None).loc["2016-06-24"]
        err = max(abs(day["^FTSE"] + 0.0315), abs(day["^FTMC"] + 0.072))
        return (
            "FTSE 100 -3.15%, FTSE 250 -7.2% on 24 June 2016 (as reported)",
            f"{day['^FTSE']:+.2%}, {day['^FTMC']:+.2%}",
            f"{err:.1e}",
            bool(err < 5e-4),
        )

    def aim_groups_from_exchange_lists() -> Result:
        from .data import lse, yahoo

        files = [lse.FILE.format(date=d) for d in lse.SNAPSHOTS]
        if not store.available(files + [yahoo.CONSTITUENTS_FILE]):
            return "treated on AIM in all five LSE lists; no control on AIM in any", "no local data", "", None
        lists = lse.load()
        ok = lse.on_aim_throughout(lists, yahoo.AIM_COMPANIES)
        c = yahoo.constituents()
        ever = set(c.loc[lse.ever_on_aim(lists, c["company"]).to_numpy(), "ticker"].str.replace(".", "", regex=False))
        wrong = sorted(ok.index[~ok]) + sorted(ever ^ yahoo.FTSE350_ON_AIM)
        return (
            "treated on AIM in all five LSE lists (Jan 2012 - Oct 2016); FTSE 350 members on AIM in any kept out",
            f"{int(ok.sum())} of {len(ok)} treated confirmed; {len(ever)} FTSE 350 members on AIM",
            ", ".join(wrong) or "none",
            not wrong,
        )

    def ml_planted_signal() -> Result:
        from . import ml

        data, truth = ml.synthetic(months=120 if fast else 168, stocks=150, noise=0.05)
        s = ml.Settings(trees=50, rounds=(200,), nn_seeds=1, folds=3, first_test=2007)
        wf = ml.walk_forward(data, s, [m for m in ml.specs(s) if m.name in ("OLS", "Gradient boosting")])
        r2 = ml.r2_oos(wf.pred["y_dm"], wf.pred["Gradient boosting"])
        lin = ml.r2_oos(wf.pred["y_dm"], wf.pred["OLS"])
        share = ml.shap_share(wf.shap)
        top = list(share.index[:2])
        noise = share.drop(["mom_2_12", "r1", "mom_2_6", "vol_12"])
        return (
            f"planted U-shape in mom_2_12 and threshold in r1 ranked first; true R-squared {truth:.2%}",
            f"boosting {r2:.2%}, OLS {lin:.2%}; top SHAP {', '.join(top)}; "
            f"largest noise signal {noise.index[0]} {noise.iloc[0]:.0%}",
            f"{r2 / truth:.0%} of the truth",
            0.4 * truth < r2 <= truth and r2 > lin + 0.002 and set(top) == {"mom_2_12", "r1"},
        )

    def ml_signals_no_look_ahead() -> Result:
        from . import ml

        rng = np.random.default_rng(13)
        idx = pd.date_range("2000-01-31", periods=72, freq="ME")
        cols = [f"S{i}" for i in range(30)]
        ret = pd.DataFrame(rng.normal(0.01, 0.08, (72, 30)), idx, cols)
        liq = pd.DataFrame(
            [{"date": d, "ticker": t, "value_gbp": float(rng.uniform(1e5, 1e7)), "ar": 0.01} for d in idx for t in cols]
        )
        group = pd.Series([["A", "B"][i % 2] for i in range(30)], cols)
        worst = 0.0
        for t in (40, 55, 70):
            later = ret.copy()
            later.iloc[t + 1 :] = rng.normal(0.0, 0.2, later.iloc[t + 1 :].shape)
            liq2 = liq.copy()
            liq2.loc[liq2["date"] > idx[t], "value_gbp"] *= 9
            a, b = ml.features(ret, liq, group), ml.features(later, liq2, group)
            worst = max(worst, max(float((a[k].iloc[t] - b[k].iloc[t]).abs().max()) for k in ml.FEATURES))
        return (
            "all twenty signals at month t after rewriting every later return and volume",
            "t = 40, 55, 70",
            f"{worst:.1e}",
            worst < 1e-12,  # rounding only; a leak moves signals by about 1e-2
        )

    def ml_purged_folds() -> Result:
        from . import ml

        months = np.arange(150)
        bad = 0
        for tr, va in ml.purged_folds(months, k=5, purge=1, embargo=12):
            near = (tr >= va[0] - 1) & (tr <= va[-1] + 12)
            bad += int(near.sum())
        cover = sorted(np.concatenate([v for _, v in ml.purged_folds(months)]).tolist()) == list(range(150))
        return (
            "no training month within 1 month before or 12 after a validation fold; folds cover every month",
            "150 months, 5 folds",
            f"{bad} violations",
            bad == 0 and cover,
        )

    def dm_size() -> Result:
        from . import ml

        rng = np.random.default_rng(14)
        sims, hits = (200 if fast else 600), 0
        for _ in range(sims):
            months, n = 200, 40
            common = _ar1(months, 0.3, 0.0, 1.0, rng)  # equally good forecasts whose loss gap is autocorrelated
            y = rng.normal(0, 1, (months, n))
            e = rng.normal(0, 1, (months, n)) * np.exp(0.1 * common)[:, None]
            f = rng.normal(0, 1, (months, n)) * np.exp(0.1 * _ar1(months, 0.3, 0.0, 1.0, rng))[:, None]
            d = pd.DataFrame(
                {"date": np.repeat(np.arange(months), n), "y_dm": y.ravel(), "a": (y - e).ravel(), "b": (y - f).ravel()}
            )
            hits += abs(ml.diebold_mariano(d, "a", "b")[1]) > 1.96
        rate = hits / sims
        return (
            "two equally accurate forecasts, AR(1) loss gaps; nominal 5%",
            f"{sims} samples",
            f"rejection {100 * rate:.1f}%",
            0.02 <= rate <= 0.09,
        )

    add("Statistics", "Newey-West t against statsmodels", nw_vs_statsmodels)
    add("Statistics", "Sharpe ratio standard error (Lo 2002)", sharpe_se_monte_carlo)
    add("Statistics", "Stationary bootstrap coverage", bootstrap_coverage)
    add("Statistics", "Maximum drawdown", drawdown_brute_force)
    add("Statistics", "Factor regressions against statsmodels", regression_vs_statsmodels)
    add("Statistics", "Autocorrelations against statsmodels", acf_vs_statsmodels)
    add("Statistics", "Maximum-Sharpe mix weight", tangency_vs_grid)
    add("Data", "Pence/pound flips are caught, clean series kept", unit_flips)
    add("Data", "Momentum signal has no look-ahead", no_look_ahead)
    add("Data", "Exeter market reproduces the published table", exeter_market_reproduces_paper)
    add("Data", "AQR converted to sterling", sterling_conversion)
    add("Data", "Two sources agree on momentum", sources_agree_on_momentum)
    add("Data", "Exeter's factors are their portfolios", exeter_factors_rebuild)
    add("Data", "Stock returns are serially clean", stock_returns_clean)
    add("Data", "Unit flips that reverse are caught", unit_flip_pairs)
    add("Momentum", "Jegadeesh-Titman portfolios against a brute-force loop", jt_vs_brute_force)
    add("Momentum", "Residual momentum against statsmodels", residual_vs_statsmodels)
    add("Momentum", "Signals use only the past", signals_no_look_ahead)
    add("Momentum", "Event time agrees with the K = 1 strategy", event_time_identity)
    add("Industry", "Industry returns are their members' mean", industry_returns_brute)
    add("Industry", "Industry-neutral signals sum to zero", neutral_sums_to_zero)
    add("Industry", "Fama-MacBeth slopes against OLS", fama_macbeth_vs_ols)
    add("Industry", "Placebo groups keep their sizes", placebo_keeps_sizes)
    add("Trend", "Gilt returns against explicit cash flows", gilt_against_cash_flows)
    add("Trend", "Volatility scaling equalises risk", vol_target_hit)
    add("Trend", "A planted trend is found, noise is not", planted_trend_found)
    add("Trend", "Pooled regression against statsmodels", pooled_vs_statsmodels)
    add("Value", "Break test finds a planted break", break_found)
    add("Value", "Attribution adds up", attribution_adds_up)
    add("Value", "Loss probability against the exact value", loss_probability_exact)
    add("Value", "Rate beta recovers a planted slope", rate_beta_recovered)
    add("Quality", "Mix Sharpe ratio against the closed form", mix_sharpe_closed_form)
    add("Quality", "Quality-adjusted alpha recovers a planted model", quality_adjusted_alpha)
    add("Quality", "Cheapness signal has no look-ahead", cheapness_no_look_ahead)
    add("Quality", "Trap rate follows planted risk", trap_rate_follows_planted_risk)
    add("Tails", "Generalised Pareto recovers a Student t tail", gpd_recovers_student_t)
    add("Tails", "Hill estimator recovers a Pareto tail", hill_recovers_pareto)
    add("Tails", "EVT value at risk against the exact quantile", evt_var_against_exact_quantile)
    add("Tails", "Daniel-Moskowitz regression recovers a short call", short_call_recovered)
    add("Pricing", "GRS test has the right size", grs_size)
    add("Pricing", "Fama-MacBeth recovers factor means", fama_macbeth_recovers_means)
    add("Pricing", "Exeter's six portfolios rebuild UMD", size_spreads_rebuild_umd)
    add("Pricing", "Macro rates in the right units", macro_units)
    add("Costs", "Pooled high-low estimator recovers a known spread", spread_recovered)
    add("Costs", "Pooling is unbiased where clipping is not", pooling_unbiased_at_zero)
    add("Costs", "Long/short engine reproduces momentum's WML", long_short_matches_momentum)
    add("Costs", "Buy and hold trades nothing; costs add up", buy_and_hold_trades_nothing)
    add("AIM", "Two-way fixed effects against statsmodels", fe_vs_statsmodels)
    add("AIM", "Clustered DiD intervals have the right coverage", did_cluster_coverage)
    add("AIM", "Event study equals differences of group means", event_study_identity)
    add("AIM", "Synthetic control finds an exact donor mix", synth_exact_donor)
    add("AIM", "Synthetic control recovers a planted effect", synth_planted_effect)
    add("AIM", "Treated and control groups match the Exchange's lists", aim_groups_from_exchange_lists)
    add("Shorts", "Short interest from disclosures against a brute-force loop", short_interest_brute_force)
    add("Shorts", "Duplicates and same-day conflicts are cleaned", disclosure_cleaning)
    add("Shorts", "Portfolio returns by short interest against a loop", group_returns_brute_force)
    add("Shorts", "Event study recovers a planted drift", car_planted_drift)
    add("Shocks", "Market-model abnormal returns against statsmodels", market_model_vs_statsmodels)
    add("Shocks", "Pre-event betas against statsmodels", shock_betas_vs_statsmodels)
    add("Shocks", "Factor attribution adds up", shock_attribution_adds_up)
    add("Shocks", "Event tests: size under a shared shock", event_test_size)
    add("Shocks", "Brexit-day index returns as published", brexit_day_published)
    add("Machine learning", "Boosting recovers a planted nonlinear signal", ml_planted_signal)
    add("Machine learning", "Twenty signals use only data up to month t", ml_signals_no_look_ahead)
    add("Machine learning", "Purged folds leave the purge and embargo gaps", ml_purged_folds)
    add("Machine learning", "Diebold-Mariano test has the right size", dm_size)

    def dsr_expected_max() -> Result:
        from . import rigour

        rng = np.random.default_rng(140)
        n, t, sims = 50, 240, (300 if fast else 1000)
        best = [float(np.max((lambda x: x.mean(0) / x.std(0, ddof=1))(rng.normal(0, 1, (t, n))))) for _ in range(sims)]
        sim, formula = float(np.mean(best)), rigour.expected_max_sharpe(n, 1 / (t - 1))
        err = abs(formula / sim - 1)
        return (
            "expected best monthly Sharpe of 50 worthless strategies, 240 months: formula against simulation",
            f"simulated {sim:.4f}",
            f"formula {formula:.4f} ({err:.1%} apart)",
            err < 0.05,
        )

    def pbo_noise_and_signal() -> Result:
        from . import rigour

        rng = np.random.default_rng(141)
        noise = float(np.mean([rigour.cscv(rng.normal(0, 0.04, (320, 30)), blocks=8).pbo for _ in range(20)]))
        m = rng.normal(0, 0.04, (320, 30))
        m[:, 0] += 0.02  # one strategy with a Sharpe ratio of about 1.7
        planted = rigour.cscv(m, blocks=10).pbo
        return (
            "CSCV on 30 strategies: pure noise (mean of 20 panels) and with one genuine edge",
            "noise near 0.5, genuine edge near 0",
            f"noise {noise:.2f}, planted {planted:.2f}",
            0.4 < noise < 0.6 and planted < 0.05,
        )

    def reality_check_size() -> Result:
        from . import rigour

        rng = np.random.default_rng(142)
        sims = 150 if fast else 400
        white = spa = 0
        for s in range(sims):
            r = rigour.reality_check(rng.normal(0, 0.04, (240, 10)), reps=300, seed=s)
            white += r.white_p < 0.05
            spa += r.spa_p < 0.05
        w, h = white / sims, spa / sims
        return (
            "rejections at 5% when ten strategies all have zero mean",
            f"{sims} simulations, 240 months",
            f"White {w:.1%}, Hansen SPA {h:.1%}",
            0.01 <= w <= 0.10 and 0.01 <= h <= 0.12,  # SPA's studentised maximum runs a little over 5% in finite samples
        )

    def erc_equal_contributions() -> Result:
        from . import rigour

        rng = np.random.default_rng(143)
        worst = 0.0
        for _ in range(20):
            a = rng.normal(0, 1, (6, 6))
            cov = a @ a.T / 6 + np.diag(rng.uniform(0.01, 0.1, 6))
            w = rigour.erc_weights(cov)
            rc = w * (cov @ w) / (w @ cov @ w)
            worst = max(worst, float(np.abs(rc - 1 / 6).max()))
        return (
            "risk contributions of equal-risk-contribution weights, 20 random covariances",
            "1/6 each",
            f"max error {worst:.1e}",
            worst < 1e-4,
        )

    def adjustments_vs_statsmodels() -> Result:
        try:
            from statsmodels.stats.multitest import multipletests
        except ImportError:  # statsmodels is a development extra, not a dependency of the wheel
            return "Bonferroni, Holm and Benjamini-Yekutieli adjusted p-values", "needs statsmodels", "-", None
        from . import rigour

        rng = np.random.default_rng(144)
        p = np.concatenate([rng.uniform(0, 0.01, 10), rng.uniform(0, 1, 90)])
        ours = rigour.adjusted_pvalues(p)
        err = max(
            float(np.abs(ours["holm"] - multipletests(p, method="holm")[1]).max()),
            float(np.abs(ours["bhy"] - multipletests(p, method="fdr_by")[1]).max()),
            float(np.abs(ours["bonferroni"] - multipletests(p, method="bonferroni")[1]).max()),
        )
        return (
            "Bonferroni, Holm and Benjamini-Yekutieli adjusted p-values",
            "statsmodels multipletests",
            f"max difference {err:.1e}",
            err < 1e-12,
        )

    def combination_no_look_ahead() -> Result:
        from . import rigour

        rng = np.random.default_rng(145)
        idx = pd.date_range("2000-01-31", periods=150, freq="ME")
        r = pd.DataFrame(rng.normal(0.005, 0.04, (150, 4)), idx, list("ABCD"))
        t = 100
        later = r.copy()
        later.iloc[t + 1 :] = rng.normal(0.05, 0.2, later.iloc[t + 1 :].shape)
        worst = 0.0
        for m in rigour.METHODS:
            a, b = rigour.combine(r, m)[1], rigour.combine(later, m)[1]
            worst = max(worst, float((a.loc[: idx[t + 1]] - b.loc[: idx[t + 1]]).abs().max().max()))
        return (
            "combination weights up to month t+1 after rewriting every return after t",
            "all four methods",
            f"{worst:.1e}",
            worst < 1e-6,  # optimiser and BLAS rounding only (1e-8 seen on Python 3.10); a leak moves weights by ~1e-1
        )

    add("Rigour", "Expected maximum Sharpe ratio matches simulation", dsr_expected_max)
    add("Rigour", "PBO is near one half for noise and near zero for a real edge", pbo_noise_and_signal)
    add("Rigour", "Reality check and SPA have the right size", reality_check_size)
    add("Rigour", "Risk parity equalises risk contributions", erc_equal_contributions)
    add("Rigour", "Multiple-testing adjustments against statsmodels", adjustments_vs_statsmodels)
    add("Rigour", "Combination weights use only past returns", combination_no_look_ahead)

    def raw_files_match_records() -> Result:
        from . import reproduce

        raw = reproduce.raw_data()
        if not raw:
            return "SHA-256 recorded at download (data/raw/manifest.json)", "no recorded raw data", "-", None
        bad = [n for n, e in raw.items() if not e["matches_record"]]
        return (
            "SHA-256 recorded at download (data/raw/manifest.json)",
            f"{len(raw)} recorded files",
            f"{len(bad)} differ" + (f": {', '.join(bad[:3])}" if bad else ""),
            not bad,
        )

    def dashboard_matches_analysis() -> Result:
        from . import explore

        rng = np.random.default_rng(151)
        idx = pd.date_range("1990-01-31", periods=300, freq="ME")
        frame = pd.DataFrame(rng.standard_t(5, (300, 3)) * 0.03 + 0.004, idx, ["A", "B", "C"])
        frame.iloc[:40, 1] = np.nan
        ours = explore.summary(frame)
        ref = stats.table(frame, reps=20)
        worst = 0.0
        for col in ("mean", "vol", "sharpe", "t_nw", "max_drawdown"):
            worst = max(worst, float((ours[col].astype(float) - ref[col].astype(float)).abs().max()))
        return (
            "ukf stats (stats.table) on the same returns",
            "mean, volatility, Sharpe, Newey-West t, drawdown",
            f"max difference {worst:.1e}",
            worst < 1e-10,
        )

    def paper_numbers_recomputed() -> Result:
        from . import explore

        if not store.available(["aqr_qmj_monthly.xlsx", "aqr_vme_monthly.xlsx", "fred_gbpusd.csv", "fred_uk_rate.csv"]):
            return "headline numbers quoted in the working paper", "needs the raw data", "-", None
        p = analysis_panel()
        s = explore.summary(p[["VAL", "MOM", "UMD", "HML", "QMJ"]])
        v: dict[str, dict[str, float]] = s[["mean", "sharpe", "t_nw"]].astype(float).to_dict("index")
        mix = explore.mix(p, {"VAL": 0.5, "MOM": 0.5})
        got = {
            "MOM mean 7.2%": (100 * v["MOM"]["mean"], 7.2, 0.05),
            "MOM Sharpe 0.49": (v["MOM"]["sharpe"], 0.49, 0.005),
            "MOM t 3.3": (v["MOM"]["t_nw"], 3.3, 0.05),
            "VAL mean 3.0%": (100 * v["VAL"]["mean"], 3.0, 0.05),
            "VAL Sharpe 0.21": (v["VAL"]["sharpe"], 0.21, 0.005),
            "UMD mean 12.8%": (100 * v["UMD"]["mean"], 12.8, 0.05),
            "UMD Sharpe 0.83": (v["UMD"]["sharpe"], 0.83, 0.005),
            "UMD t 4.5": (v["UMD"]["t_nw"], 4.5, 0.05),
            "HML Sharpe 0.49": (v["HML"]["sharpe"], 0.49, 0.005),
            "VAL-MOM correlation -0.61": (float(p[["VAL", "MOM"]].dropna().corr().iloc[0, 1]), -0.61, 0.005),
            "50/50 mix Sharpe 0.86": (float(np.sqrt(12) * mix.mean() / mix.std()), 0.86, 0.005),
        }
        wrong = [k for k, (value, quoted, tol) in got.items() if abs(value - quoted) > tol + 1e-12]
        return (
            "headline numbers quoted in the working paper",
            f"{len(got)} numbers recomputed from the panel",
            "all round to the quoted value" if not wrong else "differ: " + "; ".join(wrong),
            not wrong,
        )

    def manifest_comparison_detects_changes() -> Result:
        import tempfile
        from pathlib import Path

        from . import reproduce

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("a.csv", "b.csv"):
                (root / name).write_text(name, encoding="utf-8")
                store.record(name, "local", root)
            before = {"raw_data": reproduce.raw_data(root)}
            same = reproduce.compare(before, {"raw_data": reproduce.raw_data(root)})
            (root / "b.csv").write_text("edited", encoding="utf-8")
            after = reproduce.compare(before, {"raw_data": reproduce.raw_data(root)})
        ok = same == [] and after == ["raw file b.csv no longer matches its download record"]
        return "an unchanged and an edited raw file", "two manifests compared", f"unchanged {len(same)} notes, edited {after}", ok

    def paper_figures_are_gallery_charts() -> Result:
        from pathlib import Path

        from . import gallery

        source = Path(__file__).resolve().parents[2] / "paper" / "working-paper.md"
        if not source.exists():
            return "figures cited in paper/working-paper.md", "paper source not installed", "-", None
        cited = [ln.split("/")[-1].split(")")[0] for ln in source.read_text(encoding="utf-8").splitlines() if ln.startswith("![")]
        known = {i.filename for i in gallery.items()}
        missing = [c for c in cited if c not in known]
        return (
            "figures cited in paper/working-paper.md",
            f"{len(cited)} figures, gallery of {len(known)}",
            "all are gallery charts" if not missing else f"not in gallery: {missing}",
            bool(cited) and not missing,
        )

    add("Platform", "Raw files match their download records", raw_files_match_records)
    add("Platform", "Dashboard summary equals the analysis tables", dashboard_matches_analysis)
    add("Platform", "Paper's headline numbers are recomputed from data", paper_numbers_recomputed)
    add("Platform", "Manifest comparison flags an edited raw file", manifest_comparison_detects_changes)
    add("Platform", "Every paper figure is a rebuildable gallery chart", paper_figures_are_gallery_charts)
    return pd.DataFrame([c.__dict__ for c in checks])


def analysis_panel() -> pd.DataFrame:
    from . import panel

    return panel.build()


def to_markdown(results: pd.DataFrame) -> str:
    results = results.assign(**{c: results[c].astype(str).str.replace("|", "/") for c in ("reference", "result", "error")})
    lines = ["| Area | Check | Reference | Result | Error | Status |", "|---|---|---|---|---|---|"]
    for row in results.itertuples():
        lines.append(f"| {row.area} | {row.check} | {row.reference} | {row.result} | {row.error} | {row.status} |")
    return "\n".join(lines)


def report(results: pd.DataFrame) -> str:
    """The full VALIDATION.md text: a dated header and the results table."""
    from datetime import datetime, timezone

    header = (
        "# Validation report\n\n"
        f"Generated by `ukf validate` on {datetime.now(timezone.utc):%Y-%m-%d}. Every statistic and data step is held to an "
        "independent method or a published number; checks that need the local raw data show SKIP where it is absent.\n\n"
    )
    return header + to_markdown(results) + "\n"
