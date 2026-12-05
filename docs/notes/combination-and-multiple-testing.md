# Combination, timing and multiple testing

*Day 14 of 15 · uk-value-momentum v0.14.0*

**Question.** Three questions, each harder than the last:
1. Are UK value, momentum, quality and trend better together?
2. Can they be timed?
3. After thirteen days of trying strategies, which of this project's results could be luck?

**Short answer.**
- **Combining works, and the simplest mixes work best.** Out of sample, risk parity and equal
  weights on six UK factors reach Sharpe ratios of 1.39 and 1.33. The best single factor reaches
  0.73 over the same months. An estimated maximum-Sharpe portfolio reaches only 1.03.
- **Timing mostly fails.** Volatility scaling rescues momentum (Sharpe 0.81 to 1.32), as Day 7
  found. Factor momentum earns half of what holding all the factors earns. A return-based value
  spread forecasts nothing out of sample.
- **Multiple testing:** 104 strategies can be rebuilt from this project's code.
  - 33 have |t| above 1.96, 19 clear Harvey, Liu and Zhu's 3.0, and 15 survive a Holm correction.
  - The published momentum factor, the factor combinations and time-series momentum survive
    every test here.
  - The best stock-level momentum variant from Day 2 does not survive deflation, and neither does
    Day 13's random forest after costs.

Design: [ADR 0024](../adr/0024-combination-and-multiple-testing.md). Code: `ukfactors.rigour`,
`ukfactors.gallery.rigour`.

---

## 1. Six UK factors, 1993-2026

The combination universe is the five AQR UK factors in sterling (ADR 0004) plus Day 4's
diversified time-series momentum on UK equity, gilts and sterling. It runs from July 1993, QMJ's
first month, to January 2026, the last month of AQR's UK market series: 391 months.

*Table 1. The six factors, July 1993 to January 2026 (long/short excess returns, annualised).*

| Factor | Mean | Volatility | Sharpe | Newey-West t |
|---|---|---|---|---|
| HML (value) | 5.5% | 11.0% | 0.50 | 2.17 |
| UMD (momentum) | 13.4% | 16.4% | 0.82 | 4.02 |
| QMJ (quality) | 5.4% | 9.3% | 0.58 | 2.93 |
| SMB (size) | −2.4% | 11.7% | −0.20 | −1.04 |
| MKT | 4.8% | 13.4% | 0.36 | 1.96 |
| TSMOM (Day 4) | 2.9% | 7.6% | 0.38 | 2.07 |

**The factors are good diversifiers of each other.**
- Value and momentum have a full-sample correlation of −0.32, and HML-UMD is negative in 83% of
  rolling three-year windows.
- Value and quality: −0.30.
- Quality and the market: −0.53. QMJ is the flight-to-quality hedge Day 6 described.
- Momentum and quality move together (0.49).
- Time-series momentum is only loosely tied to UMD (0.27).

![Rolling correlations](../images/rig-correlations.png)

The negative value-momentum correlation is the core of Asness, Moskowitz and Pedersen (2013):
- a value stock is often one whose price has fallen, which makes it a momentum loser;
- so the two long/short portfolios hold opposite sides of many of the same stocks.

That correlation is the main reason any mix beats its parts.

## 2. Combining them without hindsight

The four combinations are computed out of sample. Weights are set at each month end from earlier
data only and earn the next month's return. The first weights use 60 months, so the combinations
start in July 1998: 331 months.
- **Equal weights:** one sixth in each factor.
- **Inverse volatility:** weights proportional to one over each factor's volatility over the last
  60 months.
- **Risk parity (equal risk contribution):** each factor contributes the same share of portfolio
  variance, on a Ledoit-Wolf shrunk covariance of the last 60 months. It is solved as Spinu's
  (2013) convex problem; the validation suite checks that every contribution is 1/n to 1e-4.
- **Maximum Sharpe:** long-only weights that maximise the expected Sharpe ratio, using the
  expanding mean and a Ledoit-Wolf covariance of all earlier months.

*Table 2. Out-of-sample combinations, July 1998 to January 2026.*

| Combination | Mean | Volatility | Sharpe | t | Worst drawdown at 10% volatility |
|---|---|---|---|---|---|
| Equal weight | 4.9% | 3.7% | 1.33 | 6.4 | 24% |
| Inverse volatility | 4.4% | 3.5% | 1.24 | 6.7 | 20% |
| Risk parity | 4.7% | 3.4% | 1.39 | 7.1 | 21% |
| Maximum Sharpe | 6.1% | 6.0% | 1.03 | 5.1 | 32% |

