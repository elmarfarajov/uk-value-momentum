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


# --- Day 10: the AIM stamp-duty experiment -------------------------------------------------------------
# Treated companies: on AIM in all five of the Exchange's lists, January 2012 to October 2016
# (``lse``), with the names printed there; a validation check confirms each. Two lookups found them:
# a first list of tickers, of which only these passed, and a Yahoo search of the 120 largest
# operating companies on AIM throughout (February 2014 value; funds left out, as in the control group).
# Companies Yahoo no longer prices are missing, so the treated group is a survivor sample, as the control group is.
AIM_COMPANIES: dict[str, tuple[str, ...]] = {
    "AMS": ("ADVANCED MEDICAL SOLUTIONS GROUP",),
    "ANP": ("ANPARIO PLC",),
    "ARBB": ("ARBUTHNOT BANKING GROUP PLC",),
    "ASC": ("ASOS",),
    "ASY": ("ANDREWS SYKES GROUP",),
    "AVCT": ("AVACTA GROUP PLC",),
    "BKY": ("BERKELEY RESOURCES LTD", "BERKELEY ENERGIA LTD"),
    "BREE": ("BREEDON AGGREGATES LTD", "BREEDON GROUP PLC"),
    "BRK": ("BROOKS MACDONALD GROUP",),
    "CAML": ("CENTRAL ASIA METALS PLC",),
    "CEPS": ("CEPS", "CEPS PLC"),
    "CHAR": ("CHARIOT OIL & GAS LTD",),
    "CHRT": ("COHORT",),
    "CNS": ("CORERO NETWORK SECURITY PLC",),
    "CRW": ("CRANEWARE PLC",),
    "CVSG": ("CVS GROUP PLC",),
    "DOTD": ("DOTDIGITAL GROUP PLC",),
    "EAH": ("ECO ANIMAL HEALTH GROUP PLC",),
    "EBQ": ("EBIQUITY PLC",),
    "EKF": ("EKF DIAGNOSTICS HOLDINGS PLC",),
    "GBG": ("GB GROUP",),
    "GGP": ("GREATLAND GOLD PLC",),
    "GHH": ("GOOCH & HOUSEGO PLC",),
    "HCM": ("HUTCHISON CHINA MEDITECH",),
    "HSP": ("HARGREAVES SERVICES",),
    "IGP": ("INTERCEDE GROUP",),
    "IOF": ("IOFINA PLC",),
    "IOM": ("IOMART GROUP",),
    "IQE": ("IQE PLC",),
    "ITM": ("ITM POWER",),
    "JDG": ("JUDGES SCIENTIFIC PLC",),
    "JET2": ("DART GROUP PLC",),
    "JHD": ("JAMES HALSTEAD",),
    "JSG": ("JOHNSON SERVICE GROUP PLC",),
    "LSC": ("LONDON SECURITY PLC",),
    "MUL": ("MULBERRY GROUP",),
    "NICL": ("NICHOLS",),
    "NTBR": ("NORTHERN BEAR PLC",),
    "OGN": ("ORIGIN ENTERPRISES PLC",),
    "PAF": ("PAN AFRICAN RESOURCES PLC",),
    "PANR": ("PANTHEON RESOURCES",),
    "PMG": ("PARKMEAD GROUP(THE)",),
    "POLR": ("POLAR CAPITAL HLDGS PLC",),
    "RKH": ("ROCKHOPPER EXPLORATION",),
    "RST": ("RESTORE PLC",),
    "RWS": ("RWS HLDGS",),
    "SAA": ("M&C SAATCHI",),
    "SCLP": ("SCANCELL HLDGS PLC",),
    "SOM": ("SOMERO ENTERPRISE INC",),
    "SOU": ("SOUND OIL PLC", "SOUND ENERGY PLC"),
    "SPSY": ("SPECTRA SYSTEMS CORP",),
    "STAF": ("STAFFLINE GROUP PLC",),
    "TFW": ("THORPE(F.W.)",),
    "TRCS": ("TRACSIS PLC",),
    "TRP": ("TOWER RESOURCES",),
    "TSTL": ("TRISTEL",),
    "VTU": ("VERTU MOTORS PLC",),
    "WINK": ("M WINKWORTH PLC",),
    "WYN": ("WYNNSTAY GROUP",),
    "YNGA": ("YOUNG & CO'S BREWERY",),
    "YOU": ("YOUGOV",),
    "ZAM": ("ZAMBEEF PRODUCTS",),
    "ZOO": ("ZOO DIGITAL GROUP PLC",),
}
AIM_TICKERS = tuple(AIM_COMPANIES)
# Today's FTSE 350 members on AIM in any of the five lists (``lse.ever_on_aim``, checked in
# validation): kept out of the control group.
FTSE350_ON_AIM = {"ITH", "ASC", "ATYM", "BREE", "CWR", "CVSG", "GAMA", "DATA", "JSG", "OCI", "PAF", "PTEC", "PLUS", "SRE", "YNGA"}
AIM_ALUMNI = set(AIM_TICKERS) | FTSE350_ON_AIM
# Funds pay stamp duty too, but their liquidity has little to do with a company's
FUND_SECTORS = ("Investment Trusts", "Equity Investments", "Collective Investments", "Closed End")
EVENT_FILE = "yahoo_aim_event.csv"
EVENT_DAILY_FILE = "yahoo_aim_daily.csv"


