"""Trading costs and stamp duty: spreads estimated from daily prices, turnover, and net factor premia.

A factor premium is earned on paper. To collect it an investor trades, and in the UK every purchase
of shares on the main market pays 0.5% stamp duty (SDRT) on top of the bid-ask spread. This
module measures what that leaves.

* **Spreads.** No free UK bid-ask data exist, so effective spreads are estimated from daily high,
  low and close prices: Abdi and Ranaldo (2017), from the close's position relative to the day's
  mid-range, and Corwin and Schultz (2012), from two-day high-low ranges. Both are averaged over
  the days of a month, negative estimates set to zero, as the papers do.
* **Turnover.** A long/short strategy's legs are equally weighted. Between rebalances weights drift
  with returns; at a rebalance the trade in each stock is the gap between the new target and the
  drifted weight. ``band`` keeps a holding until it falls out of a wider group, the "buy/hold
  spread" of Novy-Marx and Velikov (2016).
* **Costs.** Each trade pays half the stock's spread. Purchases in the long leg pay stamp duty.
  The short leg pays a borrowing fee; covering a short is a purchase, and pays stamp duty only
  if ``stamp_on_cover`` (intermediaries and CFDs are relieved).

Conventions follow ``momentum`` (ADR 0010): a signal dated month ``t`` is known at the end of
``t`` and held over month ``t + 1``.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import cast

import numpy as np
import pandas as pd
from numpy.typing import NDArray

Array = NDArray[np.float64]
STAMP = 0.005  # UK stamp duty reserve tax on purchases of main-market shares
CS_K = 3 - 2 * np.sqrt(2)


# ------------------------------------------------------------------ spread estimators


def abdi_ranaldo(high: pd.DataFrame, low: pd.DataFrame, close: pd.DataFrame, squared: bool = False) -> pd.DataFrame:
    """Abdi-Ranaldo (2017) effective spread, one estimate per stock and month.

    s^2 = 4 E[(c_t - eta_t)(c_t - eta_{t+1})], with c the log close and eta the log mid-range
    (log high + log low) / 2; the expectation is the month's average over consecutive days, and a
    negative month is set to zero before the square root. With ``squared`` the month's s^2 is
    returned unclipped, so that it can be pooled before the root is taken (``pooled_spread``).
    """
    c = cast(pd.DataFrame, np.log(close))
    eta = cast(pd.DataFrame, (np.log(high) + np.log(low)) / 2)
    prod = (c - eta) * (c - eta.shift(-1))
    s2 = 4 * prod.resample("ME").mean()
    return s2 if squared else np.sqrt(s2.clip(lower=0.0))


def corwin_schultz(high: pd.DataFrame, low: pd.DataFrame) -> pd.DataFrame:
    """Corwin-Schultz (2012) spread from two-day high-low ranges, averaged over the month (negatives set to zero)."""
    hl = np.log(high / low) ** 2
    beta = hl + hl.shift(-1)
    h2 = np.maximum(high, high.shift(-1))
    l2 = np.minimum(low, low.shift(-1))
    gamma = np.log(h2 / l2) ** 2
    alpha = (np.sqrt(2 * beta) - np.sqrt(beta)) / CS_K - np.sqrt(gamma / CS_K)
    s = 2 * (np.exp(alpha) - 1) / (1 + np.exp(alpha))
    return s.clip(lower=0.0).resample("ME").mean()


def simulate_quotes(spread: float, vol: float = 0.02, days: int = 2000, ticks: int = 390, seed: int = 0) -> pd.DataFrame:
    """Daily high, low and close of trades that bounce between bid and ask around a random-walk midpoint.

    Each tick is a trade at mid x exp(+-spread/2) with equal probability; the daily high and low are
    over the day's trades and the close is the last trade. Used to check the estimators.
    """
    rng = np.random.default_rng(seed)
    mid = np.cumsum(rng.normal(0.0, vol / np.sqrt(ticks), (days, ticks)).ravel()).reshape(days, ticks)
    side = rng.choice([-1.0, 1.0], (days, ticks))
    px = np.exp(mid + side * spread / 2)
    idx = pd.bdate_range("2000-01-03", periods=days)
    return pd.DataFrame({"high": px.max(axis=1), "low": px.min(axis=1), "close": px[:, -1]}, idx)


def isotonic_decreasing(y: Array) -> Array:
    """Least-squares fit of a non-increasing sequence (pool-adjacent-violators); NaNs are left out and kept."""
    out = np.full(len(y), np.nan)
    ok = np.flatnonzero(np.isfinite(y))
    blocks: list[list[float]] = []  # [value, weight, count]
    for v in y[ok]:
        blocks.append([float(v), 1.0, 1])
        while len(blocks) > 1 and blocks[-2][0] < blocks[-1][0]:
            v2, w2, n2 = blocks.pop()
            v1, w1, n1 = blocks.pop()
            blocks.append([(v1 * w1 + v2 * w2) / (w1 + w2), w1 + w2, n1 + n2])
    fitted = np.concatenate([np.full(n, v) for v, _, n in blocks]) if blocks else np.array([])
    out[ok] = fitted
    return out


def pooled_spread(
    s2: pd.DataFrame, size: pd.DataFrame, groups: int = 10, window: int = 24, monotone: bool = True
) -> pd.DataFrame:
    """Spread for each stock and month from s^2 pooled over its liquidity group and the trailing ``window`` months.

    A single stock-month's estimate is mostly noise for a liquid stock, and clipping negative months
    at zero before averaging biases it upwards (by about 0.2-0.4% for daily volatility of 1-2%,
    whatever the true spread). Averaging the unclipped s^2 over the stocks in the same group of
    trailing value traded, and over ``window`` months, before the square root removes that bias.
    With ``monotone`` the group levels are fitted each month as non-increasing in liquidity
    (isotonic regression), so noise cannot make a more liquid group dearer to trade.
    """
    s2m = s2.rolling(window, min_periods=window // 2).mean()
    sz = size.reindex_like(s2).rolling(12, min_periods=1).median()
    grp = np.ceil(sz.rank(axis=1, pct=True) * groups).clip(1, groups)
    levels = pd.DataFrame({g: s2m.where(grp == g).mean(axis=1) for g in range(1, groups + 1)})
    if monotone:
        levels = levels.apply(lambda row: pd.Series(isotonic_decreasing(row.to_numpy(dtype=float)), row.index), axis=1)
    spread = np.sqrt(levels.clip(lower=0.0))
    out = pd.DataFrame(np.nan, s2.index, s2.columns)
    for g in range(1, groups + 1):
        out = out.mask(grp == g, spread[g], axis=0)
    return out


# ------------------------------------------------------------------ portfolios and turnover


def legs(
    signal: pd.DataFrame, share: float = 0.1, band: float | None = None, min_stocks: int = 30
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Equal-weighted long (top ``share``) and short (bottom ``share``) target weights, each leg summing to one.

    With ``band`` a holding stays in its leg while it remains in the top (bottom) ``band`` fraction,
    and new names enter only from the top (bottom) ``share``.
    """
    pct = signal.rank(axis=1, pct=True)
    n = signal.notna().sum(axis=1)
    ok = n >= min_stocks
    long_in, short_in = pct > 1 - share, pct <= share
    if band is None:
        long_m, short_m = long_in, short_in
    else:
        lv, sv = np.zeros(signal.shape, bool), np.zeros(signal.shape, bool)
        li, si, lk, sk = long_in.to_numpy(), short_in.to_numpy(), (pct > 1 - band).to_numpy(), (pct <= band).to_numpy()
        for t in range(len(signal)):
            prev_l = lv[t - 1] if t else np.zeros(signal.shape[1], bool)
            prev_s = sv[t - 1] if t else np.zeros(signal.shape[1], bool)
            lv[t] = li[t] | (prev_l & lk[t])
            sv[t] = si[t] | (prev_s & sk[t])
        long_m = pd.DataFrame(lv, signal.index, signal.columns)
        short_m = pd.DataFrame(sv, signal.index, signal.columns)
    long_m, short_m = long_m.where(ok, False).astype(float), short_m.where(ok, False).astype(float)
    wl = long_m.div(long_m.sum(axis=1).replace(0, np.nan), axis=0).fillna(0.0)
    ws = short_m.div(short_m.sum(axis=1).replace(0, np.nan), axis=0).fillna(0.0)
    return wl, ws