![Frontier](../images/rig-frontier.png)

**Mixing gains much more than optimising.**
- The frontier fitted with hindsight to these same months reaches a Sharpe ratio of 1.57.
- The three simple rules capture most of it (1.24-1.39).
- The estimated maximum-Sharpe portfolio captures the least (1.03), despite using the most
  information.

This is DeMiguel, Garlappi and Uppal's (2009) result in a UK factor setting. Expected returns are
estimated so poorly that the optimiser mostly fits noise. It puts the most weight on whatever has
done well so far, which in the late 1990s was momentum.

Risk parity uses only the covariance, which is estimated far more precisely than the means, and
does best.

![Combinations](../images/rig-combination.png)

**Scaled after the fact to the same 10% volatility, the mixes are also safer.**
- The equal-weight mix's worst drawdown is 24%, against 34% for momentum alone and 40% for value.
- The maximum-Sharpe portfolio's 32% drawdown, close to momentum's 34%, came from February 2000
  to January 2001, when momentum was its largest holding as the dot-com boom unwound.
  Momentum's own worst drawdown ended in September 2009. The equal-weight mix's ran from June
  2008 to May 2009.

![Weights](../images/rig-weights.png)

The estimated weights show why.
- **Maximum Sharpe:** the weight on UMD swings from 15% to 60% and that on HML from 7% to 31%, as
  the expanding mean chases the sample. Mean monthly turnover is 3.0% of capital.
- **Risk parity:** weights move much less (1.3% a month) and change mainly when a factor's
  volatility changes.

**A caution: none of this includes trading costs.** AQR's factors are paper portfolios. Day 9
found that UK momentum loses most of its return to costs and stamp duty, so a live mix would earn
less. The ranking between the mixes would probably survive, because the factors would carry the
same costs in every mix.

## 3. Timing

### 3.1 Volatility scaling

Each factor's position for next month is scaled by its full-sample volatility over its trailing
six-month volatility, with leverage capped at 3. This follows Moreira and Muir (2017) and Barroso
and Santa-Clara (2015).

*Table 3. Static and volatility-scaled Sharpe ratios (t of the monthly difference, Newey-West).*

| Factor | Static | Volatility-scaled | t of difference |
|---|---|---|---|
| HML | 0.49 | 0.49 | 1.4 |
| UMD | 0.81 | 1.32 | 6.5 |
| QMJ | 0.57 | 0.66 | 2.2 |
| SMB | −0.20 | −0.26 | −1.3 |
| MKT | 0.33 | 0.40 | 1.7 |
| TSMOM | 0.33 | 0.26 | 0.2 |

![Timing](../images/rig-timing.png)

**Volatility timing is a momentum story.**
- UMD's Sharpe ratio rises by 0.5, with a difference t of 6.5, because momentum's crashes come
  when its volatility is already high (Day 7).
- Quality gains a little. Value and the market gain almost nothing.
- Time-series momentum loses, because Day 4 already scales each asset to a volatility target, so
  scaling again adds noise.

### 3.2 Factor momentum

Ehsani and Linnainmaa (2022) find that a factor's own past year predicts its next month: hold it
long after a positive year and short after a negative one. Applied to the five AQR UK factors
from July 1994:
- factor momentum's Sharpe ratio is **0.68**;
- holding all five long earns **1.39**;
- the difference has t −0.04.

Factor momentum makes money on its own (t 3.5 against zero, and it survives Holm in Section 4),
but it earns less than simply holding the five factors. The sign of the past year adds nothing
that diversification does not already give.

### 3.3 The value spread

Asness and coauthors time value with the spread in book-to-market ratios between value and growth
stocks: when value is unusually cheap, value returns should be high. Without book values (ADR
0015) that spread cannot be built here. The proxy is minus HML's log return over the past five
years:
- when value has lagged for five years, its stocks have cheapened relative to growth, and the
  proxy is high;
- this is the return-based stand-in that the "value spread" literature itself shows to be closely
  related.

*Table 4. Forecasting HML with the spread proxy: expanding regressions from ten years of data.*

| Horizon | Forecast months | Out-of-sample R-squared |
|---|---|---|
| 1 month | 277 | 0.01% |
| 12 months | 266 | −1.9% |
| 36 months | 242 | −2.6% |

![Value spread](../images/rig-value-spread.png)

**The proxy does not time value.**
- In sample its correlation with the next three years' HML return is 0.15, over 362 overlapping
  months, so far fewer independent observations.
- Out of sample, at every horizon, the forecasts lose to the historical mean or barely match it.

