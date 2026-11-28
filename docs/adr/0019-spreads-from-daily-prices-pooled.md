# ADR 0019: Spreads estimated from daily prices, pooled by liquidity, from 2005

**Status:** accepted (Day 9)

## Context

Net premia need trading costs, and no free source publishes UK bid-ask spreads. Yahoo Finance has
daily high, low, close and volume for today's FTSE 350. Two published estimators turn these into
effective spreads: Abdi-Ranaldo (2017) and Corwin-Schultz (2012). Both estimate a month at a
time and set negative months to zero.

Three problems showed up:

- **Clipping bias.** On simulated trades with no spread and 2% daily volatility, the clipped
  monthly estimates average 0.41% (Abdi-Ranaldo) and 0.81% (Corwin-Schultz).
- **Noise.** A single stock's unclipped estimate is unbiased, but its noise over 24 years is still
  worth about a 0.3% spread.
- **Defective early bars.** Some of Yahoo's early bars have no range, or a close copied into the
  low every day (Vodafone in 2005). These made the most liquid decile read 3-4% in 2003-2007.
  Before 2005 the estimates stay erratic after cleaning.

## Decision

- **What is stored.** Only monthly estimates are kept locally (`yahoo_ftse350_liquidity.csv`):
  Abdi-Ranaldo, its unclipped square, Corwin-Schultz, median daily value traded, trading days, and
  the share of days with the close on the high or low.
- **Cleaning.** Days with no range or no volume are dropped. So are stock-months with fewer than
  10 days, or with the close pinned to an extreme on more than half of them.
- **Pooling.** A stock's spread is its liquidity decile's level. The level is the unclipped
  Abdi-Ranaldo s², averaged over the decile's stocks and the trailing 24 months, fitted each month
  as non-increasing in liquidity (isotonic regression), and then square-rooted (zero if
  negative).
- **Sample.** Costs are applied from 2005.
- **Costs.** Half the spread per trade. 0.5% stamp duty on long-leg purchases, with a variant that
  also charges covering shorts. 1% a year to borrow.

## Consequences

- The most liquid decile is charged nothing, because its spread is below the estimator's
  resolution, and in volatile 2020 the middle deciles also read zero. Costs are understated there.
- Results are therefore also reported as break-even multiples of the estimated costs, which do
  not depend on the level of the estimate.
- Stamp duty is computed exactly from the trades, and is reported separately.