def event_groups(root: Path | None = None) -> pd.DataFrame:
    """Tickers of the experiment with their group: AIM (treated) or Main (today's FTSE 350 operating companies)."""
    c = constituents(root)
    main = c[
        ~c["sector"].astype(str).str.contains("|".join(FUND_SECTORS))
        & ~c["ticker"].str.replace(".", "", regex=False).isin(AIM_ALUMNI)
    ]
    aim = pd.DataFrame({"yahoo": [f"{t}.L" for t in AIM_TICKERS], "group": "AIM"})
    return pd.concat([aim, pd.DataFrame({"yahoo": main["yahoo"], "group": "Main"})], ignore_index=True).drop_duplicates("yahoo")


def event_measures(
    high: pd.DataFrame, low: pd.DataFrame, close: pd.DataFrame, adj: pd.DataFrame, volume: pd.DataFrame
) -> pd.DataFrame:
    """Monthly liquidity and risk measures from daily bars (unadjusted prices in pence, adjusted closes for returns).

    value_gbp: median daily value traded; amihud: mean of |daily return| per million pounds traded
    (Amihud 2002); ar, ar2: Abdi-Ranaldo spread and its unclipped square; vol: standard deviation of
    daily returns; zero: share of days with no trade or no price change (Lesmond et al. 1999); ret:
    the month's return from adjusted closes; days: trading days with a price.
    """
    from .. import costs

    traded = (volume > 0) & (close > 0)
    r = adj.pct_change(fill_method=None).where(adj.shift().notna())
    r = r.mask(r.abs() > 0.5)  # a 50% day in these names is almost always a bad tick
    value = (close * volume / 100).where(traded)
    bad = (high <= 0) | (low <= 0) | (close <= 0) | (high <= low) | ~traded
    h, lo, c = high.mask(bad), low.mask(bad), close.mask(bad)
    month_end = adj.resample("ME").last()
    frames = {
        "ret": month_end.pct_change(fill_method=None),
        "value_gbp": value.resample("ME").median(),
        "amihud": (r.abs() / (value / 1e6)).where(value > 0).resample("ME").mean(),
        "ar": costs.abdi_ranaldo(h, lo, c),
        "ar2": costs.abdi_ranaldo(h, lo, c, squared=True),
        "vol": r.resample("ME").std(),
        "zero": ((~traded) | (r == 0)).where(adj.notna()).resample("ME").mean(),
        "days": adj.notna().resample("ME").sum(),
    }
    out = pd.concat({k: v.stack() for k, v in frames.items()}, axis=1)
    out.index.names = ["date", "ticker"]
    return out[out["days"] >= 10].reset_index()