A true book-to-market spread might do better. A return-based proxy cannot tell a value stock that
has cheapened from one whose book value has fallen with its price, which is the value-trap problem
of Day 6.

## 4. Every strategy in the project

The ledger contains every strategy the code can rebuild, each over its own sample:

| Group | Strategies | Sample |
|---|---|---|
| Published factors (AQR VAL, MOM, MKT, SMB, HML, HML Devil, UMD, QMJ; Exeter SMB, HML, UMD) | 11 | full samples, 1972-2026 |
| Day 2: momentum J x K, J and K in {1, 3, 6, 9, 12}, with and without a skip month (survivors) | 50 | 2001-2026 |
| Day 4: TSMOM, lookback {1, 3, 6, 9, 12, 18, 24} x holding {1, 3, 6, 12} | 28 | 1975-2026 |
| Day 13: the six models' long/short portfolios and 12-1 momentum, gross (survivors) | 7 | 2011-2026 |
| Day 14: the four combinations | 4 | 1998-2026 |
| Day 14: volatility-scaled HML, UMD and QMJ, and factor momentum | 4 | 1993-2026 |

That makes 104 strategies. The ledger does not count what can't be rebuilt from code: sample
filters, cleaning thresholds, decile versus quintile sorts, or the charts that were looked at and
not kept. So 104 understates the real search.

On the other side, most of these strategies are close variants of each other. J3 K6 and J6 K6
share most of their positions, so the number of independent tests is far below 104.

*Table 5. The ledger: how many strategies clear each bar.*

| Group | Strategies | Median Sharpe | \|t\| > 1.96 | \|t\| > 3.0 | Holm 5% | BHY 5% |
|---|---|---|---|---|---|---|
| Published factors | 11 | 0.32 | 6 | 3 | 2 | 3 |
| Day 2: momentum J x K | 50 | 0.16 | 3 | 0 | 0 | 0 |
| Day 4: TSMOM grid | 28 | 0.22 | 10 | 3 | 1 | 2 |
| Day 13: ML long/short, gross | 7 | 1.17 | 6 | 6 | 6 | 6 |
| Day 14: combinations | 4 | 1.29 | 4 | 4 | 4 | 4 |
| Day 14: timing | 4 | 0.67 | 4 | 3 | 2 | 3 |
| **All** | **104** | | **33** | **19** | **15** | **18** |

![t-statistics](../images/rig-tstats.png)

Harvey, Liu and Zhu (2016) argue that with hundreds of published factors a new one needs t above
3.0. The Bonferroni bar for 104 tests at 5% is 3.49. Holm's step-down is less strict than
Bonferroni but still controls the chance of any false discovery. Benjamini-Hochberg-Yekutieli
controls the false discovery rate under any dependence between the tests.

**Who survives Holm (15).**
- Momentum among the published factors: AQR's UMD (t 4.5 over its full sample) and Exeter's UMD
  (t 4.2).
- The best TSMOM variant (1-month lookback, 1-month hold).
- All six Day 13 models' portfolios before costs, but not the plain 12-1 momentum benchmark.
- The four combinations.
- Volatility-scaled UMD and factor momentum.

Value does not survive in any form: HML, HML Devil, AQR's VAL and Exeter's HML all fall short.

Not one of the 50 Day 2 J x K strategies survives. With 50 variants and a 2001-2026 survivor
sample, the stock-level momentum grid is the weakest evidence in the project.

The machine-learning portfolios survive only before costs. Section 5 tests them after costs, which
is the version that matters.

## 5. Deflated Sharpe ratios

Bailey and Lopez de Prado's (2014) deflated Sharpe ratio (DSR) answers one question: after N
tries, how likely is it that the best result's true Sharpe ratio is above zero? It is a
probability, like the probabilistic Sharpe ratio. The benchmark is not zero but the expected
maximum Sharpe ratio of N worthless strategies, and it allows for skewness and fat tails.

The validation suite checks the expected-maximum formula against simulation. For 50 strategies
over 240 months it matches to within 0.5%.

The central choice is the null variance of the trials' Sharpe estimates.
- **Main version:** the sampling variance of a Sharpe ratio when the true value is zero, 1/(T−1).
  N = 104 is treated as independent trials, which makes the test conservative.
- **Pooled version:** Bailey and Lopez de Prado's empirical one, the cross-sectional variance of
  all 104 Sharpe ratios. It treats genuine differences between families (combinations at 1.3, SMB
  at −0.2) as luck.
- **Family version:** the variance within the strategy's own family. It is shown for comparison.

*Table 6. Deflated Sharpe ratios of five headline results (N = 104).*

