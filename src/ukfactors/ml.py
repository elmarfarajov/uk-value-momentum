"""Day 13: machine learning in the UK cross-section (Gu, Kelly and Xiu 2020, on a UK survivor sample).

Twenty signals known at the end of month t predict each stock's return in month t + 1. Each
month every signal is ranked across stocks and mapped to [-0.5, 0.5], with a missing value set
to the middle (0), as Gu, Kelly and Xiu do. The target is the return in excess of that month's
cross-sectional mean, so every model is judged on ranking stocks, not on timing the market.

Models are refitted every December on all months before (an expanding window) and predict the
next twelve months. Hyperparameters are chosen inside each training window by purged K-fold
cross-validation (Lopez de Prado 2018): the months of one fold are the validation set; training
months within ``purge`` months before it and ``embargo`` months after it are dropped, because
their signals are built from the validation months' returns (momentum looks back twelve months).

Out-of-sample R-squared is measured against a forecast of zero (Gu, Kelly and Xiu's convention);
models are compared month by month with Diebold-Mariano tests on cross-sectional mean squared
errors, with Newey-West standard errors. Tree contributions are exact TreeSHAP values from
LightGBM (Lundberg et al. 2020).

No book values or accounting data are available (ADR 0015), so the only value-like signal is
long-term reversal. The sample is today's FTSE 350 operating companies (ADR 0023).
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from .stats import nw_tstat

FEATURES: dict[str, str] = {
    "r1": "Return in month t (short-term reversal)",
    "mom_2_12": "Momentum, months t-11 to t-1",
    "mom_2_6": "Momentum, months t-5 to t-1",
    "mom_7_12": "Momentum, months t-11 to t-6",
    "mom_13_36": "Long-term return, months t-35 to t-12 (the value proxy)",
    "season": "Mean return in the same calendar month, one to three years ago",
    "vol_12": "Volatility of monthly returns, 12 months",
    "vol_36": "Volatility of monthly returns, 36 months",
    "max_12": "Largest monthly return, 12 months",
    "beta_36": "Beta to the equal-weighted sample, 36 months",
    "ivol_36": "Residual volatility from that regression, 36 months",
    "skew_36": "Skewness of monthly returns, 36 months",
    "high_12": "Price against its 12-month high (log)",
    "ind_mom": "Industry momentum, months t-11 to t-1",
    "ind_r1": "Industry return in month t",
    "size": "Median daily value traded, 12 months (log; the size proxy)",
    "dvol_chg": "Value traded, 3 against 12 months (log)",
    "amihud": "Amihud illiquidity, |return| per pound traded, 12 months (log)",
    "spread": "Abdi-Ranaldo spread estimate, 12-month mean",
    "age": "Months of price history (log)",
}
OLS3 = ("size", "mom_2_12", "mom_13_36")  # Gu-Kelly-Xiu's OLS-3 with long-term reversal for book-to-market


def features(ret: pd.DataFrame, liq: pd.DataFrame, group: pd.Series) -> dict[str, pd.DataFrame]:
    """Every signal at month end t, from data up to and including month t only (months x stocks).

    ``ret``: monthly returns; ``liq``: the long Yahoo liquidity panel (date, ticker, ar, value_gbp);
    ``group``: each ticker's industry.
    """
    lr = pd.DataFrame(np.log1p(ret), index=ret.index, columns=ret.columns)
    have = ret.notna()
    mkt = ret.mean(axis=1)

    def roll(x: pd.DataFrame, n: int, lo: int | None = None) -> Any:
        return x.rolling(n, min_periods=lo or n)

    out: dict[str, pd.DataFrame] = {
        "r1": ret,
        "mom_2_12": roll(lr, 11).sum().shift(1),
        "mom_2_6": roll(lr, 5).sum().shift(1),
        "mom_7_12": roll(lr, 6).sum().shift(6),
        "mom_13_36": roll(lr, 24, 18).sum().shift(12),
        "season": pd.concat([ret.shift(k) for k in (11, 23, 35)]).groupby(level=0).mean().reindex(ret.index),
        "vol_12": roll(ret, 12, 9).std(),
        "vol_36": roll(ret, 36, 24).std(),
        "max_12": roll(ret, 12, 9).max(),
        "skew_36": roll(ret, 36, 24).skew(),
    }
    m_mean = mkt.rolling(36, min_periods=24).mean()
    m_var = mkt.rolling(36, min_periods=24).var()
    cov = roll(ret.mul(mkt, axis=0), 36, 24).mean() - roll(ret, 36, 24).mean().mul(m_mean, axis=0)
    cov = cov * (roll(ret, 36, 24).count() / (roll(ret, 36, 24).count() - 1))
    beta = cov.div(m_var, axis=0)
    out["beta_36"] = beta
    out["ivol_36"] = np.sqrt((out["vol_36"] ** 2 - beta**2 * m_var.to_numpy()[:, None]).clip(lower=0))
    level = lr.fillna(0.0).cumsum().where(have)
    out["high_12"] = level - roll(level, 12, 9).max()
    g = group.reindex(ret.columns).fillna("Other")
    for name, src in (("ind_mom", out["mom_2_12"]), ("ind_r1", ret)):
        out[name] = src.T.groupby(g).transform("mean").T
    value = liq.pivot(index="date", columns="ticker", values="value_gbp").reindex(index=ret.index, columns=ret.columns)
    value = value.where(value > 0)
    ar = liq.pivot(index="date", columns="ticker", values="ar").reindex(index=ret.index, columns=ret.columns)
    out["size"] = np.log(roll(value, 12, 6).median())
    out["dvol_chg"] = np.log(roll(value, 3, 2).mean() / roll(value, 12, 6).mean())
    out["amihud"] = np.log(roll(ret.abs() / value, 12, 6).mean() * 1e9 + 1e-12)
    out["spread"] = roll(ar, 12, 6).mean()
    out["age"] = np.log1p(have.cumsum().where(have))
    return {k: out[k] for k in FEATURES}


def panel(feats: dict[str, pd.DataFrame], ret: pd.DataFrame, min_stocks: int = 30) -> pd.DataFrame:
    """Long panel (date, ticker, ranked signals, y, y_dm, y_fit) of stock-months with a return now and next month.

    ``y`` is next month's return; ``y_dm`` the same less its cross-sectional mean; ``y_fit``, the
    training target, is ``y_dm`` clipped at that month's 1st and 99th percentiles.
    """
    nxt = ret.shift(-1)
    keep = ret.notna() & nxt.notna() & feats["mom_2_12"].notna() & feats["size"].notna()
    ranked = {k: ((v.where(keep).rank(axis=1, pct=True) - 0.5).where(keep)) for k, v in feats.items()}
    long = pd.concat({k: v.stack(future_stack=True) for k, v in ranked.items()}, axis=1)
    long["y"] = nxt.stack(future_stack=True)
    long = long[keep.stack(future_stack=True).reindex(long.index).fillna(False).to_numpy()]
    long.index.names = ["date", "ticker"]
    long = long.reset_index()
    n = long.groupby("date")["y"].transform("size")
    long = long[n >= min_stocks].copy()
    long[list(FEATURES)] = long[list(FEATURES)].fillna(0.0)
    long["y_dm"] = long["y"] - long.groupby("date")["y"].transform("mean")
    lo = long.groupby("date")["y_dm"].transform(lambda s: s.quantile(0.01))
    hi = long.groupby("date")["y_dm"].transform(lambda s: s.quantile(0.99))
    long["y_fit"] = long["y_dm"].clip(lo, hi)
    return long.reset_index(drop=True)


# ------------------------------------------------------------------ purged cross-validation


def purged_folds(months: np.ndarray, k: int = 5, purge: int = 1, embargo: int = 12) -> list[tuple[np.ndarray, np.ndarray]]:
    """K contiguous folds of ``months`` (sorted, unique); each (training months, validation months).

    Training months within ``purge`` months before a validation fold, or ``embargo`` months after
    it, are dropped: their labels overlap the fold, or their signals are built from its returns.
    """
    m = np.asarray(months)
    pos = np.arange(m.size)
    out = []
    for block in np.array_split(pos, k):
        a, b = block[0], block[-1]
        train = (pos < a - purge) | (pos > b + embargo)
        out.append((m[train], m[block]))
    return out


# ------------------------------------------------------------------ models


@dataclass(frozen=True)
class Spec:
    name: str
    make: Callable[[dict[str, Any], int], Any]
    grid: tuple[dict[str, Any], ...] = ({},)
    columns: tuple[str, ...] = tuple(FEATURES)
    seeds: int = 1  # models averaged over seeds (the neural network)


@dataclass
class Settings:
    """Sizes of the models and of the search; the tests shrink them."""

    trees: int = 300
    rounds: tuple[int, ...] = (150, 400)
    nn_seeds: int = 5
    folds: int = 5
    first_test: int = 2008
    shap: bool = True
    extra: dict[str, Any] = field(default_factory=dict)


def specs(s: Settings) -> list[Spec]:
    from lightgbm import LGBMRegressor
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.linear_model import ElasticNet, LinearRegression
    from sklearn.neural_network import MLPRegressor

    return [
        Spec("OLS-3", lambda p, r: LinearRegression(), columns=OLS3),
        Spec("OLS", lambda p, r: LinearRegression()),
        Spec(
            "Elastic net",
            lambda p, r: ElasticNet(alpha=p["alpha"], l1_ratio=0.5, max_iter=5000),
            tuple({"alpha": a} for a in (1e-4, 3e-4, 1e-3, 3e-3)),
        ),
        Spec(
            "Random forest",
            lambda p, r: RandomForestRegressor(
                n_estimators=s.trees,
                max_depth=p["depth"],
                max_features=0.33,
                min_samples_leaf=200,
                max_samples=0.3,
                n_jobs=-1,
                random_state=r,
            ),
            tuple({"depth": d} for d in (3, 6)),
        ),
        Spec(
            "Gradient boosting",
            lambda p, r: LGBMRegressor(
                n_estimators=p["rounds"],
                learning_rate=0.02,
                num_leaves=p["leaves"],
                min_child_samples=300,
                subsample=0.7,
                subsample_freq=1,
                colsample_bytree=0.7,
                reg_lambda=1.0,
                random_state=r,
                verbose=-1,
                n_jobs=-1,
            ),
            tuple({"rounds": n, "leaves": lv} for n in s.rounds for lv in (7, 15)),
        ),
        Spec(
            "Neural network",
            lambda p, r: MLPRegressor(
                hidden_layer_sizes=(32, 16, 8),
                alpha=p["l2"],
                learning_rate_init=1e-3,
                batch_size=1024,
                max_iter=200,
                early_stopping=True,
                validation_fraction=0.15,
                n_iter_no_change=8,
                random_state=r,
            ),
            tuple({"l2": a} for a in (1e-4, 1e-2)),
            seeds=s.nn_seeds,
        ),
    ]


def _fit(spec: Spec, params: dict[str, Any], x: np.ndarray, y: np.ndarray) -> list[Any]:
    return [spec.make(params, r).fit(x, y) for r in range(spec.seeds)]


def _predict(models: list[Any], x: np.ndarray) -> np.ndarray:
    return np.mean([m.predict(x) for m in models], axis=0)


def tune(spec: Spec, train: pd.DataFrame, k: int, purge: int = 1, embargo: int = 12) -> tuple[dict[str, Any], dict[str, float]]:
    """The grid point with the lowest purged-CV mean squared error, and every point's error."""
    if len(spec.grid) == 1:
        return spec.grid[0], {}
    cols = list(spec.columns)
    folds = purged_folds(np.sort(train["date"].unique()), k, purge, embargo)
    scores = {}
    for p in spec.grid:
        err = []
        for tr, va in folds:
            a, b = train[train["date"].isin(tr)], train[train["date"].isin(va)]
            models = _fit(spec, p, a[cols].to_numpy(), a["y_fit"].to_numpy())
            err.append(float(np.mean((b["y_dm"].to_numpy() - _predict(models, b[cols].to_numpy())) ** 2)))
        scores[str(p)] = float(np.mean(err))
    best = min(spec.grid, key=lambda p: scores[str(p)])
    return best, scores


