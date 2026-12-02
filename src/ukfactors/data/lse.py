"""The London Stock Exchange's own lists of all its companies, 2012-2016: which shares were on AIM.

The Exchange published a monthly spreadsheet, "list of all companies", giving each company's
market (Main Market or AIM), sector and value. Five copies kept by the Internet Archive's Wayback
Machine, from January 2012 to October 2016, are the source for the AIM experiment's groups (ADR
0020): a treated company must be on AIM in all five, and no control company may be on AIM in any.
The files give names, not tickers, so each treated ticker carries its name in the files, and a
validation check confirms every one. Stored locally only.
"""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

from . import store
from .fca import norm

# list date -> Wayback Machine capture of londonstockexchange.com/statistics/companies-and-issuers/list-of-all-companies.xls
SNAPSHOTS = {
    "2012-01-31": "20120302145042",
    "2012-12-31": "20130207035934",
    "2014-02-28": "20140406195423",
    "2015-02-28": "20150329201026",
    "2016-10-31": "20161201133742",
}
URL = "http://web.archive.org/web/{ts}id_/http://www.londonstockexchange.com/statistics/companies-and-issuers/list-of-all-companies.xls"
FILE = "lse/lse_all_companies_{date}.xls"
_SHORT = r"\b(HLDGS|HLDG|LD|PLC|GRP|INTL|LIMITED|S A|SA|CORP|INC)\b"


def key(name: str) -> str:
    """``fca.norm`` plus the Exchange's abbreviations, for matching today's names to its lists."""
    return " ".join(re.sub(_SHORT, " ", norm(name)).split())


def fetch(root: Path | None = None) -> list[Path]:  # pragma: no cover - network
    """Download the five archived lists."""
    import urllib.request

    base = root or store.data_root()
    out = []
    for date, ts in SNAPSHOTS.items():
        p = base / FILE.format(date=date)
        p.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(URL.format(ts=ts), timeout=120) as r:
            p.write_bytes(r.read())
        store.record(FILE.format(date=date), URL.format(ts=ts), base)
        out.append(p)
    return out


def load(root: Path | None = None) -> pd.DataFrame:
    """All five lists stacked: date, company (as printed, stripped), market, sector, cap (GBP m)."""
    frames = []
    for date in SNAPSHOTS:
        v = pd.read_excel(store.path(FILE.format(date=date), root), sheet_name=0, header=6)
        v = v[v["Company"].notna()]
        frames.append(
            pd.DataFrame(
                {
                    "date": pd.Timestamp(date),
                    "company": v["Company"].astype(str).str.strip(),
                    "market": v["Market"].astype(str).str.strip(),
                    "sector": v["Sector"].astype(str),
                    "cap": pd.to_numeric(v["Mkt Cap £m"], errors="coerce"),
                }
            )
        )
    return pd.concat(frames, ignore_index=True)


def on_aim_throughout(lists: pd.DataFrame, names: dict[str, tuple[str, ...]]) -> pd.Series:
    """For each ticker, whether one of its printed names is on AIM in every list."""
    aim = lists[lists["market"] == "AIM"].groupby("date")["company"].apply(set)
    return pd.Series({t: all(any(n in s for n in ns) for s in aim) for t, ns in names.items()}, dtype=bool)


def ever_on_aim(lists: pd.DataFrame, companies: pd.Series) -> pd.Series:
    """Whether each name (today's spelling) matches, after ``key``, a company on AIM in any list."""
    aim = set(lists.loc[lists["market"] == "AIM", "company"].map(key))
    return companies.map(key).isin(aim)