| Result | Months | Sharpe | Bar to clear | PSR | DSR | DSR, pooled variance | DSR, own family |
|---|---|---|---|---|---|---|---|
| UMD (AQR, since 1987) | 475 | 0.83 | 0.41 | 1.00 | 0.98 | 0.28 | - |
| Equal-weight combination | 331 | 1.33 | 0.49 | 1.00 | 1.00 | 0.96 | - |
| Best TSMOM (1-month lookback, 1-month hold) | 613 | 0.66 | 0.36 | 1.00 | 0.98 | 0.02 | 1.00 (28) |
| Best J x K (J1 K3, skip) | 307 | 0.41 | 0.50 | 0.97 | 0.32 | 0.01 | 0.64 (50) |
| Random forest, net of costs (Day 13) | 186 | 0.88 | 0.65 | 1.00 | 0.81 | 0.40 | 0.95 (7) |

![Deflated Sharpe](../images/rig-deflated.png)

**What the table says.**
- **UMD, the equal-weight mix and the best TSMOM pass at 95%.** Each has a long sample and a
  Sharpe ratio well above the bar.
- **The best J x K strategy falls below 95% from N = 2.** That is the Day 2 grid's weakness again.
  The winning variant is a one-month formation period, which is closer to a reversal effect than
  to momentum.
- **The random forest fails at 0.81.** Its 0.88 Sharpe ratio comes from only 186 months, so the
  bar is 0.65. It passes only against its own family of seven (0.95, exactly at the edge). Day 13's
  conclusion holds: the forest's lead after costs is not established.
- **The pooled version fails almost everything except the combination.** It is shown because it
  is the textbook formula, but in a ledger that mixes strategies with true Sharpe ratios of 0.2
  and 1.3 it is the wrong null.

## 6. The probability of backtest overfitting

The DSR penalises the best result for the number of tries. CSCV (Bailey, Borwein, Lopez de Prado
and Zhu 2017) asks a different question: does choosing the best in-sample strategy actually pick a
good one out of sample?
- The months are cut into 16 blocks.
- Every choice of 8 blocks is an in-sample set and the other 8 the out-of-sample set, which gives
  12,870 splits.
- PBO is the share of splits in which the in-sample winner ranks below the median out of sample.

The validation suite confirms the two anchors:
- pure noise gives a PBO of 0.50 (mean of 20 panels);
- a single genuine edge among 30 strategies gives 0.00.

*Table 7. Overfitting tests on three strategy families.*

| Family | Strategies | Months | Best (full sample) | Best Sharpe | PBO | White p | Hansen SPA p |
|---|---|---|---|---|---|---|---|
| Day 2: momentum J x K (survivors, gross) | 50 | 307 | J1 K3, skip | 0.41 | 22% | 0.09 | 0.02 |
| Day 4: TSMOM lookback x hold | 28 | 613 | 1-month lookback, 1-month hold | 0.66 | 4% | < 0.001 | < 0.001 |
| Day 13: ML portfolios, net of costs | 7 | 186 | Random forest | 0.88 | 11% | 0.007 | < 0.01 |

![PBO](../images/rig-pbo.png)

**PBO is low for all three families.**
- **TSMOM grid (4%):** the in-sample winner is nearly always above the median out of sample.
- **Day 13 portfolios (11%):** there are only seven strategies, and six use the same twenty
  signals.
- **J x K grid (22%):** in one split in five, the chosen strategy is worse than a random one.

A low PBO does not mean the winner keeps its Sharpe ratio. The haircut is the drop in the
winner's average Sharpe ratio from the in-sample to the out-of-sample half:

| Family | In-sample Sharpe of the winner | Out-of-sample Sharpe | Kept |
|---|---|---|---|
| Day 2: J x K | 0.54 | 0.28 | 52% |
| Day 4: TSMOM | 0.66 | 0.55 | 83% |
| Day 13: ML, net | 0.86 | 0.70 | 81% |

![Degradation](../images/rig-degradation.png)

**How to read the haircut.**
- The selected J x K strategy keeps about half its Sharpe ratio, the TSMOM and ML winners about
  four fifths.
- The downward slope in the chart is partly mechanical: the two halves of a split share one
  full-sample mean, so a strategy that did well in one half must have done less well in the other.
- The gap between the averages is therefore the cleaner measure of selection.

## 7. White's reality check and Hansen's SPA

The reality check asks whether the best strategy in a family beats the benchmark (zero) once the
search over the family is allowed for. The bootstrap null is the best scaled mean when every
strategy is centred on zero.

White's test can lose power when a family contains many bad strategies, because they widen the
null. Hansen's SPA studentises each strategy's mean and drops clearly poor strategies from the
null.