@dataclass(frozen=True)
class WalkForward:
    pred: pd.DataFrame  # date, ticker, y, y_dm and one column per model (forecast of y_dm)
    shap: pd.DataFrame  # date, ticker and each signal's TreeSHAP contribution to the boosting forecast
    chosen: pd.DataFrame  # refit year, model, chosen hyperparameters


def walk_forward(data: pd.DataFrame, s: Settings, models: list[Spec] | None = None) -> WalkForward:
    """Refit every December on all earlier months; predict the next twelve. Forecasts are demeaned each month."""
    models = models or specs(s)
    years = sorted(y for y in data["date"].dt.year.unique() if y >= s.first_test)
    preds, shaps, chosen = [], [], []
    for yr in years:
        # a training label is next month's return, so the last training month is November of the year before
        train = data[data["date"] < pd.Timestamp(yr - 1, 12, 1)]
        test = data[data["date"].dt.year == yr]
        if test.empty or train["date"].nunique() < 36:
            continue
        out = test[["date", "ticker", "y", "y_dm"]].copy()
        for spec in models:
            params, _ = tune(spec, train, s.folds)
            cols = list(spec.columns)
            fitted = _fit(spec, params, train[cols].to_numpy(), train["y_fit"].to_numpy())
            out[spec.name] = _predict(fitted, test[cols].to_numpy())
            chosen.append({"year": yr, "model": spec.name, **params})
            if spec.name == "Gradient boosting" and s.shap:
                contrib = fitted[0].predict(test[cols].to_numpy(), pred_contrib=True)
                sh = pd.DataFrame(contrib[:, :-1], columns=cols, index=test.index)
                shaps.append(pd.concat([test[["date", "ticker"]], sh], axis=1))
        names = [m.name for m in models]
        out[names] = out[names] - out.groupby("date")[names].transform("mean")
        preds.append(out)
    shap = pd.concat(shaps, ignore_index=True) if shaps else pd.DataFrame(columns=["date", "ticker", *FEATURES])
    return WalkForward(pd.concat(preds, ignore_index=True), shap, pd.DataFrame(chosen))


