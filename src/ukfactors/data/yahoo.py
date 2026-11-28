"""Today's FTSE 350 companies and their price histories: the survivorship-biased sample, kept to measure the bias.

Free price data covers the companies listed *today*. A strategy built on them never holds a
company that later failed, was taken over cheaply or was delisted, and so it looks better than
anything an investor could have held. This module builds that sample on purpose: comparing a
momentum strategy run on it with AQR's survivorship-free UK momentum over the same months
measures how much the bias is worth.

Constituents, with their FTSE Industry Classification Benchmark sector, come from Wikipedia's
FTSE 100 and FTSE 250 pages (CC BY-SA); prices are Yahoo
Finance daily closes adjusted for dividends and splits, sampled at month end. Both are stored locally only.
"""

from __future__ import annotations

import io
from pathlib import Path

import pandas as pd

from . import store

PAGES = {"ftse100": "https://en.wikipedia.org/wiki/FTSE_100_Index", "ftse250": "https://en.wikipedia.org/wiki/FTSE_250_Index"}
PRICES_FILE = "yahoo_ftse350_monthly.csv"
CONSTITUENTS_FILE = "ftse350_constituents.csv"


def _constituents_from(html: str, index: str) -> pd.DataFrame:
    for table in pd.read_html(io.StringIO(html)):
        cols = {str(c).lower(): c for c in table.columns}
        ticker = next((cols[c] for c in cols if c in ("ticker", "epic", "ticker symbol")), None)
        company = next((cols[c] for c in cols if c.startswith("company")), None)
        sector = next((cols[c] for c in cols if "sector" in c), None)
        if ticker is not None and company is not None and len(table) > 50:
            out = pd.DataFrame({"ticker": table[ticker].astype(str).str.strip(), "company": table[company].astype(str)})
            out["index"] = index
            out["sector"] = table[sector].astype(str).str.strip() if sector is not None else ""
            return out
    raise ValueError(f"no constituents table found for {index}")


def fetch_constituents(root: Path | None = None) -> pd.DataFrame:  # pragma: no cover - network
    import requests

    frames = []
    for index, url in PAGES.items():
        html = requests.get(url, headers={"User-Agent": store.USER_AGENT}, timeout=60).text
        frames.append(_constituents_from(html, index))
    out = pd.concat(frames, ignore_index=True)
    out["yahoo"] = out["ticker"].str.replace(".", "", regex=False).str.rstrip(".") + ".L"
    base = root or store.data_root()
    base.mkdir(parents=True, exist_ok=True)
    out.to_csv(base / CONSTITUENTS_FILE, index=False)
    store.record(CONSTITUENTS_FILE, " + ".join(PAGES.values()), base)
    return out


def fetch_prices(root: Path | None = None, start: str = "1999-01-01") -> pd.DataFrame:  # pragma: no cover - network
    import yfinance as yf

    base = root or store.data_root()
    tickers = pd.read_csv(base / CONSTITUENTS_FILE)["yahoo"].tolist()
    # Daily adjusted closes, sampled at each month's last trading day. Yahoo's own monthly bars apply
    # dividend adjustments inconsistently, which shows up as spikes in ex-dividend months that reverse
    # the month after (ADR 0011); daily closes do not have that defect.
    raw = yf.download(tickers, start=start, interval="1d", auto_adjust=True, progress=False, threads=True)
    close = raw["Close"] if isinstance(raw.columns, pd.MultiIndex) else raw[["Close"]]
    close.index = pd.to_datetime(close.index).tz_localize(None)
    close = close.resample("ME").last().dropna(how="all", axis=1)
    close.to_csv(base / PRICES_FILE)
    store.record(PRICES_FILE, "Yahoo Finance via yfinance, daily adjusted closes sampled at month end", base)
    return close


def constituents(root: Path | None = None) -> pd.DataFrame:
    return pd.read_csv(store.path(CONSTITUENTS_FILE, root))


def prices(root: Path | None = None) -> pd.DataFrame:
    """Month-end adjusted closes of today's FTSE 350 companies (columns: Yahoo tickers)."""
    frame = pd.read_csv(store.path(PRICES_FILE, root), index_col=0, parse_dates=True)
    return frame.astype(float)


LIQUIDITY_FILE = "yahoo_ftse350_liquidity.csv"


def fetch_liquidity(root: Path | None = None, start: str = "1999-01-01") -> pd.DataFrame:  # pragma: no cover - network
    """Monthly liquidity measures from daily unadjusted high, low, close and volume (ADR 0019).

    Only the monthly estimates are stored, one row per stock and month: the Abdi-Ranaldo spread
    and its unclipped square (for pooling), the Corwin-Schultz spread, the median daily value
    traded in pounds (Yahoo quotes .L shares in pence),
    the number of trading days and the share of days with the close on the high or low.
    Months with fewer than 10 days, or with the close pinned to an extreme on more than half of
    them (a defect of some early Yahoo bars), are dropped.
    """
    import yfinance as yf

    from .. import costs

    base = root or store.data_root()
    tickers = pd.read_csv(base / CONSTITUENTS_FILE)["yahoo"].tolist()
    raw = yf.download(tickers, start=start, interval="1d", auto_adjust=False, progress=False, threads=True)
    raw.index = pd.to_datetime(raw.index).tz_localize(None)
    high, low, close, volume = (raw[f].astype(float) for f in ("High", "Low", "Close", "Volume"))
    bad = (high <= 0) | (low <= 0) | (close <= 0) | (high <= low) | (volume <= 0)  # a day with no range carries no information
    high, low, close = high.mask(bad), low.mask(bad), close.mask(bad)
    frames = {
        "ar": costs.abdi_ranaldo(high, low, close),
        "ar2": costs.abdi_ranaldo(high, low, close, squared=True),
        "cs": costs.corwin_schultz(high, low),
        "value_gbp": (close * volume.mask(bad) / 100).resample("ME").median(),
        "days": close.notna().resample("ME").sum(),
        # share of days whose close sits exactly on the high or the low: Yahoo's early bars for some
        # large companies have the close copied into the low every day, which no estimator survives
        "pinned": ((close == low) | (close == high)).where(close.notna()).resample("ME").mean(),
    }
    out = pd.concat({k: v.stack() for k, v in frames.items()}, axis=1)
    out.index.names = ["date", "ticker"]
    out = out[(out["days"] >= 10) & (out["pinned"] <= 0.5)].reset_index()
    today = pd.Timestamp.today()
    out = out[out["date"] < pd.Timestamp(today.year, today.month, 1)]  # complete months only
    out.to_csv(base / LIQUIDITY_FILE, index=False)
    store.record(LIQUIDITY_FILE, "Yahoo Finance via yfinance, daily unadjusted OHLCV reduced to monthly estimates", base)
    return out


def liquidity(root: Path | None = None) -> pd.DataFrame:
    """Monthly liquidity panel: columns date, ticker, ar, ar2, cs, value_gbp, days, pinned."""
    return pd.read_csv(store.path(LIQUIDITY_FILE, root), parse_dates=["date"])
