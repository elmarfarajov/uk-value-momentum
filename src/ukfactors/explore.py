"""The calculations behind the dashboard, kept apart from Streamlit so they can be tested.

Every function takes monthly simple returns (a frame with one column per factor and a monthly
index) and returns a frame or series the dashboard draws. Missing months are left missing: a
factor that starts later is not back-filled, so cumulative paths begin where the data begin.
"""

from __future__ import annotations

from collections.abc import Mapping

import numpy as np
import pandas as pd

from . import stats

FACTOR_LABELS = {
    "VAL": "Value (AQR, multi-measure)",
    "MOM": "Momentum (AQR, rank-weighted)",
    "MKT": "Market excess return (AQR)",
    "SMB": "Size (AQR)",
    "HML": "Value, HML (AQR)",
    "HML_DEVIL": "Value, HML Devil (AQR)",
    "UMD": "Momentum, UMD (AQR)",
    "QMJ": "Quality minus junk (AQR)",
    "EX_RMRF": "Market excess return (Exeter)",
    "EX_SMB": "Size (Exeter)",
    "EX_HML": "Value, HML (Exeter)",
    "EX_UMD": "Momentum, UMD (Exeter)",
}


def factors(panel: pd.DataFrame) -> pd.DataFrame:
    """The factor columns of the panel that the dashboard offers, in a fixed order."""
    return panel[[c for c in FACTOR_LABELS if c in panel.columns]]


def window(returns: pd.DataFrame, start: str | pd.Timestamp, end: str | pd.Timestamp) -> pd.DataFrame:
    return returns.loc[pd.Timestamp(start) : pd.Timestamp(end)]


def cumulative(returns: pd.DataFrame) -> pd.DataFrame:
    """Growth of one pound from each factor's first month with data (earlier months stay missing)."""
    return (1.0 + returns).cumprod()


def drawdowns(returns: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({c: stats.drawdown_path(returns[c].dropna()) for c in returns.columns}).reindex(returns.index)


def rolling_sharpe(returns: pd.DataFrame, months: int = 60) -> pd.DataFrame:
    """Annualised Sharpe ratio over a trailing window; NaN until the window is full."""
    mean = returns.rolling(months, min_periods=months).mean()
    vol = returns.rolling(months, min_periods=months).std()
    return mean / vol * np.sqrt(12.0)


def summary(returns: pd.DataFrame) -> pd.DataFrame:
    """Months, annualised mean and volatility, Sharpe ratio, Newey-West t and worst drawdown."""
    rows = {}
    for c in returns.columns:
        r = returns[c].dropna()
        if len(r) < 3:
            continue
        rows[c] = {
            "start": r.index[0].strftime("%Y-%m"),
            "end": r.index[-1].strftime("%Y-%m"),
            "months": len(r),
            "mean": 12.0 * r.mean(),
            "vol": np.sqrt(12.0) * r.std(),
            "sharpe": np.sqrt(12.0) * r.mean() / r.std(),
            "t_nw": stats.nw_tstat(r.to_numpy()),
            "max_drawdown": stats.max_drawdown(r.to_numpy()),
        }
    return pd.DataFrame.from_dict(rows, orient="index")


def mix(returns: pd.DataFrame, weights: Mapping[str, float]) -> pd.Series:
    """A fixed-weight mix rebalanced monthly, over the months in which every chosen factor has data.

    Weights are used as given (they need not sum to one); a long/short factor is a zero-cost
    position, so weights scale exposure rather than split capital.
    """
    chosen = {k: float(v) for k, v in weights.items() if v != 0.0}
    if not chosen:
        raise ValueError("choose at least one factor with a non-zero weight")
    frame = returns[list(chosen)].dropna()
    return (frame * pd.Series(chosen)).sum(axis=1).rename("mix")


def correlations(returns: pd.DataFrame) -> pd.DataFrame:
    """Pairwise correlations over each pair's common months."""
    return returns.corr(min_periods=24)


def calendar(returns: pd.Series) -> pd.DataFrame:
    """Compounded return by calendar year (rows) for one factor, with the year's month count."""
    r = returns.dropna()
    by_year = r.groupby(pd.DatetimeIndex(r.index).year)
    return pd.DataFrame({"return": by_year.apply(lambda x: float(np.prod(1.0 + x) - 1.0)), "months": by_year.size()})
