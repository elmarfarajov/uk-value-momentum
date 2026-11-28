# Costs and stamp duty: what UK factor premia leave after trading

*Day 9 of 15 · uk-value-momentum v0.9.0*

## Summary

A factor premium is earned on paper, by a portfolio that changes its holdings every month at no
cost. An investor who wants it must trade. In the UK each purchase of shares on the main market
also pays 0.5% stamp duty (stamp duty reserve tax), a cost almost no other large market charges.
This note measures what is left. It works in four steps:

1. **Spreads.** Free UK bid-ask data do not exist, so effective spreads are estimated from Yahoo's
   daily high, low and close prices. Abdi and Ranaldo (2017) is the main estimator and Corwin and
   Schultz (2012) the check.
2. **Turnover.** Three stock-level long/short strategies are built on today's FTSE 350: momentum
   (12-1), short-term reversal (one month) and long-term reversal (60-13, a price-based stand-in
   for value). Every trade is accounted for.
3. **Costs.** Each trade pays half the stock's spread, purchases in the long leg pay stamp duty,
   and the short leg pays a 1% borrowing fee.
4. **Trading less.** Exit bands and longer holding periods.

The sample runs from March 2005 to September 2026, 259 months.

Findings:

1. **The usual way of applying high-low estimators reads high.** In simulated trades with no
   spread at all and 2% daily volatility, the monthly Abdi-Ranaldo estimate, clipped at zero and
   then averaged, reads 0.41%. Corwin-Schultz reads 0.81%. Pooling the unclipped estimate over
   stocks and months before taking the square root removes the bias. It does not remove the
   noise, which is worth about a 0.3% spread even over 24 years of one stock's days.
2. **UK spreads by liquidity.** Pooled within deciles of value traded, the median since 2015 is
   1.52% in the least liquid tenth of today's FTSE 350 and 0.51% in the middle. It is 0.18% in the
   ninth decile and below the estimator's resolution in the tenth.
3. **Momentum trades 14 times its capital a year:** buys plus sells, both legs. Short-term reversal
   trades 42 times and long-term reversal 8.
4. **Momentum's 6.7% gross premium becomes −0.4% net.** The costs are spread 4.4%, stamp duty 1.8%
   and borrowing 1.0% a year. Momentum breaks even at 0.93 times the estimated trading costs.
   Short-term reversal's 6.0% becomes −13.5%. Long-term reversal's 3.9% becomes −0.5%.
5. **Stamp duty is the difference.** Without it momentum would net +1.3% a year. With the duty
   also charged on buying back shorts, it nets −2.2%. At the 2% rate charged before 1984, it would
   net −5.7%. Stamp duty is the one cost here known exactly.
6. **Trading less recovers part of the premium.** Holding a winner until it leaves the top 20%
   (instead of the top 10%) cuts turnover from 14 to 8.6 times a year and costs only a point of
   gross premium. It nets +0.9% (Sharpe 0.04), and breaks even at 1.23 times the estimated costs.
   Longer holding periods lose the signal faster than they save costs: 12-month holding earns
   almost nothing gross.
7. **Published factors.** Charged the replica's monthly costs, AQR's survivorship-free UK momentum
   keeps 6.3% of its 13.5% a year. Its Sharpe ratio falls from 0.88 to 0.41. Exeter's keeps 3.5%
   of 11.0% to 2016. Because the published factors trade less than the replica, these are upper
   bounds on their costs.

The UK momentum premium is real on paper and marginal in practice. It survives costs only for an
investor who trades with discipline and is relieved of stamp duty, or whose costs are below these
estimates.

## 1. Data

**Prices.** These are the month-end closes of today's FTSE 350 from Yahoo Finance, as in Days 2, 3
and 6 (the survivor sample, ADR 0003, cleaned by ADR 0011). Its returns are biased upward, and
it is used here, as before, to compare one strategy with another. The headline costs are also
charged to AQR's and Exeter's survivorship-free factors.

**Liquidity.** For each of the 349 companies with data, Yahoo's daily unadjusted high, low, close
and volume, 1999 to October 2026, are reduced to one row per stock and month. Each row holds the
Abdi-Ranaldo estimate and its unclipped square, the Corwin-Schultz estimate, the median daily
value traded in pounds, and two quality fields (ADR 0019). Only these monthly rows are stored,
locally.

The daily bars need cleaning:

- **Days without a range.** A day with high equal to low, or no volume, carries no information
  and is dropped. Some of Yahoo's early bars have this for every day (Vodafone in 2000).