![Reality check](../images/rig-reality.png)

**Results.**
- **TSMOM:** the best strategy beats zero by a wide margin (p < 0.001 on both tests).
- **Day 13 portfolios net of costs:** the best one beats zero (White p 0.007). This tests "does
  any model make money after costs", not "does machine learning beat linear models"; OLS-3 is in
  the family too.
- **J x K grid:** White's test does not reject at 5% (p 0.09), but Hansen's SPA does (p 0.02).
  The SPA's extra power comes from dropping the many weak short-formation strategies.

The validation suite measures the SPA's size at 7-10% for a 5% test with 10-20 null strategies,
so p = 0.02 is weaker evidence than it looks.

A bug turned up while building the SPA test. My first implementation set the recentring
backwards: it kept the means of the good strategies instead of the poor ones, which gave p-values
near 0.5 for any strong family. The size and power simulations caught it before any result was
used.

## 8. What survives

Taking the four tests together (Holm, DSR, PBO, reality check), the UK results sort into three
groups.
- **Robust:**
  - the momentum factor (UMD from both AQR and Exeter; AQR's longer MOM series has t 3.3 but
    misses Holm, with an adjusted p of 0.08);
  - time-series momentum on UK assets (its best variant; 10 of the 28 clear 1.96);
  - diversified combinations of value, momentum, quality and trend;
  - volatility-managed momentum.

  These have long, survivorship-free samples and clear every bar here.
- **Fragile:**
  - Day 13's machine-learning edge after costs: it passes White and has a low PBO, but fails the
    DSR at 0.81;
  - volatility-scaled quality (t 2.2 for the gain, below Holm);
  - value on its own (HML t 2.2 since 1993, below 3.0).

  Value matters most inside the mix, where its negative correlation with momentum does the work.
- **Not established:**
  - the stock-level J x K momentum variants on the survivor sample;
  - factor momentum as a timing rule: it earns money, but less than holding the factors;
  - value timing with a return-based spread;
  - the size premium.

## 9. Limits

- **The ledger is incomplete.** The tests cover the strategies the code can rebuild, not every
  choice made over thirteen days. The real number of trials is larger and the real penalty is
  higher.
- **The trials are dependent.** Treating 104 overlapping strategies as independent makes the DSR
  and Bonferroni conservative. Holm and BHY handle dependence differently but do not model it.
- **Survivorship is not a multiple-testing problem.** The J x K and machine-learning families are
  built on today's FTSE 350 survivors. A low PBO or a significant reality check says the search did
  not create the result; it does not say the sample is honest (ADR 0003).
- **There are no costs in Sections 1-4.** AQR's factors are paper portfolios. Day 9's cost model
  applies to stock-level portfolios and was not carried to the factor mixes.
- **There is no true value spread.** Without book values the value-timing test is of a proxy only.
- **SPA size.** Hansen's SPA rejects slightly too often in the validation simulations (up to 10%
  at a 5% level), so its marginal p-values are discounted.

## References

- Asness, C., Moskowitz, T. and Pedersen, L. (2013). Value and momentum everywhere. *Journal of
  Finance* 68(3).
- Bailey, D., Borwein, J., Lopez de Prado, M. and Zhu, Q. (2017). The probability of backtest
  overfitting. *Journal of Computational Finance* 20(4).
- Bailey, D. and Lopez de Prado, M. (2014). The deflated Sharpe ratio. *Journal of Portfolio
  Management* 40(5).
- Barroso, P. and Santa-Clara, P. (2015). Momentum has its moments. *Journal of Financial
  Economics* 116(1).
- DeMiguel, V., Garlappi, L. and Uppal, R. (2009). Optimal versus naive diversification. *Review
  of Financial Studies* 22(5).
- Ehsani, S. and Linnainmaa, J. (2022). Factor momentum and the momentum factor. *Journal of
  Finance* 77(3).
- Hansen, P. (2005). A test for superior predictive ability. *Journal of Business and Economic
  Statistics* 23(4).
- Harvey, C., Liu, Y. and Zhu, H. (2016). ... and the cross-section of expected returns. *Review
  of Financial Studies* 29(1).
- Ledoit, O. and Wolf, M. (2004). A well-conditioned estimator for large-dimensional covariance
  matrices. *Journal of Multivariate Analysis* 88(2).
- Moreira, A. and Muir, T. (2017). Volatility-managed portfolios. *Journal of Finance* 72(4).
- Spinu, F. (2013). An algorithm for computing risk parity weights. SSRN 2297383.
- White, H. (2000). A reality check for data snooping. *Econometrica* 68(5).