def smooth(weights: pd.DataFrame, k: int) -> pd.DataFrame:
    """Average of the last ``k`` months' targets: a Jegadeesh-Titman holding period, rebalanced to the cohort average."""
    return weights.rolling(k, min_periods=k).mean().fillna(0.0)


@dataclass(frozen=True)
class Leg:
    gross: pd.Series  # leg return in month t + 1 from weights set at the end of month t
    traded: pd.Series  # sum |trade| at the rebalance that starts the month (one-way, per unit of leg capital)
    bought: pd.Series  # sum of positive trades
    sold: pd.Series  # sum of negative trades
    spread_cost: pd.Series  # sum |trade| x half-spread


def run_leg(weights: pd.DataFrame, returns: pd.DataFrame, spread: pd.DataFrame) -> Leg:
    """Return, trades and spread cost of one leg held with ``weights`` (set at month end, earned next month)."""
    r = returns.reindex(index=weights.index, columns=weights.columns).fillna(0.0).to_numpy()
    s = spread.reindex(index=weights.index, columns=weights.columns).to_numpy()
    w = weights.to_numpy()
    n_t = len(weights)
    gross, traded, bought, sold, sc = (np.full(n_t, np.nan) for _ in range(5))
    drifted = np.zeros(w.shape[1])
    for t in range(n_t - 1):
        trade = w[t] - drifted
        half = np.nan_to_num(s[t], nan=np.nanmedian(s[t]) if np.isfinite(s[t]).any() else 0.0) / 2
        traded[t + 1] = np.abs(trade).sum()
        bought[t + 1] = trade.clip(min=0).sum()
        sold[t + 1] = -trade.clip(max=0).sum()
        sc[t + 1] = (np.abs(trade) * half).sum()
        grown = w[t] * (1 + r[t + 1])
        gross[t + 1] = grown.sum() - w[t].sum()
        total = grown.sum()
        drifted = grown / total if total > 0 else np.zeros_like(grown)
    idx = weights.index
    return Leg(*(pd.Series(x, idx) for x in (gross, traded, bought, sold, sc)))