- **Pinned closes.** Some early bars copy the close into the low every day, with a high far above:
  Vodafone in 2005 has a close equal to the low on every day and a high 15% higher. That alone
  made the most liquid decile's spread read 3-4% in 2003-2007. A stock-month whose close sits on
  the high or the low on more than half its days is dropped.
- **Start date.** Even after cleaning, estimates before 2005 are erratic: middle deciles read zero
  and liquid deciles read dearer than illiquid ones. The cost analysis therefore starts in 2005,
  with two years of history to pool.

## 2. Estimating spreads from daily prices

**Abdi-Ranaldo.** Let c be the log close and η the log mid-range, (log high + log low) / 2. If
trades bounce between bid and ask around an efficient price, then

    s² = 4 E[(c_t − η_t)(c_t − η_{t+1})]

The close sits half a spread from the mid, while the mid-range sits near the mid, so the product
picks up the spread. **Corwin-Schultz** instead compares the high-low range over one day with that
over two days. Volatility scales with time and the spread does not, which separates the two.

**The clipping bias.** Both papers estimate a month at a time and set a negative month to zero. A
spread cannot be negative, but zeroing the negative months and keeping the positive ones biases
the average upward. A simulation shows how much. Trades are drawn at mid × exp(±s/2) around a
random walk with 2% daily volatility, 390 trades a day, over 6,000 days:

| True spread | Abdi-Ranaldo, clipped monthly | Corwin-Schultz, clipped monthly | Abdi-Ranaldo, pooled |
|---|---|---|---|
| 0.0% | 0.41% | 0.81% | 0.08% |
| 0.1% | 0.42% | 0.83% | 0.14% |
| 0.2% | 0.43% | 0.88% | 0.22% |
| 0.5% | 0.53% | 1.06% | 0.51% |
| 1.0% | 0.90% | 1.39% | 1.01% |
| 2.0% | 1.96% | 2.15% | 2.01% |

![Estimators](../images/tc-estimator.png)

- **The clipped estimators have a floor.** Below about 0.5% they report the noise, not the spread.
- **Corwin-Schultz reads high everywhere** in this setting, which has no overnight returns.
- **Pooled estimates are unbiased.** Averaging the unclipped s² first, and taking the root last,
  gives estimates within 0.08 points of the truth.
- **Noise remains.** The standard error of the pooled s² over 6,000 days is about 1 × 10⁻⁵, which
  corresponds to a spread of about 0.3%. One stock cannot resolve a spread smaller than that.

**Pooling (ADR 0019).** Each month, stocks are sorted into deciles of their trailing 12-month
median value traded. Each decile's s² is the average of its stocks' unclipped s² over the
trailing 24 months. The ten levels are then fitted by isotonic regression, so that a more liquid
decile cannot be dearer than a less liquid one. The spread is the square root of the fitted level,
zero where it is negative. Each stock is charged its decile's spread.

| Decile of value traded (since 2015) | 1 | 3 | 5 | 7 | 9 | 10 |
|---|---|---|---|---|---|---|
| Median daily value traded | £0.14m | £0.81m | £2.0m | £5.4m | £21m | £78m |
| Pooled Abdi-Ranaldo spread | 1.52% | 0.87% | 0.51% | 0.31% | 0.18% | 0 (unresolved) |
| Corwin-Schultz, per-stock median | 0.99% | 0.79% | 0.74% | 0.63% | 0.52% | 0.47% |

![Spreads by liquidity](../images/tc-spread-size.png)

![Spreads over time](../images/tc-spreads.png)

The pooled spread falls steadily with liquidity. Corwin-Schultz falls much less: it is lower at
the illiquid end and well above at the liquid end, where the simulation says it has a floor.
Across all stocks the median spread was 0.62% from September 2008 to June 2009, against 0.39% in
2014-2019.

The estimator has a known weakness in volatile months. In 2020 the pooled level fell to zero in
the middle deciles too, because the noise in s² grows with volatility. The costs charged in 2020
are therefore too low, not too high.

## 3. Strategies and turnover

**Strategies.** Each month the stocks are ranked on a signal known at the month's end. The top and
bottom 10% are held, equally weighted, over the next month (the conventions of ADR 0010):

- **momentum (12-1):** the return over months t−11 to t−1, skipping month t;
- **short-term reversal:** minus month t's return;
- **long-term reversal:** minus the return over months t−59 to t−12. It is a price-based proxy
  for value, since no free UK book values exist (ADR 0015).

**Accounting.** The engine holds weights, not returns. Between rebalances each leg's weights drift
with its stocks' returns. At a rebalance, the trade in each stock is the new target minus the
drifted weight. Turnover is the sum of the absolute trades, buys plus sells, in both legs, per £1
in each leg. The first month, which builds the book from cash, is left out.

