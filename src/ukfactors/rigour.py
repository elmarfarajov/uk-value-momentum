"""Day 14: combining factors, timing them, and asking whether any of it survives multiple testing.

* Combination: equal weights, inverse volatility, equal risk contribution and a long-only
  maximum-Sharpe portfolio on a Ledoit-Wolf covariance, all re-estimated each month from past
  data only and applied to the next month.
* Timing: volatility scaling, factor momentum (Ehsani and Linnainmaa 2022) and a return-based
  value-spread proxy, evaluated out of sample.
* Rigour: Harvey-Liu-Zhu's t > 3, Bonferroni / Holm / Benjamini-Hochberg-Yekutieli, the deflated
  Sharpe ratio (Bailey and Lopez de Prado 2014), the probability of backtest overfitting by
  combinatorially symmetric cross-validation (Bailey, Borwein, Lopez de Prado and Zhu 2017),
  White's (2000) reality check and Hansen's (2005) superior predictive ability test.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

import numpy as np
import pandas as pd
from numpy.typing import NDArray
from scipy import optimize
from scipy.stats import norm

Array = NDArray[np.float64]
EULER = 0.5772156649015329
HLZ = 3.0  # Harvey, Liu and Zhu (2016): the t-statistic a new factor should clear


# ------------------------------------------------------------------ combination


def shrunk_cov(x: Array) -> Array:
    """Ledoit-Wolf covariance (constant-correlation-free, scaled identity target) of a T x N array."""
    from sklearn.covariance import LedoitWolf

    return np.asarray(LedoitWolf().fit(x - x.mean(axis=0)).covariance_, dtype=np.float64)


def erc_weights(cov: Array) -> Array:
    """Equal risk contribution weights (long-only, sum to one).

    Minimises the convex function 0.5 w'Cw - (1/n) sum(log w) (Spinu 2013); at the optimum every
    asset's risk contribution w_i (Cw)_i equals 1/n, so rescaling to sum to one gives ERC.
    """
    n = cov.shape[0]
    x0 = 1 / np.sqrt(np.diag(cov))
    res = optimize.minimize(
        lambda w: 0.5 * w @ cov @ w - np.log(w).sum() / n,
        x0 / np.sqrt(x0 @ cov @ x0),
        jac=lambda w: cov @ w - 1 / (n * w),
        method="L-BFGS-B",
        bounds=[(1e-10, None)] * n,
    )
    w = res.x
    return np.asarray(w / w.sum(), dtype=np.float64)


def max_sharpe_weights(mu: Array, cov: Array) -> Array:
    """Long-only weights that maximise mu'w / sqrt(w'Cw), summing to one."""
    n = mu.size
    if np.all(mu <= 0):
        return np.ones(n) / n

    def neg(w: Array) -> float:
        return float(-(mu @ w) / np.sqrt(w @ cov @ w))

    res = optimize.minimize(
        neg,
        np.ones(n) / n,
        method="SLSQP",
        bounds=[(0.0, 1.0)] * n,
        constraints=[{"type": "eq", "fun": lambda w: w.sum() - 1.0}],
    )
    w = np.clip(res.x, 0.0, None)
    return np.asarray(w / w.sum(), dtype=np.float64)


def frontier(r: pd.DataFrame, points: int = 40) -> pd.DataFrame:
    """In-sample long-only mean-variance frontier (annualised) of the columns of ``r``."""
    mu = r.mean().to_numpy() * 12
    cov = r.cov().to_numpy() * 12
    n = mu.size
    rows = []
    for target in np.linspace(mu.min(), mu.max(), points):
        res = optimize.minimize(
            lambda w: w @ cov @ w,
            np.ones(n) / n,
            method="SLSQP",
            bounds=[(0.0, 1.0)] * n,
            constraints=[
                {"type": "eq", "fun": lambda w: w.sum() - 1.0},
                {"type": "eq", "fun": lambda w, t=target: mu @ w - t},
            ],
        )
        if res.success:
            rows.append({"mean": float(mu @ res.x), "vol": float(np.sqrt(res.x @ cov @ res.x))})
    return pd.DataFrame(rows)


METHODS = ("Equal weight", "Inverse volatility", "Risk parity", "Max Sharpe")


def combine(r: pd.DataFrame, method: str, window: int = 60, min_months: int = 60) -> tuple[pd.Series, pd.DataFrame]:
    """Out-of-sample combination: weights from months up to t (expanding, at least ``min_months``) earn t+1.

    Inverse volatility and risk parity use the trailing ``window`` months; the maximum-Sharpe
    portfolio uses the expanding mean and a Ledoit-Wolf covariance of all past months.
    """
    x = r.to_numpy(dtype=np.float64)
    n = x.shape[1]
    w = np.full_like(x, np.nan)
    for t in range(min_months - 1, len(x) - 1):
        past = x[: t + 1]
        recent = past[-window:]
        if method == "Equal weight":
            wt = np.ones(n) / n
        elif method == "Inverse volatility":
            iv = 1 / recent.std(axis=0, ddof=1)
            wt = iv / iv.sum()
        elif method == "Risk parity":
            wt = erc_weights(shrunk_cov(recent))
        elif method == "Max Sharpe":
            wt = max_sharpe_weights(past.mean(axis=0), shrunk_cov(past))
        else:
            raise ValueError(method)
        w[t + 1] = wt
    weights = pd.DataFrame(w, r.index, r.columns)
    out = (weights * r).sum(axis=1, min_count=n).dropna()
    return out.rename(method), weights.dropna()


# ------------------------------------------------------------------ timing


def vol_scaled(r: pd.Series, window: int = 6, target: float | None = None) -> pd.Series:
    """Scale next month's position by target / trailing realised volatility (Moreira-Muir style)."""
    vol = r.rolling(window).std() * np.sqrt(12)
    tgt = target if target is not None else float(r.std() * np.sqrt(12))
    lev = (tgt / vol).shift(1).clip(upper=3.0)
    return (lev * r).dropna().rename(f"{r.name} vol-scaled")