@dataclass(frozen=True)
class Net:
    gross: pd.Series
    spread: pd.Series  # spread cost, both legs
    stamp: pd.Series  # stamp duty
    borrow: pd.Series  # short borrowing fee
    turnover: pd.Series  # one-way traded value, both legs, per unit of long capital
    long: Leg
    short: Leg

    @property
    def cost(self) -> pd.Series:
        return self.spread + self.stamp + self.borrow

    @property
    def net(self) -> pd.Series:
        return self.gross - self.cost


def long_short(
    wl: pd.DataFrame,
    ws: pd.DataFrame,
    returns: pd.DataFrame,
    spread: pd.DataFrame,
    stamp: float = STAMP,
    borrow: float = 0.01,
    stamp_on_cover: bool = False,
    spread_scale: float = 1.0,
    warmup: int = 1,
) -> Net:
    """Gross and net long/short return, with the costs taken in the month the trades start."""
    lg, sh = run_leg(wl, returns, spread), run_leg(ws, returns, spread)
    active = (wl.sum(axis=1) > 0).shift(1, fill_value=False)
    gross = (lg.gross - sh.gross).where(active)
    sp = spread_scale * (lg.spread_cost + sh.spread_cost)
    duty = stamp * (lg.bought + (sh.sold if stamp_on_cover else 0.0))
    fee = pd.Series(borrow / 12, gross.index)
    keep = gross.notna()
    keep &= keep.cumsum() > warmup  # the first month only builds the book from cash
    return Net(gross[keep], sp[keep], duty[keep], fee[keep], (lg.traded + sh.traded)[keep], lg, sh)


def break_even(n: Net) -> float:
    """Multiple of the estimated trading costs (spread and stamp duty) at which the net premium is zero."""
    trading = (n.spread + n.stamp).mean()
    return float((n.gross.mean() - n.borrow.mean()) / trading) if trading > 0 else float("inf")


def table(nets: dict[str, Net]) -> pd.DataFrame:
    """Annualised gross and net premia, the cost components, turnover, Sharpe ratios and the break-even multiple."""
    rows = {}
    for name, n in nets.items():
        rows[name] = {
            "months": len(n.gross),
            "gross": 12 * n.gross.mean(),
            "spread": 12 * n.spread.mean(),
            "stamp": 12 * n.stamp.mean(),
            "borrow": 12 * n.borrow.mean(),
            "net": 12 * n.net.mean(),
            "turnover": 12 * n.turnover.mean(),
            "sharpe_gross": np.sqrt(12) * n.gross.mean() / n.gross.std(ddof=1),
            "sharpe_net": np.sqrt(12) * n.net.mean() / n.net.std(ddof=1),
            "break_even": break_even(n),
        }
    return pd.DataFrame(rows).T