def cached_walk_forward(data: pd.DataFrame, s: Settings, root: Any = None) -> WalkForward:
    """:func:`walk_forward`, stored under the data root and reused while the panel and settings are unchanged.

    The full run (six models, purged tuning, nineteen refits) takes hours on a laptop; the gallery
    and the note read the stored result. The key hashes the panel's contents and the settings.
    """
    import hashlib

    from .data import store

    h = hashlib.sha256(repr(s).encode())
    h.update(pd.util.hash_pandas_object(data, index=False).to_numpy().tobytes())
    path = store.data_root() / "ml" / f"walk_forward_{h.hexdigest()[:16]}.pkl" if root is None else Path(root)
    if path.exists():
        cached: WalkForward = pd.read_pickle(path)
        return cached
    wf = walk_forward(data, s)
    path.parent.mkdir(parents=True, exist_ok=True)
    pd.to_pickle(wf, path)  # type: ignore[attr-defined]
    return wf


# ------------------------------------------------------------------ evaluation


def r2_oos(y: np.ndarray | pd.Series, p: np.ndarray | pd.Series) -> float:
    """1 - SSE / sum of squared targets: the forecast against a forecast of zero."""
    y, p = np.asarray(y, float), np.asarray(p, float)
    return float(1 - np.sum((y - p) ** 2) / np.sum(y**2))