def factor_momentum(r: pd.DataFrame, lookback: int = 12) -> tuple[pd.Series, pd.DataFrame]:
    """Ehsani-Linnainmaa time-series factor momentum: long a factor after a positive trailing
    ``lookback``-month return, short it after a negative one, equal weights across factors."""
    past = r.rolling(lookback).sum().shift(1)
    pos = np.sign(past)
    out = (pos * r).mean(axis=1, skipna=True).where(pos.notna().all(axis=1)).dropna()
    return out.rename("Factor momentum"), pos.dropna()


def value_spread_proxy(hml: pd.Series, months: int = 60) -> pd.Series:
    """Minus HML's cumulative log return over the past ``months``: high after value has lagged.

    Without book values (ADR 0015) a true book-to-market spread cannot be built; past value
    returns move the spread mechanically (prices of value stocks fall relative to growth), so the
    negative trailing return is the standard return-based stand-in.
    """
    return (-np.log1p(hml).rolling(months).sum()).rename("spread proxy")


def predictive_oos(y: pd.Series, x: pd.Series, horizon: int = 1, min_months: int = 120) -> pd.DataFrame:
    """Expanding-window predictive regression of the next ``horizon``-month return on ``x``.

    Returns the forecast, the historical-mean benchmark and the realisation for each month with a
    forecast; only pairs whose outcome was known at t enter each fit.
    """
    # y over t+1 .. t+horizon, summed exactly (a running sum would carry rounding backwards in time)
    fwd = pd.concat([y.shift(-k) for k in range(1, horizon + 1)], axis=1).sum(axis=1, min_count=horizon)
    d = pd.concat({"x": x, "fwd": fwd, "y1": y.shift(-1)}, axis=1).dropna(subset=["x"])
    rows = []
    for i in range(len(d)):
        t = d.index[i]
        known = d.iloc[: max(0, i - horizon + 1)].dropna()
        if len(known) < min_months or np.isnan(d["y1"].iloc[i]):
            continue
        b = np.polyfit(known["x"], known["fwd"] / horizon, 1)
        rows.append(
            {
                "date": t,
                "forecast": float(np.polyval(b, d["x"].iloc[i])),
                "mean": float(known["fwd"].mean() / horizon),
                "actual": float(d["y1"].iloc[i]),
            }
        )
    return pd.DataFrame(rows).set_index("date")