def fetch_event(
    root: Path | None = None, start: str = "2009-01-01", end: str = "2019-01-01"
) -> pd.DataFrame:  # pragma: no cover - network
    """Daily bars of the AIM and main-market groups, reduced to a monthly panel, plus daily returns around the two dates."""
    import yfinance as yf

    base = root or store.data_root()
    groups = event_groups(base)
    kw = dict(start=start, end=end, interval="1d", auto_adjust=False, progress=False)
    raw = yf.download(groups["yahoo"].tolist(), threads=True, **kw)
    missing = [t for t in groups["yahoo"] if t not in raw["Close"] or raw["Close"][t].isna().all()]
    if missing:  # Yahoo drops some tickers under load; one slower retry recovers most of them
        again = yf.download(missing, threads=False, **kw)
        if isinstance(again.columns, pd.MultiIndex) and len(again):
            raw = raw.drop(columns=missing, level=1, errors="ignore").join(again, how="outer")
    raw.index = pd.to_datetime(raw.index).tz_localize(None)
    high, low, close, adj, volume = (raw[f].astype(float) for f in ("High", "Low", "Close", "Adj Close", "Volume"))
    out = event_measures(high, low, close, adj, volume)
    out = out.merge(groups.rename(columns={"yahoo": "ticker"}), on="ticker")
    out.to_csv(base / EVENT_FILE, index=False)
    store.record(
        EVENT_FILE, "Yahoo Finance via yfinance, daily OHLCV of AIM and FTSE 350 companies reduced to monthly measures", base
    )
    daily = adj.loc["2012-07-01":"2014-12-31"].pct_change(fill_method=None)
    daily = daily.mask(daily.abs() > 0.5).iloc[1:].dropna(how="all", axis=1)
    daily.to_csv(base / EVENT_DAILY_FILE)
    store.record(
        EVENT_DAILY_FILE, "Yahoo Finance via yfinance, daily returns from adjusted closes, July 2012 to December 2014", base
    )
    return out


def event_panel(root: Path | None = None) -> pd.DataFrame:
    """Monthly panel: date, ticker, ret, value_gbp, amihud, ar, ar2, vol, zero, days, group."""
    return pd.read_csv(store.path(EVENT_FILE, root), parse_dates=["date"])


def event_daily(root: Path | None = None) -> pd.DataFrame:
    """Daily returns (columns: Yahoo tickers), July 2012 to December 2014."""
    return pd.read_csv(store.path(EVENT_DAILY_FILE, root), index_col=0, parse_dates=True).astype(float)


# --- Day 11: daily returns for the short-seller event studies -----------------------------------------
DAILY_FILE = "yahoo_ftse350_daily.csv"


def fetch_daily(root: Path | None = None, start: str = "2012-06-01") -> pd.DataFrame:  # pragma: no cover - network
    """Daily returns of today's FTSE 350 from adjusted closes, rounded to 1e-6; |r| > 50% treated as a bad tick."""
    import yfinance as yf

    base = root or store.data_root()
    tickers = pd.read_csv(base / CONSTITUENTS_FILE)["yahoo"].tolist()
    raw = yf.download(tickers, start=start, interval="1d", auto_adjust=True, progress=False, threads=True)
    close = raw["Close"]
    close.index = pd.to_datetime(close.index).tz_localize(None)
    r = close.pct_change(fill_method=None).where(close.shift().notna())
    r = r.mask(r.abs() > 0.5).iloc[1:].dropna(how="all", axis=1).round(6)
    r.to_csv(base / DAILY_FILE)
    store.record(DAILY_FILE, "Yahoo Finance via yfinance, daily returns from adjusted closes", base)
    return r


def daily(root: Path | None = None) -> pd.DataFrame:
    """Daily returns of today's FTSE 350 (columns: Yahoo tickers), June 2012 on."""
    return pd.read_csv(store.path(DAILY_FILE, root), index_col=0, parse_dates=True).astype(float)


# --- Day 12: index and gilt-fund levels for the shock studies -----------------------------------------
INDEX_FILE = "yahoo_uk_indices_daily.csv"
INDICES = {
    "^FTSE": "FTSE 100",
    "^FTMC": "FTSE 250",
    "^FTAS": "FTSE All-Share",
    "IGLT.L": "Gilts, all maturities",
    "IGLS.L": "Gilts, 0-5 years",
    "GLTL.L": "Gilts, 15+ years",
    "INXG.L": "Index-linked gilts",
}


def fetch_indices(root: Path | None = None, start: str = "2008-01-01") -> pd.DataFrame:  # pragma: no cover - network
    """Daily closes of UK share indices (price only) and gilt funds (adjusted for distributions)."""
    import yfinance as yf

    base = root or store.data_root()
    base.mkdir(parents=True, exist_ok=True)
    raw = yf.download(list(INDICES), start=start, interval="1d", auto_adjust=True, progress=False, threads=True)
    close = raw["Close"][list(INDICES)]
    close.index = pd.to_datetime(close.index).tz_localize(None)
    close.to_csv(base / INDEX_FILE)
    store.record(INDEX_FILE, "Yahoo Finance via yfinance, daily closes of FTSE indices and gilt funds", base)
    return close


def indices(root: Path | None = None) -> pd.DataFrame:
    """Daily closes (columns: Yahoo symbols of ``INDICES``)."""
    return pd.read_csv(store.path(INDEX_FILE, root), index_col=0, parse_dates=True).astype(float)