def monthly_r2(pred: pd.DataFrame, model: str) -> pd.DataFrame:
    """Each month's squared errors of the model and of zero (sums), for rolling R-squared."""
    e = (pred["y_dm"] - pred[model]) ** 2
    z = pred["y_dm"] ** 2
    return pd.DataFrame({"sse": e, "sst": z, "date": pred["date"]}).groupby("date").sum()


def diebold_mariano(pred: pd.DataFrame, a: str, b: str) -> tuple[float, float]:
    """Mean monthly difference in cross-sectional MSE (b minus a; positive means a is better) and its Newey-West t."""
    d = ((pred["y_dm"] - pred[b]) ** 2 - (pred["y_dm"] - pred[a]) ** 2).groupby(pred["date"]).mean()
    return float(d.mean()), nw_tstat(d.to_numpy())


def deciles(pred: pd.DataFrame, model: str, n: int = 10) -> pd.DataFrame:
    """Equal-weighted next-month return (raw, not demeaned) of each forecast decile; months x deciles."""
    q = pred.groupby("date")[model].transform(lambda s: np.ceil(s.rank(pct=True, method="first") * n).clip(1, n))
    return pred.assign(q=q).groupby(["date", "q"])["y"].mean().unstack()


def wide(pred: pd.DataFrame, col: str) -> pd.DataFrame:
    return pred.pivot(index="date", columns="ticker", values=col)


def shap_share(shap: pd.DataFrame, by_year: bool = False) -> pd.DataFrame | pd.Series:
    """Each signal's share of mean |SHAP|, overall or by refit year."""
    a = shap[list(FEATURES)].abs()
    if not by_year:
        m = a.mean()
        return (m / m.sum()).sort_values(ascending=False)
    m = a.groupby(shap["date"].dt.year).mean()
    return m.div(m.sum(axis=1), axis=0)


# ------------------------------------------------------------------ synthetic data, for validation


def synthetic(months: int = 180, stocks: int = 200, noise: float = 0.10, seed: int = 0) -> tuple[pd.DataFrame, float]:
    """A panel in the format of :func:`panel` with a planted signal, and the R-squared of the truth.

    Expected return = 0.03 * (mom_2_12^2 - 1/12) + 0.008 * (r1 < -0.3) - 0.04 * mom_2_6 * vol_12: a U-shape a
    linear model cannot see, a threshold and an interaction; every other signal is noise.
    """
    rng = np.random.default_rng(seed)
    n = months * stocks
    x = pd.DataFrame(rng.uniform(-0.5, 0.5, (n, len(FEATURES))), columns=list(FEATURES))
    mu = 0.03 * (x["mom_2_12"] ** 2 - 1 / 12) + 0.008 * (x["r1"] < -0.3) - 0.04 * x["mom_2_6"] * x["vol_12"]
    y = mu + rng.normal(0, noise, n)
    d = pd.DataFrame(
        {
            "date": np.repeat(pd.date_range("2000-01-31", periods=months, freq="ME"), stocks),
            "ticker": np.tile([f"T{i}" for i in range(stocks)], months),
        }
    )
    d = pd.concat([d, x], axis=1)
    d["y"] = y
    d["y_dm"] = d["y"] - d.groupby("date")["y"].transform("mean")
    d["y_fit"] = d["y_dm"]
    mu_dm = mu - mu.groupby(d["date"]).transform("mean")
    return d, r2_oos(d["y_dm"], mu_dm)