def r2_oos(f: pd.DataFrame) -> float:
    """Campbell-Thompson out-of-sample R-squared against the expanding historical mean."""
    return float(1 - ((f["actual"] - f["forecast"]) ** 2).sum() / ((f["actual"] - f["mean"]) ** 2).sum())


# ------------------------------------------------------------------ multiple testing


def adjusted_pvalues(p: Array) -> pd.DataFrame:
    """Bonferroni, Holm and Benjamini-Hochberg-Yekutieli adjusted p-values (input order kept)."""
    p = np.asarray(p, dtype=np.float64)
    m = p.size
    order = np.argsort(p)
    ps = p[order]
    holm = np.maximum.accumulate(np.minimum(1, (m - np.arange(m)) * ps))
    c = np.sum(1 / np.arange(1, m + 1))
    bhy = np.minimum.accumulate((ps * m * c / np.arange(1, m + 1))[::-1])[::-1]
    out = np.empty((m, 3))
    out[order, 1] = holm
    out[order, 2] = np.minimum(1, bhy)
    out[:, 0] = np.minimum(1, p * m)
    return pd.DataFrame(out, columns=["bonferroni", "holm", "bhy"])


def expected_max_sharpe(n: int, var: float) -> float:
    """Expected maximum of ``n`` independent Sharpe estimates with variance ``var`` and true value 0."""
    if n <= 1:
        return 0.0
    return float(np.sqrt(var) * ((1 - EULER) * norm.ppf(1 - 1 / n) + EULER * norm.ppf(1 - 1 / (n * np.e))))


def probabilistic_sharpe(sr: float, benchmark: float, t: int, skew: float, kurt: float) -> float:
    """P(true Sharpe > benchmark), all per period; ``kurt`` is the full (not excess) kurtosis."""
    denom = np.sqrt(1 - skew * sr + (kurt - 1) / 4 * sr**2)
    return float(norm.cdf((sr - benchmark) * np.sqrt(t - 1) / denom))


@dataclass(frozen=True)
class Deflated:
    sharpe: float  # annualised
    threshold: float  # annualised expected maximum under the null
    psr: float  # probability against zero
    dsr: float  # probability against the threshold
    trials: int


def deflated_sharpe(x: pd.Series, trials: int, trial_sharpes: Array | None = None) -> Deflated:
    """Deflated Sharpe ratio of ``x`` after ``trials`` tries.

    The null spread of the trials' monthly Sharpe estimates is their sampling variance when every
    true Sharpe ratio is zero, 1 / (T - 1), unless ``trial_sharpes`` are given, in which case
    their cross-sectional variance is used (Bailey and Lopez de Prado's empirical version, which
    also counts genuine differences between strategies as luck).
    """
    v = x.dropna().to_numpy(dtype=np.float64)
    sr = v.mean() / v.std(ddof=1)
    z = (v - v.mean()) / v.std(ddof=0)
    skew, kurt = float(np.mean(z**3)), float(np.mean(z**4))
    var = 1 / (v.size - 1) if trial_sharpes is None else float(np.var(np.asarray(trial_sharpes), ddof=1))
    sr0 = expected_max_sharpe(trials, var)
    return Deflated(
        float(sr * np.sqrt(12)),
        float(sr0 * np.sqrt(12)),
        probabilistic_sharpe(sr, 0.0, v.size, skew, kurt),
        probabilistic_sharpe(sr, sr0, v.size, skew, kurt),
        trials,
    )


@dataclass(frozen=True)
class PBO:
    pbo: float
    logits: Array
    is_best: Array  # in-sample Sharpe of the chosen strategy, per split
    oos_of_best: Array  # its out-of-sample Sharpe
    degradation: float  # slope of OOS on IS Sharpe across splits


def _sharpe_cols(m: Array) -> Array:
    sd = m.std(axis=0, ddof=1)
    return np.where(sd > 0, m.mean(axis=0) / np.where(sd > 0, sd, 1), 0.0)


