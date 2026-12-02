"""FCA short-position disclosures: every net short position of 0.5% or more in a UK share, 2012-2026.

Under the UK's version of the EU Short Selling Regulation, a holder must tell the FCA of a net short
position of 0.1% of a company's issued shares, and the FCA publishes it once it reaches 0.5%, and
again at each 0.1% step, up or down. A disclosure below 0.5% marks the position falling under
the public threshold. The FCA's file (``short-positions-daily-update.xlsx``) keeps every
disclosure since November 2012. Its last sheet is titled "Historic Disclosures 10.07.2026": individual
disclosures stop there, when the new regime replaced them with figures by issuer (ADR 0021).

The file is downloaded and kept locally only; the FCA's website terms govern its reuse. Issuers are
matched to today's FTSE 350 by name (with a short list of aliases), so the sample is the survivor
sample of the other stock-level days.
"""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd

from . import store

URL = "https://www.fca.org.uk/publication/data/short-positions-daily-update.xlsx"
FILE = "fca_short_positions.xlsx"
THRESHOLD = 0.5  # the public disclosure threshold, % of issued shares

# FTSE 350 names (Wikipedia) that the FCA spells differently, normalised as by ``norm``
ALIASES = {
    "HOWDENS JOINERY": "HOWDEN JOINERY",
    "RECKITT": "RECKITT BENCKISER",
    "SAINSBURY S": "J SAINSBURY",
    "WETHERSPOONS": "J D WETHERSPOON",
    "YOUNG S": "YOUNG AND S BREWERY",
    "B AND M": "B AND M EUROPEAN VALUE RETAIL",
    "IHG HOTELS AND RESORTS": "INTERCONTINENTAL HOTELS",
    "AIRLINES": "CONSOLIDATED AIRLINES S A",
    "JD SPORTS": "JD SPORTS FASHION",
    "DCC ENERGY": "DCC",
    "AUTOTRADER": "AUTO TRADER",
    "MICHAEL PAGE": "PAGEGROUP",
    "WHSMITH": "WH SMITH",
    "EUROWAG": "W A G PAYMENT SOLUTIONS",
}
_LEGAL = (
    "PUBLIC LIMITED COMPANY|PLC|P L C|LIMITED|LTD|GROUP|HOLDINGS|HOLDING|THE|CO|COMPANY|INTERNATIONAL|ORD|AG|NV|N V|SE|INC|"
    "CORPORATION|CORP|UTS"
)
_DROP = r"\b(" + _LEGAL + r")\b"


def norm(name: str) -> str:
    """Upper case, '&' as AND, punctuation and legal forms removed."""
    s = str(name).upper().replace("&", " AND ")
    s = re.sub(r"[^A-Z0-9 ]", " ", s)
    s = " ".join(s.split())
    s = re.sub(_DROP, " ", s)
    s = " ".join(s.split())
    return ALIASES.get(s, s)


def fetch(root: Path | None = None) -> Path:  # pragma: no cover - network
    return store.download(URL, FILE, root)


def load(root: Path | None = None) -> pd.DataFrame:
    """Raw disclosures: holder, issuer, isin, position (% of shares), date."""
    d = pd.read_excel(store.path(FILE, root))
    d.columns = ["holder", "issuer", "isin", "position", "date"]
    d["date"] = pd.to_datetime(d["date"])
    return d


def clean(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    """Drop exact duplicates; where one holder reports two values for one share on one day keep the larger.

    Returns the cleaned disclosures sorted by holder, ISIN and date, and the counts of what was removed.
    """
    exact = int(raw.duplicated().sum())
    d = raw.drop_duplicates()
    key = ["holder", "isin", "date"]
    conflicts = int((d.groupby(key)["position"].nunique() > 1).sum())
    d = d.sort_values([*key, "position"]).drop_duplicates(key, keep="last")
    d = d.sort_values(key).reset_index(drop=True)
    return d, {"rows": len(raw), "exact duplicates": exact, "same-day conflicts": conflicts, "kept": len(d)}


def spells(d: pd.DataFrame, stale_days: int = 365) -> pd.DataFrame:
    """Public positions as spells: holder, isin, start, end (exclusive; NaT if still open), value.

    A disclosure sets the holder's public position from its date until the holder's next disclosure in
    the same share; a value below the threshold sets it to zero. A position never closed by a holder
    who then made no disclosure in any share for ``stale_days`` before the file ends (a fund that
    wound down) is ended the day after the holder's last disclosure.
    """
    d = d.sort_values(["holder", "isin", "date"])
    nxt = d.groupby(["holder", "isin"])["date"].shift(-1)
    last = d.groupby("holder")["date"].transform("max")
    stale = nxt.isna() & (last < d["date"].max() - pd.Timedelta(days=stale_days))
    nxt = nxt.where(~stale, last + pd.Timedelta(days=1))
    out = pd.DataFrame(
        {
            "holder": d["holder"].to_numpy(),
            "isin": d["isin"].to_numpy(),
            "start": d["date"].to_numpy(),
            "end": nxt.to_numpy(),
            "value": np.where(d["position"].to_numpy() >= THRESHOLD, d["position"].to_numpy(), 0.0),
        }
    )
    return out[out["value"] > 0].reset_index(drop=True)


def at_dates(sp: pd.DataFrame, dates: pd.DatetimeIndex) -> pd.DataFrame:
    """Short interest by ISIN at each date: total public position (%) and number of holders (long format)."""
    rows = []
    starts = sp["start"].to_numpy()
    ends = sp["end"].fillna(pd.Timestamp.max).to_numpy()
    for t in dates:
        live = sp[(starts <= np.datetime64(t)) & (ends > np.datetime64(t))]
        g = live.groupby("isin")["value"].agg(["sum", "size", "max"])
        g["date"] = t
        rows.append(g.reset_index())
    out = pd.concat(rows, ignore_index=True)
    return out.rename(columns={"sum": "si", "size": "holders", "max": "largest"})


def events(d: pd.DataFrame) -> pd.DataFrame:
    """Openings (a holder's position rises to the threshold from below) and closings (it falls below)."""
    d = d.sort_values(["holder", "isin", "date"])
    above = d["position"] >= THRESHOLD
    before = above.groupby([d["holder"], d["isin"]]).shift(1, fill_value=False).astype(bool)
    kind = np.where(above & ~before, "open", np.where(~above & before, "close", ""))
    out = d.assign(kind=kind)
    return out[out["kind"] != ""][["holder", "isin", "date", "position", "kind"]].reset_index(drop=True)


def match(constituents: pd.DataFrame, d: pd.DataFrame) -> pd.Series:
    """Yahoo ticker -> ISIN, by normalised name; companies the FCA never lists get no ISIN."""
    names = d.sort_values("date").groupby("isin")["issuer"].last().map(norm)
    lookup: dict[str, str] = {}
    for isin, n in names.items():
        lookup.setdefault(n, str(isin))
    keys = constituents["company"].map(norm)
    out = pd.Series(keys.map(lookup).to_numpy(), index=constituents["yahoo"].to_numpy())
    return out.dropna()