On a complete synthetic panel the engine reproduces the gross return of Day 2's momentum code to
4 × 10⁻¹⁶. On the real panel the two differ by up to 0.2% in a month. Day 2's code drops a stock
whose next-month return is missing; this engine holds it at a zero return, as an investor would
until the position is closed.

| Strategy | Turnover, × capital a year | Share of the long book replaced a month |
|---|---|---|
| Momentum | 13.9 | 30% |
| Short-term reversal | 41.7 | 87% |
| Long-term reversal | 7.7 | 16% |
| Momentum, band 20% | 8.6 | 18% |
| Momentum, 12-month holding | 4.1 | 9% |

![Turnover](../images/tc-turnover.png)

Turnover is stable over time. It is a property of the signal, not of the market.

## 4. From gross to net

**Costs.**

- **Spread.** Each trade pays half its stock's estimated spread.
- **Stamp duty.** Every purchase in the long leg pays 0.5%. Covering a short is also a purchase,
  but intermediaries and contracts for difference are relieved, so the base case charges duty
  only on the long leg. A variant charges it on covering too.
- **Borrowing.** The short leg pays 1% a year.

| Strategy | Gross | Spread | Stamp duty | Borrow | Net | Sharpe gross | Sharpe net | Break-even |
|---|---|---|---|---|---|---|---|---|
| Momentum (12-1) | 6.7% | 4.4% | 1.8% | 1.0% | −0.4% | 0.28 | −0.02 | 0.93 |
| Short-term reversal | 6.0% | 13.3% | 5.2% | 1.0% | −13.5% | 0.38 | −0.86 | 0.27 |
| Long-term reversal | 3.9% | 2.5% | 0.9% | 1.0% | −0.5% | 0.24 | −0.03 | 0.87 |
| Momentum, band 20% | 5.7% | 2.7% | 1.1% | 1.0% | +0.9% | 0.27 | 0.04 | 1.23 |

![Cost stack](../images/tc-cost-stack.png)

![Gross and net](../images/tc-gross-net.png)

**Reversal.** Short-term reversal is the familiar case. Its stocks are no less liquid than
momentum's: the long leg's average liquidity decile is 5.6, against 5.1 for momentum. But it
replaces 87% of each leg every month, and so trades 42 times a year. One pound in it ends at £0.04
net.

**Momentum** is the instructive case. Its gross premium is real. Even the survivor sample's 6.7% is
below AQR's 13.5% over the same months. But the costs take all of it. Spreads are 4.4 points: 2.4
in the long leg and 2.0 in the short. A pound invested net ends at £0.45.

**Break-even.** The spread estimates are noisy, so the most robust statistic is the break-even
multiple: the fraction of the estimated trading costs at which the net premium is zero. For
momentum it is 0.93. If true spreads and duty were 7% lower than estimated, momentum would just
pay. For banded momentum it is 1.23, a margin of a quarter.

![Break-even](../images/tc-break-even.png)

## 5. Stamp duty

Stamp duty is the UK's distinctive cost, and the only one here measured without error. It was 2%
until March 1984, 1% until October 1986, and 0.5% since. AIM shares have been exempt since 2014
(Day 10 studies that change).

| Momentum, stamp duty | Net premium | Net Sharpe |
|---|---|---|
| None | +1.3% | 0.06 |
| 0.25% | +0.4% | 0.02 |
| 0.5%, long-leg purchases (base) | −0.4% | −0.02 |
| 0.5%, also on covering shorts | −2.2% | −0.09 |
| 1% | −2.2% | −0.09 |
| 2% | −5.7% | −0.24 |
| Momentum, band 20%, no duty | +2.0% | 0.09 |

![Stamp duty](../images/tc-stamp.png)

At 0.5% the duty costs momentum 1.8 points a year: 3.5 purchases of the whole long book a year,
times 0.5%. That is the gap between a premium that pays and one that does not. Three groups of
investors face different costs:

- **A long-only investor** pays the duty on every purchase.
- **A hedge fund trading through CFDs** pays none, but pays financing instead.
- **A market maker** is relieved.

The momentum premium, such as it is after costs, belongs to the last two.

## 6. Trading less

Two standard ways to trade less:

- **Banding** (Novy-Marx and Velikov, 2016): a stock enters the long leg only from the top 10%,
  but stays until it falls out of the top b.
- **Holding periods** (Jegadeesh and Titman, 1993): the target is the average of the last k
  months' deciles.

