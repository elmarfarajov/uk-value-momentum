# ADR 0024: Out-of-sample combinations, and multiple testing over the project's own strategies

**Status:** accepted (Day 14, v0.14.0)

## Context

Thirteen days of this project have tried well over a hundred strategies:
- published factors over several samples;
- a 5 x 5 momentum grid with and without a skip month;
- a 7 x 4 time-series momentum grid;
- six machine-learning models;
- many variants of each.

Each was reported with a t-statistic as if it were the only test. Day 14 asks which results
survive once the search is counted, and whether combining or timing the factors adds anything that
was not chosen with hindsight.

There are no UK book values (ADR 0015), so the book-to-market value spread of Asness, Liew,
Pedersen and Thapar (2021) cannot be built.

## Decision

1. **Combination universe.** AQR's UK HML, UMD, QMJ, SMB and MKT in sterling, plus Day 4's
   diversified time-series momentum on UK assets, July 1993 (QMJ's first month) to January 2026
   (MKT's last).
2. **Four combinations, all out of sample.** Weights are set at the end of month t from data up
   to t and earn month t+1. The first weights need 60 months.
   - Equal weights.
   - Inverse volatility over the last 60 months.
   - Equal risk contribution on a Ledoit-Wolf covariance of the last 60 months, solved as Spinu's
     convex problem.
   - Long-only maximum Sharpe on the expanding mean and a Ledoit-Wolf covariance.

   The in-sample frontier is drawn only as a hindsight benchmark.
3. **Timing.**
   - Volatility scaling: next month's weight is the full-sample volatility over the trailing
     six-month volatility, capped at 3. The target only sets the scale; Sharpe ratios do not
     depend on it.
   - Ehsani-Linnainmaa factor momentum: the sign of each factor's past 12-month return.
   - A value-spread proxy: minus HML's five-year log return, used in expanding-window predictive
     regressions at 1-, 12- and 36-month horizons, scored by Campbell-Thompson out-of-sample
     R-squared.
4. **The strategy ledger.** Every strategy that can be rebuilt from code enters with its own
   sample and Newey-West t. That is 104 strategies:
   - 11 published factors;
   - 50 J x K momentum strategies;
   - 28 TSMOM strategies;
   - 7 Day 13 portfolios;
   - 4 combinations;
   - 4 timing strategies.

   Thresholds and adjustments:
   - the usual 1.96;
   - Harvey, Liu and Zhu's 3.0;
   - Bonferroni, Holm and Benjamini-Hochberg-Yekutieli adjustments.
5. **Deflated Sharpe ratio.** The null is N = 104 independent worthless trials of the same length
   as the strategy, so the trials' Sharpe estimates have variance 1/(T-1). Two variants are
   reported alongside:
   - the cross-sectional variance of the ledger's Sharpe ratios (Bailey and Lopez de Prado's
     empirical version);
   - the variance within the strategy's own family.
6. **PBO by CSCV** with 16 blocks (12,870 splits), applied to three families: the J x K grid, the
   TSMOM grid and the Day 13 portfolios net of costs.
7. **White's reality check and Hansen's consistent SPA** on the same three families. Both use a
   stationary bootstrap with a mean block of 6 months and 2,000 draws. The benchmark is zero,
   since all the strategies are zero-cost.

## Consequences

- **The ledger is the strategies the code can rebuild, not every number ever looked at.** Choices
  such as sample filters, cleaning rules and decile versus quintile sorts are not counted, so 104
  understates the true search. The trials also overlap, which overstates the number of
  independent tests. The two errors push in opposite directions.
- **The deflated Sharpe ratio depends heavily on the variance of the null.** With the pooled
  empirical variance, genuine differences between strategy families count as luck, and UMD
  fails. The sampling variance is the cleaner null, and the pooled version is shown for
  transparency.
- **The tests address the search, not the data.** The J x K and machine-learning families use the
  survivor sample (ADR 0003), so a low PBO there does not make their returns real.
- **Hansen's SPA runs a little over its nominal size in finite samples.** The validation suite
  measures 7-10% at a 5% level with 10-20 strategies. The SPA's small p-values for Day 2 are read
  with that in mind.
