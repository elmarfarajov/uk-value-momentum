# uk-value-momentum

**Value and momentum in the UK stock market, 1972–2026.** A fifteen-day empirical study:
factors, momentum's anatomy, value's lost decade, crashes, risk or mispricing, trading costs
and UK stamp duty, the 2014 AIM stamp-duty natural experiment, short sellers, Brexit and the
gilt crisis, machine learning, and a final working paper.

[![CI](https://github.com/elmarfarajov/uk-value-momentum/actions/workflows/ci.yml/badge.svg)](https://github.com/elmarfarajov/uk-value-momentum/actions/workflows/ci.yml)

![Fifty-four years of UK value and momentum](docs/images/long-history.png)

## Day 1 in numbers

| Factor (sterling) | Sample | Mean a year | Sharpe | 95% bootstrap interval | Newey-West *t* |
|---|---|---|---|---|---|
| Momentum (AQR, rank-weighted) | 1972–2026 | 7.2% | 0.49 | [0.22, 0.80] | 3.32 |
| UMD (AQR, Fama-French style) | 1987–2026 | 12.8% | 0.83 | [0.42, 1.33] | 4.51 |
| Value (AQR, rank-weighted) | 1981–2026 | 3.0% | 0.21 | [−0.14, 0.59] | 1.14 |
| HML (AQR) | 1988–2026 | 5.6% | 0.49 | [0.09, 0.94] | 2.33 |
| 50/50 value and momentum | 1981–2026 | | 0.86 | | |

* UK momentum clears a *t* of 3 in both constructions and both sources; UK value does not.
* Value and momentum correlate −0.61, so the mix's worst drawdown is 25%, against 70% for value
  alone.
* **AQR's UK factors are in US dollars** (undocumented). Everything here is converted to
  sterling ([ADR 0002](docs/adr/0002-aqr-in-dollars.md)).
* **Exeter's files are not its paper:** momentum averages 0.99% a month in the files against
  0.77% in Gregory et al. (2013).
* Free stock data is survivor data: today's FTSE 350 "beat" the market by 4.0% a year (corrected in v0.2.0).
* **Value is a premium once momentum is held constant:** its alpha rises from 2.2% (*t* = 0.8)
  to 7.6% (*t* = 3.5), and HML Devil's from 2.4% to 10.0% (*t* = 4.8).
* Momentum is a story about losers and small firms: small past losers earned 1.1% a year over
  cash for 36 years; momentum among small firms earned 14.8% (*t* = 5.2).
* Momentum and quality pay when the market falls (17.8% and 19.4% a year in down months).
* Value's Sharpe ratio is negative for every start year from 2004 to 2014.

![Value is a premium once momentum is held constant](docs/images/factor-alphas.png)

Read the full note: [Fifty-four years of UK factors](docs/notes/fifty-four-years-of-uk-factors.md).
The note runs to about twenty pages, with 24 charts and 20 tables. All charts: [GALLERY.md](docs/GALLERY.md). Thirteen checks: [VALIDATION.md](docs/VALIDATION.md). Decisions: [docs/adr](docs/adr).

## Day 2: the anatomy of momentum

* **Short horizons pay, long ones give it back.** Held one month, 3- to 12-month signals earn 5-8% a
  year; held twelve months, about zero. Cohorts gain for three months and give back 14% over five
  years.
* **The skip month matters:** Sharpe 0.32 with it, 0.14 without; last month's losers beat last
  month's winners by 8.4% a year.
* **Residual momentum halves the risk:** Sharpe 0.49 against 0.28, drawdown 41% against 71%, market
  beta −0.08 against −0.54.
* **UK momentum loses in April, when the tax year ends:** 2.0 to 3.3 points below other months in
  all three survivorship-free series (Exeter *t* = −3.5); past losers rebound 3.6% in an average
  April. January shows nothing.
* **UMD pays after rising markets** (14.6% a year) and stalls after falling ones (1.8%).
* **Survivorship hides the short leg:** among today's FTSE 350 the losers *beat* the average stock;
  in Exeter's survivorship-free portfolios both legs earn.
* A data defect (Yahoo's monthly bars) was found and fixed; Day 1's survivorship figures are
  corrected ([Errata](docs/notes/fifty-four-years-of-uk-factors.md#errata-v020)).

![UK momentum loses in April](docs/images/calendar.png)

Read the full note: [The anatomy of momentum](docs/notes/the-anatomy-of-momentum.md) - 22 charts,
19 tables.

## Day 3: industry momentum and sector rotation

* **UK stock momentum is stock-specific.** Industry-neutral momentum keeps the whole Sharpe ratio
  (0.32 vs 0.32, correlation 0.95) - the opposite of Moskowitz and Grinblatt's US finding.
* **Industry momentum lives at one month:** last month's top three industries beat the bottom
  three by 5.5% a year (*t* = 2.1); twelve-month industry momentum earns 1.9% (*t* = 0.6).
* **Last month, stocks reverse and industries continue:** Fama-MacBeth slopes of −0.19 (*t* = −2.7)
  on a stock's own last month and +0.14 (*t* = 2.5) on its industry's.
* **Real industries are distinct but no better than random groups for momentum** (39th percentile
  of 200 placebo groupings); no lead-lag network between industries.
* **Momentum is strongest among investment trusts** (Sharpe 0.50, *t* = 2.3).

![Stocks reverse, industries continue](docs/images/one-month.png)

Read the full note: [Industry momentum](docs/notes/industry-momentum.md) - 20 charts, 12 tables.

## Day 4: time-series momentum on UK assets

* **Trend following paid in UK equity, gilts and sterling:** Sharpe 0.21, 0.32 and 0.13; the
  volatility-scaled portfolio 0.36 (1973-2026), beating 99% of placebos with time-shifted signals.
* **A smile, not a beta:** quarterly returns against the UK market have curvature 1.02 (*t* = 3.6)
  and no linear exposure; gains in six of seven stress episodes (+27% in the dot-com bust, +21% in
  2022).
* **The one-month predictability of UK assets is an artefact** of the OECD gilt yield being a
  monthly average (autocorrelation 0.32); equity and sterling show none. The 12-1 rule is unaffected
  (Sharpe 0.38).
* **Factor momentum is stronger:** timing six UK factors by their own past return gives a Sharpe of
  0.88 (0.69 skipping the latest month), correlation 0.16 with asset trend following.
* **Among stocks, time-series momentum is cross-sectional momentum** plus a net market bet that
  earned little (alpha *t* = 0.1).

![Trend following pays most when the market moves most](docs/images/tsm-smile.png)

Read the full note: [Time-series momentum](docs/notes/time-series-momentum.md) - 12 charts, 14 tables.

## Day 5: value's lost decade

* **2007-2020 cost UK value 18% to 66%, depending on the measure:** HML −18%, HML Devil −44%, AQR's
  multi-measure VAL −66%. The US (−51%) and Europe (−58%) lost too; Japan gained 16%.
* **Rare, not a break:** a loss this deep has about a 5% probability under HML's pre-2007 record
  (1% for VAL), and a sup-Wald test finds no significant break in the mean (p = 0.30).
* **Growth won, value did not lose:** the growth decile beat the market by 47% (2007-2016); the
  value decile kept pace (+4%).
* **Value became a gilt-yield bet:** +3.8% per point rise in the 10-year yield in 2007-2020
  (*t* = 3.5), none before; yields fell 4.3 points.
* **Since 2020, HML's Sharpe ratio is 1.54;** VAL is still 44% below its 2007 peak. No book values in
  free UK data, so the revaluation decomposition is not attempted (ADR 0015).

![Value's lost decade](docs/images/ld-cumulative.png)

Read the full note: [Value's lost decade](docs/notes/value-lost-decade.md) - 12 charts, 11 tables.

## Day 6: quality and value traps

* **Cheap UK stocks are usually junk:** HML's correlation with AQR's quality-minus-junk factor
  (QMJ) is −0.30 since 1993, and below zero in 90% of three-year windows.
* **Holding both halves the risk for the same return:** HML 5.5% a year at 11% volatility, QMJ 5.4%
  at 9%, the 50/50 mix 5.5% at 6%. Sharpe ratio 0.90 against 0.50 for HML; the bootstrap puts the
  gain at 0.14 to 0.72 (90%).
* **Controlling for quality raises value's alpha** from 8.0% to 9.7% a year; HML's QMJ loading is
  −0.44.
* **Quality paid for the lost decade:** in 2007-2020 HML lost 1.4% a year, QMJ gained 10.5%, the mix
  compounded +89%. Since October 2020 the roles have reversed.
* **International:** the correlation is negative in 20 of 24 countries; the US is an exception.
* **Stock level, survivors only:** safe cheap FTSE 350 stocks lose 30% in a year a third as often as
  risky ones (4.9% against 14.1%), but the survivor panel flatters the risky ones' returns
  (ADR 0016).

![Value, quality and the mix](docs/images/qv-cumulative.png)

Read the full note: [Quality and value traps](docs/notes/quality-and-value-traps.md) - 10 charts, 10 tables.

## Day 7: crashes and tail risk

* **Momentum crashes when a falling market rebounds:** April 2009 −33% (market +11%), November 2020
  −25% (market +12%).
* **In bear markets momentum is short a call:** its extra up-market beta is −0.87 (*t* = −2.4).
  Panic months in which the market rose cost 20% a year; bear markets as a whole did not.
* **Constant-volatility scaling** raised UMD's Sharpe ratio from 0.83 to 1.28 and turned its
  skewness from −1.7 to +0.2. It helped in all 24 of AQR's countries.
* **The tail is fat but its index is uncertain:** a generalised Pareto gives ξ = 0.24 for UMD, but
  0.14-0.36 depending on the threshold. The normal model puts the one-in-a-thousand-month loss at
  13%; the fitted tail says 32%.

![Scaled momentum](docs/images/cr-scaled.png)

Read the full note: [Crashes and tail risk](docs/notes/crashes-and-tail-risk.md) - 10 charts, 8 tables.

## Day 8: risk or mispricing?

* **No model prices UK size, value and momentum portfolios together:** the GRS test rejects the
  four-factor model on 31 Exeter portfolios (p = 0.002), though it halves the CAPM's alphas.
* **Momentum's beta is priced** (Fama-MacBeth lambda 10.0% a year, Shanken t = 2.7), but momentum
  has no exposure to rate, term-spread or sterling news.
* **Value shrank after publication** (AQR VAL 8.6% to 0.8% a year after 1993); **momentum did not**.
* **Momentum earns 14.8% among small stocks and 8.8% among big ones** (difference t = 3.0); value
  shows no gap. On balance the UK evidence fits mispricing better than risk for momentum.

![Publication](docs/images/rp-publication.png)

Read the full note: [Risk or mispricing?](docs/notes/risk-or-mispricing.md) - 10 charts, 7 tables.

## Day 9: costs and stamp duty

* **Momentum's 6.7% gross premium nets −0.4%** on today's FTSE 350 since 2005, after spreads
  (4.4%), stamp duty (1.8%) and borrowing (1.0%); without stamp duty it would net +1.3%.
* **Momentum trades 14 times its capital a year**, short-term reversal 42 times. Reversal loses
  13.5% a year net.
* **A 20% exit band** cuts momentum's turnover to 8.6 and nets +0.9%; longer holding periods lose
  the signal faster than they save costs.
* **High-low spread estimators read high when clipped**: 0.41% (Abdi-Ranaldo) and 0.81%
  (Corwin-Schultz) on simulated trades with no spread. Pooling before the square root fixes the
  bias.
* **AQR's UK momentum keeps 6.3% of 13.5%** a year when charged the replica's costs.

![Stamp duty](docs/images/tc-stamp.png)

Read the full note: [Costs and stamp duty](docs/notes/costs-and-stamp-duty.md) - 10 charts, 8 tables.

## Day 10: the AIM stamp-duty experiment

* **Corrected in v0.12.1.** The first treated group was written from memory and included
  main-market companies such as Next and Greggs. Both groups now come from the London Stock
  Exchange's own lists of 2012-2016, and every result was recomputed.
* **Trading did not rise when stamp duty left AIM** in April 2014: value traded −3% against the
  main market (95% CI −25% to +27%).
* **Liquidity did not clearly improve.** Amihud and spreads moved the wrong way. Zero-return days
  fell 4.3 points, but in a drift from 2013, and not with matched controls.
* **Prices moved on ISA eligibility** (+3.4% in six days, t = 2.5), **not on the March 2013
  announcement** of abolition (−0.1%).
* **The synthetic control's gap is survivorship.** It opens a year before abolition. In placebos
  AIM ranks 160th of 174 (p = 0.92), and at fake dates AIM's survivors outgrow the main market by
  +0.10 on average.
* **Momentum's change after abolition** is +2.6% a year (s.e. 10.0%): far too noisy to see a tax.

![Value traded](docs/images/aim-paths.png)

Read the full note: [The AIM stamp-duty experiment](docs/notes/aim-stamp-duty-experiment.md) - 10 charts, 10 tables.

## Day 11: short sellers

* **UK short sellers short momentum's losers and cheap shares.** 54% of the loser decile has a
  public short (0.5% of shares or more) against 25% of winners. 45% of the cheapest decile by
  long-term reversal is shorted, against 33% of the dearest.
* **Shorted companies lag the unshorted by 3.1% a year** (alpha −5.0%, t = −3.0), below 99.4% of
  500 placebo shuffles. The relation is not monotone: above 5% short interest the sign flips
  (+10.6%, t = 1.7).
* **A new short follows a 1.2% fall and precedes a further 0.7% drift** over the 60 days after the
  FCA publishes it (7,359 openings).
* **The ten largest holders carry 59%** of disclosed short interest. Public shorting reached a
  record 51% of companies in June 2026, just before individual disclosures ended.

![Who is shorted](docs/images/sh-by-signal.png)

Read the full note: [Short sellers](docs/notes/short-sellers.md) - 10 charts, 9 tables.

## Day 12: Brexit, sterling and the gilt crisis

* **Momentum was on the right side of Brexit** (+7.5% abnormal over five days, empirical p = 0.01) and
  lost 19.1% in one day on the vaccine news of November 2020. The mini-budget barely moved it.
* **Sterling betas from before the vote did not rank Brexit-day returns** (correlation −0.00 over 208
  companies); betas from the year after did (−0.35), but only in hindsight.
* **The gilt crisis stayed mostly in gilts:** in four sessions long gilts lost 20%, the FTSE 250 8% and
  the FTSE 100 3%.
* **The usual event-study test over-rejects.** With 15 companies of one industry sharing a day, the 5%
  cross-sectional test rejects a true null 24% of the time.

![Brexit across companies](docs/images/bx-cross-section.png)

Read the full note: [Brexit, sterling and the gilt crisis](docs/notes/brexit-sterling-gilts.md) - 12 charts, 11 tables.

## Day 13: machine learning in the UK cross-section

* **No model beats a three-signal linear model with confidence.** Out-of-sample R-squared runs from
  -0.07% (neural network) to 0.18% (random forest) a month against OLS-3's 0.10%. No
  Diebold-Mariano |t| against OLS-3 exceeds 1.5.
* **Twenty signals earn more gross, and costs take it back.** The decile long/short of every
  twenty-signal model beats OLS-3 before costs (gross Sharpe 1.17-1.52 against 0.95, 2011-2026),
  but those models trade 190-280% of the book a month. Net, the random forest leads (12.8% a year,
  Sharpe 0.88, against OLS-3's 8.0%), but the gap's t is 1.3 and it is the best of six.
* **Boosting leans on seasonality, last month's reversal and illiquidity** (13%, 13% and 11% of mean
  |SHAP|). The illiquidity and size spreads on this survivor sample (9-13% a year) are far beyond
  the survivorship-free UK size premium, so the models probably learn survivorship.
* **Purged cross-validation, a planted-signal check and a look-ahead test** guard the design; the
  planted check showed boosting gives a noise signal up to 8% of SHAP.

![What boosting uses](docs/images/ml-shap.png)

Read the full note: [Machine learning in the UK cross-section](docs/notes/machine-learning-cross-section.md) - 11 charts, 6 tables.

## Day 14: combination, timing and multiple testing

* **Simple mixes beat optimised ones.** Out of sample, risk parity and equal weights on six UK
  factors (HML, UMD, QMJ, SMB, MKT and Day 4's trend portfolio) reach Sharpe ratios of 1.39 and
  1.33, 1998-2026. The best single factor reaches 0.73, and an estimated maximum-Sharpe portfolio
  1.03.
* **Timing mostly fails.** Volatility scaling lifts momentum's Sharpe ratio from 0.81 to 1.32 (t
  6.5). Factor momentum earns 0.68 against 1.39 for holding the factors, and a return-based value
  spread has negative out-of-sample R-squared.
* **104 strategies from thirteen days.** 33 have |t| above 1.96, 19 clear Harvey-Liu-Zhu's 3.0
  and 15 survive Holm.
  * Deflated for 104 trials, UMD, the equal-weight mix and the best TSMOM variant pass at 95%.
  * The best Day 2 J x K strategy (0.32) and Day 13's random forest after costs (0.81) do not.
* **Probability of backtest overfitting:** 22% for the J x K grid, 4% for the TSMOM grid and 11%
  for the Day 13 portfolios. White's reality check and Hansen's SPA reject for TSMOM and for the
  Day 13 portfolios.

![Every strategy in the project](docs/images/rig-tstats.png)

Read the full note: [Combination, timing and multiple testing](docs/notes/combination-and-multiple-testing.md) - 11 charts, 9 tables.

## Data, honestly

No raw data is in this repository. AQR's, Exeter's and Yahoo's files are theirs to license.
`ukf data fetch` downloads them into `data/raw` (gitignored) and records each file's URL, time
and SHA-256 in a manifest ([ADR 0001](docs/adr/0001-two-sources-kept-local.md)).

| Source | What | Terms |
|---|---|---|
| [AQR data library](https://www.aqr.com/Insights/Datasets) | value, momentum, market, SMB, HML, HML Devil, UMD, QMJ for the UK and other markets | cite AQR Capital Management, LLC |
| [Exeter Xfi Centre](https://business-school.exeter.ac.uk/research/centres/xfi/famafrench/) | UK SMB, HML, UMD, market, risk-free rate, 1980–2016 | academic use; cite Gregory, Tharyan and Christidis (2013) |
| [FCA short positions](https://www.fca.org.uk/markets/short-selling/notification-disclosure-net-short-positions) | every public net short position of 0.5% or more, by holder, 2012-2026 | FCA website terms; kept locally |
| [FRED](https://fred.stlouisfed.org/) | UK three-month interbank rate, GBP/USD | public domain |
| Yahoo Finance and Wikipedia | today's FTSE 350 daily prices (sampled monthly), daily high-low-close reduced to monthly spread estimates, and ICB sectors; AIM companies of 2012-2016 confirmed against the London Stock Exchange's lists of the time (Wayback Machine copies) (daily bars reduced to monthly measures); survivor samples, used comparatively | personal research use |

The tests and CI never need these files: `tests/conftest.py` writes synthetic data in each
source's own format. Validation checks that need the real data report SKIP without it.

## Day 15: the platform and the working paper

* **[Working paper (PDF, 30 pages)](paper/uk-value-momentum-working-paper.pdf)**: the fifteen days
  as one argument, with 20 figures and 9 tables. Also an
  [executive summary](docs/EXECUTIVE-SUMMARY.md) and the [twelve key figures](docs/KEY-FIGURES.md).
* **One command reruns everything.** `ukf reproduce` rebuilds the results, the validation report and
  the charts, and writes a manifest of hashes and versions; `--check` says what changed.
* **A dashboard on the same functions.** `ukf dashboard` explores any factor, window or mix.
* **77 validation checks**, including eleven of the paper's numbers recomputed from the data.

## Usage

```bash
pip install -e ".[dev]"
ukf data fetch          # download everything into data/raw
ukf data list           # what is stored, with SHA-256
ukf stats               # summary statistics of every UK factor, in sterling
ukf validate --out docs/VALIDATION.md
ukf gallery             # redraw every chart in docs/images
ukf analyze             # factor summary into docs/results
ukf reproduce           # all of the above, plus docs/results/manifest.json
ukf paper               # typeset paper/working-paper.md to PDF (extra: paper)
ukf dashboard           # interactive dashboard (extra: dashboard)
```

## Layout

```
src/ukfactors/
  data/          store (manifest, hashes), aqr, exeter, fred, yahoo
  panel.py       one monthly panel in sterling (dollar-to-sterling conversion)
  stats.py       Newey-West, Lo (2002) Sharpe SE, stationary bootstrap, drawdowns
  analysis.py    alphas with NW errors, the value-momentum mix, portfolio grids, drawdown episodes, ACF
  survivorship.py  cleaning Yahoo's unit flips, 12-1 momentum, the survivorship bias
  momentum.py    J x K portfolios, event time, residual momentum, market states, seasonality, turnover
  sectors.py     ICB industries from free-text sector labels
  industry.py    industry portfolios, industry and industry-neutral momentum, Fama-MacBeth, lead-lag, placebo
  validation.py  77 checks against independent methods, published numbers and the paper
  explore.py     the dashboard's statistics
  dashboard.py   Streamlit app
  reproduce.py   analyze, reproduce and the manifest
  paper.py       Markdown-to-PDF typesetter
  gallery/       every chart, registered so the gallery page and the images cannot drift
docs/notes/      one methodology note per day
docs/adr/        architecture decision records
paper/           the working paper, source and PDF
```

## Related work

This project follows [meridian-investment-platform](https://github.com/elmarfarajov/meridian-investment-platform),
a portfolio management platform whose risk and attribution modules use factor models like
the ones measured here, and [private-markets-lab](https://github.com/elmarfarajov/private-markets-lab),
built alongside it.

## Roadmap

Fifteen days, one release each; see [ROADMAP.md](ROADMAP.md).

## Licence

Code: MIT. Data: see the table above. If you use this work, see [CITATION.cff](CITATION.cff).