def cscv(m: Array, blocks: int = 16) -> PBO:
    """Probability of backtest overfitting by combinatorially symmetric cross-validation.

    ``m`` is T x N (months x strategies). Rows are cut into ``blocks`` equal parts; every half
    of the parts is an in-sample set and the rest out-of-sample. PBO is the share of splits in
    which the in-sample best strategy ranks below the out-of-sample median.
    """
    t, n = m.shape
    t -= t % blocks
    parts = np.array_split(np.arange(t), blocks)
    logits, best_is, best_oos = [], [], []
    for chosen in combinations(range(blocks), blocks // 2):
        is_idx = np.concatenate([parts[i] for i in chosen])
        oos_idx = np.concatenate([parts[i] for i in range(blocks) if i not in chosen])
        sr_is, sr_oos = _sharpe_cols(m[is_idx]), _sharpe_cols(m[oos_idx])
        k = int(np.argmax(sr_is))
        rank = (np.argsort(np.argsort(sr_oos))[k] + 1) / (n + 1)  # relative rank in (0, 1)
        logits.append(np.log(rank / (1 - rank)))
        best_is.append(sr_is[k])
        best_oos.append(sr_oos[k])
    lg = np.asarray(logits)
    bi, bo = np.asarray(best_is) * np.sqrt(12), np.asarray(best_oos) * np.sqrt(12)
    slope = float(np.polyfit(bi, bo, 1)[0])
    return PBO(float(np.mean(lg <= 0)), lg, bi, bo, slope)


def _bootstrap_indices(n: int, reps: int, block: float, rng: np.random.Generator) -> NDArray[np.int64]:
    idx = np.empty((reps, n), dtype=np.int64)
    idx[:, 0] = rng.integers(n, size=reps)
    new = rng.random((reps, n)) < 1 / block
    starts = rng.integers(n, size=(reps, n))
    for t in range(1, n):
        idx[:, t] = np.where(new[:, t], starts[:, t], (idx[:, t - 1] + 1) % n)
    return idx


@dataclass(frozen=True)
class RealityCheck:
    statistic: float  # max over strategies of sqrt(T) * mean
    white_p: float
    spa_p: float  # Hansen's consistent SPA p-value (studentised)
    null_max: Array  # bootstrap distribution of White's statistic


def reality_check(d: Array, reps: int = 2000, block: float = 6.0, seed: int = 0) -> RealityCheck:
    """White's reality check and Hansen's SPA for H0: no strategy beats the benchmark.

    ``d`` is T x N performance relative to the benchmark (here zero: excess returns of zero-cost
    strategies). Stationary bootstrap with mean block length ``block`` months.
    """
    t, n = d.shape
    mean = d.mean(axis=0)
    rng = np.random.default_rng(seed)
    idx = _bootstrap_indices(t, reps, block, rng)
    boot = d[idx].mean(axis=1)  # reps x N
    white = np.sqrt(t) * float(np.max(mean))
    white_null = np.sqrt(t) * (boot - mean).max(axis=1)
    omega = np.sqrt(t) * boot.std(axis=0, ddof=1)  # bootstrap s.d. of sqrt(T) * mean
    omega = np.where(omega > 0, omega, 1e-12)
    spa = max(0.0, float(np.max(np.sqrt(t) * mean / omega)))
    # Hansen's consistent recentring: only clearly poor strategies keep their (negative) mean, so
    # they cannot inflate the null; every other strategy is treated as exactly at the boundary.
    poor = np.sqrt(t) * mean / omega <= -np.sqrt(2 * np.log(np.log(t)))
    mu_c = np.where(poor, mean, 0.0)
    spa_null = np.maximum(0.0, (np.sqrt(t) * (boot - mean + mu_c) / omega).max(axis=1))
    return RealityCheck(float(white), float(np.mean(white_null >= white)), float(np.mean(spa_null >= spa)), white_null)


def t_stat(x: pd.Series) -> float:
    from . import stats

    return stats.nw_tstat(x.dropna().to_numpy(dtype=np.float64))