| Momentum | Turnover | Gross | Net | Break-even |
|---|---|---|---|---|
| Decile, monthly | 13.9 | 6.7% | −0.4% | 0.93 |
| Band 15% | 10.3 | 5.8% | +0.2% | 1.04 |
| Band 20% | 8.6 | 5.7% | +0.9% | 1.23 |
| Band 30% | 6.8 | 4.7% | +0.7% | 1.23 |
| Band 50% | 5.2 | 3.7% | +0.5% | 1.21 |
| Hold 3 months | 8.2 | 4.8% | +0.2% | 1.06 |
| Hold 6 months | 5.9 | 2.5% | −1.1% | 0.57 |
| Hold 12 months | 4.1 | 0.1% | −2.8% | −0.50 |

![Banding](../images/tc-banding.png)

Banding works better than holding. A band keeps the stocks whose signal is still strong and only
lets go of those whose signal has faded. A holding period keeps every old cohort, including
stocks that have stopped being winners. On this panel the gross premium falls from 6.7% for
monthly deciles to 2.5% for 6-month and 0.1% for 12-month holding, so averaging over 6 or 12
months loses more premium than it saves in costs. The best band, 20%, still nets only +0.9% a year: positive, but with a Sharpe
ratio of 0.04.

## 7. The published factors

AQR's and Exeter's UK momentum factors are free of survivorship bias, but they are gross. The
replica's monthly cost, 7.2% a year on average, is charged to them:

| | Months | Gross | Less the replica's cost | Less the banded replica's cost |
|---|---|---|---|---|
| AQR UMD (sterling) | 257 | 13.5% | 6.3% | 8.6% |
| Exeter UMD | 136 (to June 2016) | 11.0% | 3.5% | |

![Published](../images/tc-published.png)

AQR's factor keeps about half its premium, and its Sharpe ratio falls from 0.88 to 0.41. The
comparison is an upper bound on the cost of the published factors, for two reasons:

- they hold value-weighted terciles of large and small stocks, not equally weighted deciles, so
  they trade less and in more liquid names;
- the replica's cost depends on its own holdings, not on theirs.

A lower bound is the banded replica's cost, which leaves AQR's factor 8.6% a year.

## 8. Checks and limits

**Validation** (four new checks, 47 in all):

- **The pooled estimator recovers a 1% spread** on simulated trades of 20 stocks over a year:
  1.03%.
- **Pooling is unbiased where clipping is not.** With no spread, the pooled s² is zero within
  3 standard errors (z = −1.63), while the clipped estimate reads 0.39%.
- **The long/short engine reproduces Day 2's momentum WML** on a complete panel to 4 × 10⁻¹⁶.
- **A buy-and-hold leg trades nothing after it is built** (3 × 10⁻¹⁶). Net equals gross minus
  costs exactly, and the first purchase pays exactly 0.5% duty.

**Limits:**

- **Survivor sample.** Today's FTSE 350 omits failed and delisted companies. Their spreads were
  wide, so the costs here are, if anything, too low for the losers' leg.
- **No quoted spreads.** The estimates cannot resolve spreads below about 0.2-0.3%. The most liquid
  decile is charged zero, and in 2020 the middle deciles were too. Costs are understated there.
- **No market impact.** Half the spread is the cost of a small trade. A fund of any size would also
  move prices; the break-even multiple shows how little room there is.
- **The borrowing fee is assumed** at 1% for every stock. Hard-to-borrow losers cost more.
- **No book values.** Long-term reversal stands in for value; HML itself rebalances once a year and
  trades much less.
- **Sample.** The sample starts in 2005, because Yahoo's earlier daily bars are not good enough.

## References

- Abdi, F. and Ranaldo, A. (2017). A simple estimation of bid-ask spreads from daily close, high,
  and low prices. *Review of Financial Studies* 30(12).
- Corwin, S. and Schultz, P. (2012). A simple way to estimate bid-ask spreads from daily high and
  low prices. *Journal of Finance* 67(2).
- Frazzini, A., Israel, R. and Moskowitz, T. (2018). Trading costs. Working paper, AQR.
- Jegadeesh, N. and Titman, S. (1993). Returns to buying winners and selling losers. *Journal of
  Finance* 48(1).
- Korajczyk, R. and Sadka, R. (2004). Are momentum profits robust to trading costs? *Journal of
  Finance* 59(3).
- Lesmond, D., Schill, M. and Zhou, C. (2004). The illusory nature of momentum profits. *Journal
  of Financial Economics* 71(2).
- Novy-Marx, R. and Velikov, M. (2016). A taxonomy of anomalies and their trading costs. *Review
  of Financial Studies* 29(1).
