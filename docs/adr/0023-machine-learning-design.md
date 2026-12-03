# ADR 0023: Machine learning on ranked price signals, with purged cross-validation

**Status:** accepted (Day 13, v0.13.0)

## Context

Gu, Kelly and Xiu (2020) found that trees and neural networks roughly double the out-of-sample
R-squared of linear models in the US cross-section. They used 94 firm characteristics and 60 years
of CRSP data. Here the stock-level data are Yahoo month-end closes and daily value traded for
today's FTSE 350 companies, from 1999. There are no book values or accounting data (ADR 0015),
and every stock in the sample survived to 2026 (ADR 0003).

Machine-learning backtests also fail in a well-known way: hyperparameters are tuned on folds whose
signals are built from the validation months' own returns. A 12-month momentum signal computed in
the month after a validation fold contains that fold's returns.

## Decision

1. **Twenty signals from prices and trading only:**
   - **Returns:** momentum and its parts, short-term and long-term reversal, seasonality.
   - **Risk:** volatility, beta, residual volatility, skewness, the largest monthly return and
     distance from the 12-month high.
   - **Industry:** industry momentum and the industry's return last month.
   - **Trading:** value traded (the size proxy), its change, Amihud illiquidity and the spread
     estimate.
   - **History:** months of price history.

   Long-term reversal stands in for value. Investment trusts and other funds are left out.
2. **Each month, every signal is ranked across stocks and mapped to [-0.5, 0.5].** A missing
   value is set to 0.
3. **The target is next month's return less that month's cross-sectional mean.** Training clips
   it at the month's 1st and 99th percentiles, so models compete on ranking stocks, which is all
   a long/short portfolio uses.
4. **Expanding window, refitted every December.** The last training label is the return of
   December of the previous year, earned on November's signals.
5. **Hyperparameters are chosen by purged 5-fold cross-validation inside each training window.**
   Folds are contiguous blocks of months. Training months within 1 month before a validation fold
   and 12 months after it are dropped (the embargo matches the longest common look-back). The
   grids are small and fixed in advance.
6. **Models:**
   - OLS-3 (value traded, momentum, long-term reversal) and OLS on all twenty signals;
   - an elastic net;
   - a random forest;
   - LightGBM gradient boosting;
   - a 32-16-8 neural network averaged over five seeds.
7. **Evaluation:**
   - out-of-sample R-squared against a forecast of zero;
   - Diebold-Mariano tests on monthly cross-sectional mean squared errors (Newey-West);
   - decile portfolios;
   - long/short returns net of the Day 9 cost model (pooled Abdi-Ranaldo spreads, 0.5% stamp
     duty on purchases, 1% a year borrowing fee).
8. **Explanations are exact TreeSHAP values from LightGBM** (`pred_contrib`), computed on
   out-of-sample months only.

## Consequences

- **This is a test of nonlinearity on price signals, not a replication of Gu, Kelly and Xiu.**
  With no fundamentals, a null result for machine learning here does not carry over to a richer
  signal set.
- **Survivorship lifts every portfolio's raw return.** The comparison between models is fairer,
  because all models see the same survivors. The ML strategies' net returns are still upper bounds.
- **A model's R-squared and its long/short Sharpe ratio can disagree,** because R-squared weighs
  every stock's error and a decile portfolio uses only the tails. Both are reported.
- **The validation suite plants a known nonlinear signal** in a synthetic panel and requires
  boosting to recover it and beat OLS. Unit tests check that rewriting every return after month t
  leaves the signals at t unchanged.
