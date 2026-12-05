# Machine learning in the UK cross-section

*Day 13 of 15 · uk-value-momentum v0.13.0*

**Question.** Do trees, boosting and neural networks combine price signals better than linear
models in UK shares? Gu, Kelly and Xiu (2020) found they roughly double the out-of-sample
R-squared in the US.

**Short answer.** No: none of the five models beats a three-signal linear model with any
statistical confidence. The R-squared figures are between −0.07% and 0.18% a month, and no
Diebold-Mariano test against OLS-3 has |t| above 1.5. In portfolios, every model that uses all
twenty signals earns more before costs than OLS-3. Costs remove most of that gain, because those
models trade two to three times the book each month. Only the random forest keeps a clearly
higher net return, and it is one of six models tried. The signals boosting relies on most (after
seasonality and last month's reversal) are illiquidity, volatility and size, which a sample of
today's survivors probably rewards for the wrong reason.

Design: [ADR 0023](../adr/0023-machine-learning-design.md). Code: `ukfactors.ml`,
`ukfactors.gallery.learning`.

---

## 1. Data and design

**Sample.** The sample is today's FTSE 350 operating companies, with investment trusts and other
funds left out. Data are Yahoo month-end closes and daily value traded from 1999.
- The ranked panel has 57,293 stock-months from 250 companies, January 2000 to August 2026.
  There are between 64 and 250 companies a month (median 184).
- Out of sample, January 2008 to August 2026: 46,566 stock-months over 224 months, 162 to 250
  companies a month.

Every stock in the sample survived to 2026 (ADR 0003; Day 1 measured a survivorship premium of
about 4% a year in momentum). Section 7 shows where that matters here.

**Signals.** The twenty signals are all known at the end of month t and are listed in Table 1.
Each month, every signal is ranked across stocks and mapped to [−0.5, 0.5], and a missing value
is set to 0. There are no book values (ADR 0015), so long-term reversal (months t−35 to t−12) is
the only value-like signal.

*Table 1. The twenty signals.*

| Group | Signals |
|---|---|
| Momentum | 12-1 (`mom_2_12`), 6-1 (`mom_2_6`), 12-7 (`mom_7_12`), industry 12-1 (`ind_mom`) |
| Reversal | last month (`r1`), industry last month (`ind_r1`), months t−35 to t−12 (`mom_13_36`) |
| Seasonality | same calendar month one to three years ago (`season`; Heston and Sadka 2008) |
| Risk | volatility 12 and 36 months, beta and residual volatility to the equal-weighted sample (36 months), skewness, largest monthly return (`max_12`), price against 12-month high (`high_12`) |
| Trading | value traded (`size`, the size proxy), its 3-against-12-month change, Amihud illiquidity, Abdi-Ranaldo spread |
| History | months of price history (`age`) |

**Target.** The target is next month's return less that month's cross-sectional mean, so models
are judged on ranking stocks, not on timing the market. Training clips the target at each month's
1st and 99th percentiles; evaluation does not.

**Models.**
- OLS-3: value traded, 12-1 momentum and long-term reversal; Gu, Kelly and Xiu's benchmark with
  reversal standing in for book-to-market.
- OLS on all twenty signals.
- An elastic net (l1 ratio 0.5).
- A random forest (300 trees, 30% subsamples, leaves of at least 200).
- LightGBM gradient boosting (learning rate 0.02, leaves of at least 300, row and column
  subsampling).
- A 32-16-8 neural network with early stopping, averaged over five seeds.

**Walk-forward.** Models are refitted every December on all earlier months; the last training
label is the previous December's return. Each fitted model predicts the next twelve months, and
forecasts are demeaned within each month.

**Purged cross-validation.** Inside each training window, hyperparameters are chosen by 5-fold
cross-validation on contiguous blocks of months (Lopez de Prado 2018, ch. 7).
- Training months within 1 month before a validation fold are dropped, because their labels
  overlap it.
- Training months within 12 months after a fold are also dropped, because their momentum signals
  contain the fold's returns (Figure 1).
- Ordinary K-fold on a panel lets a model be trained on returns it is then scored on.

![Purged cross-validation](../images/ml-purged-cv.png)

*Table 2. Hyperparameters chosen by purged cross-validation in the 19 refits.*

| Model | Grid | Chosen |
|---|---|---|
| Elastic net | penalty 0.0001, 0.0003, 0.001, 0.003 | 0.003 in 2008-2010, 0.001 in 2011, 0.0003 from 2012 |
| Random forest | depth 3, 6 | depth 6 in 12 refits, 3 in 7 |
| Gradient boosting | 150 or 400 rounds × 7 or 15 leaves | 150 rounds every time; 7 leaves in 18 refits |
| Neural network | L2 penalty 0.0001, 0.01 | 0.01 every time |

For boosting and the network, cross-validation chose the most heavily regularised point every
time: the fewest rounds, the largest penalty. The forest chose the deeper trees in 12 of 19 refits.
In 2008-2010 it chose an elastic-net penalty
that sets every coefficient to zero. That is a legitimate answer: on the data up to then, no
linear signal beat a forecast of zero. It means the elastic net held no portfolio in 2008-2010,
so portfolio comparisons below use the common period from March 2011 (186 months).

**Cost of the search.** The full walk-forward took 2.85 hours on a laptop. Most of that is the
neural network's 5 seeds × 2 grid points × 5 folds per refit. The result is stored under the data
root, keyed by a hash of the panel and the settings, and the gallery reads it.

## 2. Out-of-sample R-squared

![Out-of-sample R-squared](../images/ml-oos-r2.png)

*Table 3. Out-of-sample R-squared (against zero), January 2008 to August 2026, and
Diebold-Mariano tests against OLS-3.*

| Model | R-squared | 2008-2016 | 2017-2026 | DM t against OLS-3 |
|---|---|---|---|---|
| OLS-3 | 0.10% | 0.05% | 0.15% | – |
| OLS (20 signals) | 0.02% | −0.08% | 0.09% | −0.8 |
| Elastic net | 0.17% | 0.15% | 0.19% | +0.8 |
| Random forest | 0.18% | 0.01% | 0.31% | +0.8 |
| Gradient boosting | 0.05% | −0.30% | 0.31% | −0.6 |
| Neural network | −0.07% | −0.40% | 0.18% | −1.5 |

**How small these are.** All of these are small even by the field's standards: Gu, Kelly and
Xiu report about 0.4% a month for their best US models, with 94 characteristics. Here the
differences between models are smaller than their noise; no test comes close to 2.
- Unregularised OLS on twenty signals does worse than OLS on three.
- The two regularised linear and tree models do best.
- The flexible models (boosting and the network) lose in the first half and do best in the
  second.
- Boosting against the elastic net directly: DM t −0.8. Random forest against the elastic net:
  t −0.2.

![Rolling R-squared](../images/ml-r2-time.png)

**Through time.** Three-year rolling R-squared (Figure 3) shows boosting's predictability is not
stable.
- Its three-year R-squared fell to −1.32% in the window ending January 2012: the models trained
  before the crisis did badly in 2009-2011.
- It reached 0.67% in the window ending August 2025.
- It was above zero in 60% of windows, OLS-3 in 68%.

The late improvement of the flexible models is real in these numbers. Whether it continues cannot
be told from one decade.

## 3. Portfolios: deciles and long/short

R-squared weighs every stock's error. A long/short portfolio uses only the order of the forecasts
at the tails, so the two can disagree; here they do.

![Deciles](../images/ml-deciles.png)

**Deciles.** Returns rise from the bottom to the top decile for every model (Figure 4). Annual
mean returns, out of sample, before costs:

| Model | Decile 1 | 5 | 9 | 10 | 10 minus 1 |
|---|---|---|---|---|---|
| OLS-3 | 6.5% | 6.4% | 15.0% | 19.9% | 13.4% |
| Elastic net | 5.1% | 7.1% | 14.0% | 22.2% | 17.1% |
| Random forest | 6.0% | 7.3% | 14.6% | 24.7% | 18.7% |
| Gradient boosting | 5.6% | 5.4% | 14.1% | 25.0% | 19.4% |
| Neural network | 5.1% | 8.1% | 15.0% | 22.3% | 17.2% |

Most of the spread is in the top decile: the bottom deciles earn about the same for all models.
Every decile's return is positive. A survivor sample has no stocks that fell out of the index and
vanished, so the short side's losers are missing.

![Cumulative](../images/ml-cumulative.png)

**Long/short.** The decile long/short portfolio (top 10% long, bottom 10% short, equal-weighted,
rebalanced monthly) earns more for every twenty-signal model than for OLS-3 (Figure 5). Momentum
alone, the 12-1 signal sorted the same way, earned 5.3% a year with a Sharpe ratio of 0.23 from
2011: on this sample, momentum alone has been weak for the whole period.

## 4. Turnover and costs

![Turnover](../images/ml-turnover.png)
![Net Sharpe](../images/ml-net-sharpe.png)

*Table 4. Decile long/short portfolios, March 2011 to August 2026 (186 months). Costs: pooled
Abdi-Ranaldo half-spreads on every trade, 0.5% stamp duty on purchases, 1% a year to borrow the
short side (the Day 9 model).*

| Portfolio | Gross a year | Gross Sharpe | Turnover a month | Cost a year | Net a year | Net t | Net Sharpe |
|---|---|---|---|---|---|---|---|
| Momentum (12-1) | 5.3% | 0.23 | 118% | 6.8% | −1.6% | −0.3 | −0.07 |
| OLS-3 | 13.9% | 0.95 | 85% | 5.9% | 8.0% | 2.2 | 0.55 |
| OLS (20 signals) | 15.7% | 1.17 | 282% | 14.8% | 0.9% | 0.3 | 0.07 |
| Elastic net | 18.3% | 1.31 | 272% | 14.8% | 3.5% | 0.9 | 0.25 |
| Random forest | 21.8% | 1.52 | 192% | 9.0% | 12.8% | 3.0 | 0.88 |
| Gradient boosting | 18.7% | 1.27 | 226% | 11.1% | 7.6% | 1.8 | 0.51 |
| Neural network | 16.8% | 1.17 | 265% | 14.0% | 2.8% | 0.7 | 0.19 |

Turnover is one-way traded value of both legs per pound of long capital; 400% would replace both
books entirely every month.

**Why the twenty-signal models trade so much.** Their forecasts lean on last month's return,
seasonality and last month's industry return, which change completely every month.
- OLS-3 holds slow signals (value traded, 12-month momentum, long-term reversal) and trades 85% a
  month.
- The linear models with all twenty signals trade over 270%. Their extra gross return of 1.8-4.3
  points a year over OLS-3 costs about 9 points a year more to earn.
- The random forest trades less than the other twenty-signal models (192%) because averaging 300
  shallow trees smooths its forecasts; it keeps the most after costs.

**Full period.** From January 2008, with the elastic net still from 2011: the random forest earns
9.2% net (Sharpe 0.46), boosting 7.8% (0.40), OLS-3 6.6% (0.36). The order is the same and the
levels are lower, because 2008-2010 was poor for all of them.

**What the random forest result does not show.** It is the best of six models chosen after
seeing all six. The forest's net Sharpe of 0.88 against OLS-3's 0.55 is a difference of 0.33 over
15½ years, when each Sharpe ratio has a standard error of 0.21-0.28 (Lo 2002). The monthly
difference in their net returns (correlation 0.47) has a mean of 4.8% a year with a Newey-West t
of 1.3: not significant. Day 14 applies the deflated Sharpe ratio
and the probability of backtest overfitting to exactly this kind of comparison.

The cost model is the same as Day 9's and shares its limits. Spreads come from daily high-low
prices pooled by liquidity decile (ADR 0019), and there is no market-impact term. The illiquid
stocks these models favour would cost more than the estimate in size.

## 5. What boosting uses: SHAP

TreeSHAP gives each signal an exact additive share of each forecast (Lundberg et al. 2020).
LightGBM computes it directly (`pred_contrib`), so no approximation and no extra library is
needed. Values are for out-of-sample months only.

![SHAP](../images/ml-shap.png)

*Table 5. Share of boosting's mean |SHAP|, out of sample.*

| Signal | Share | Direction (Figure 6, right) |
|---|---|---|
| season | 13.0% | high same-month past return → higher forecast |
| r1 | 12.5% | last month's winners → lower (reversal) |
| amihud | 10.7% | more illiquid → higher |
| ind_r1 | 6.4% | industry up last month → higher (industry momentum at one month) |
| mom_2_12 | 6.2% | winners → higher |
| age | 5.5% | mixed |
| size | 5.2% | less traded → higher |
| max_12 | 5.1% | lottery-like stocks → lower |
| ivol_36 | 4.7% | more volatile → higher |
| high_12 | 4.6% | far below the 12-month high → higher |
| The other ten | 26.2% | each under 4.0% |

**Read these shares with Section 8 in mind.** On synthetic data with only four planted signals,
boosting gave one pure-noise signal 8% of the mean |SHAP| (Section 8). A share of 5% here is not
evidence that a signal matters.

![Momentum and volatility](../images/ml-mom-vol.png)

**Momentum and volatility.** Momentum's own SHAP contribution is steeper among volatile stocks:
winners minus losers add 39 basis points a month to the forecast in the most volatile third and
25 in the least volatile (Figure 7, left). The whole forecast (right) is dominated by the level
difference between the thirds: on average +22 basis points for the most volatile stocks and −20
for the least. That is the volatility and illiquidity signals' own effect, which Section 7
explains. This interaction is what boosting found. It was not tested out of sample as a separate
hypothesis, and the planted-signal check (Section 8) shows a weak interaction is hard to separate
from noise.

![Stability](../images/ml-stability.png)

**Stability.** The leading signal changes over time (Figure 8).
- Seasonality led in 9 of 19 refit years, 2010 to 2018.
- Last month's reversal led in 8, including every year from 2019 to 2025.
- In the panel, seasonality's top-minus-bottom-third spread was 9.0% a year in 2008-2016 and
  −1.2% in 2017-2026. Boosting kept using it for some years after it stopped working, which is
  how an expanding window behaves.

## 6. Boosting against a linear model

![ML against linear](../images/ml-vs-linear.png)

Boosting's and the elastic net's monthly long/short returns are correlated 0.68 over 186 months.
- Regressed on the elastic net, boosting's alpha is 5.6% a year (t 1.8).
- On OLS-3 it is 14.1% (t 3.8; correlation 0.33). Most of that alpha is what any twenty-signal
  model adds over three signals, not what nonlinearity adds over linearity.
- The rolling difference between boosting and the elastic net (Figure 9, right) was negative from
  2019 to 2022 (down to −15% a year over three years) and positive from 2023 (up to +17%).

The forecasts themselves are ranked alike: the rank correlation between boosting and the random
forest is 0.89, between the elastic net and OLS 0.86, and between boosting and the elastic net
0.75.

## 7. Survivorship: what the models may be learning

**The risk.** Every company here is in the FTSE 350 in 2026. A company that was small, illiquid
or volatile in some past month and is in the index today has, on average, risen since. A model
trained on this sample learns that small, illiquid and volatile stocks earn more, whether or not
they do in the full market.

**What the panel shows.** It shows exactly that pattern, and it does not fade as the end of the
sample approaches. Top-minus-bottom-third spreads of next month's demeaned return, a year:

| Signal | 2000-2007 | 2008-2016 | 2017-2026 |
|---|---|---|---|
| Amihud illiquidity | 8.7% | 13.2% | 10.6% |
| Residual volatility | 8.2% | 11.3% | 9.3% |
| Size (value traded) | −9.7% | −12.3% | −10.3% |

**Why it does not fade.** Selection by today's index does not have to weaken near the end. A
stock that was small in 2024 and is in the FTSE 350 in 2026 has also risen. Spreads of 9-13% a
year for illiquidity and size are far beyond the UK small-firm premium in survivorship-free data.
Exeter's SMB earned 1.3% a year from 1980 to 2016 (t 0.6), and AQR's UK SMB −2.3% a year from
1988 to 2026.

**The conclusion.** Amihud, size and residual volatility together carry over 20% of boosting's
SHAP, and the top decile, where most of every model's return is, leans towards such stocks. The
survivorship bias therefore probably flatters the twenty-signal models more than OLS-3 (whose
size signal it also flatters). It cannot be separated with this data; it would need a
point-in-time universe including companies that left the index.

## 8. Validation

Four checks were added to `ukf validate`; all pass. There are now 66 checks in total (62 earlier
ones, also passing).

| Check | Result |
|---|---|
| Boosting recovers a planted nonlinear signal | see below |
| All twenty signals at month t are unchanged (to rounding, below 1e-12) when every later return and volume is rewritten | largest difference 0 locally, 1.8e-15 on Python 3.10 |
| No training month within 1 month before or 12 after a validation fold; folds cover every month | 0 violations |
| Diebold-Mariano test size: equally accurate forecasts with AR(1) loss gaps, nominal 5% | 6.2% rejection in 600 samples |

**The planted signal.** It is a U-shape in `mom_2_12`, which a linear model cannot see, plus a
threshold in `r1` and a weak interaction of `mom_2_6` with `vol_12`. The other sixteen signals
are noise.
- Boosting captured 43-58% of the true R-squared, depending on the sample length.
- It ranked the two strong planted signals first and second and beat OLS.
- It did not separate the weak interaction from noise, and it gave the noise signal `ind_mom` 8%
  of the mean |SHAP|.

**How the criterion changed.** It was first written as "the top three SHAP signals are all
planted", and then as "planted signals hold over half the SHAP". Both failed on the noise result
above. The check now requires what boosting does reliably: the two strong planted signals first.
The failures are reported here, not hidden, because they are the reason the SHAP shares in
Section 5 are read cautiously.

Unit tests (`tests/test_ml.py`, 6 tests) check:
- the signal definitions against direct computations;
- the ranking and the targets;
- the fold gaps;
- R-squared and the DM test on known cases;
- the planted signal.

## 9. Limits

- **Survivor sample** (Section 7). This is the largest limit, and it probably favours the models
  that weigh illiquidity and size.
- **No fundamentals.** This tests nonlinearity in price signals, not Gu, Kelly and Xiu's
  characteristic set. Their gains came largely from interactions with fundamentals and liquidity,
  which this sample cannot provide.
- **Short history.** There are 224 out-of-sample months of 160-250 stocks. The Diebold-Mariano
  tests have little power, so "no significant difference" is not "no difference".
- **Six models were compared,** with no correction for multiple comparisons. Day 14 adds one.
- **Small grids** were chosen before the run. Wider searches would add more overfitting risk than
  information with this much data.
- **Costs** are Day 9's model, with no market impact. Equal weights in illiquid stocks overstate
  what could be traded.
- **Some signals overlap the others' monthly targets** only through the purge and embargo. The
  12-month embargo matches the longest common look-back (`mom_2_12`), but `mom_13_36` and
  `season` look back further, so some leakage between cross-validation folds remains possible
  for those two. It affects only the choice of hyperparameters, not the out-of-sample
  evaluation, which uses only data before each refit.

## References

- Gu, S., Kelly, B. and Xiu, D. (2020). Empirical asset pricing via machine learning. *Review of
  Financial Studies* 33(5), 2223-2273.
- Lopez de Prado, M. (2018). *Advances in Financial Machine Learning*. Wiley, ch. 7.
- Lundberg, S. M. et al. (2020). From local explanations to global understanding with
  explainable AI for trees. *Nature Machine Intelligence* 2, 56-67.
- Ke, G. et al. (2017). LightGBM: a highly efficient gradient boosting decision tree. *NeurIPS*.
- Diebold, F. X. and Mariano, R. S. (1995). Comparing predictive accuracy. *Journal of Business
  and Economic Statistics* 13(3), 253-263.
- Heston, S. L. and Sadka, R. (2008). Seasonality in the cross-section of stock returns. *Journal
  of Financial Economics* 87(2), 418-445.
- Amihud, Y. (2002). Illiquidity and stock returns. *Journal of Financial Markets* 5(1), 31-56.
- Abdi, F. and Ranaldo, A. (2017). A simple estimation of bid-ask spreads from daily close, high,
  and low prices. *Review of Financial Studies* 30(12), 4437-4480.
