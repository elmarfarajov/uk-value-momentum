# Changelog

## v1.0.0: Platform and working paper (Day 15)

### Added

* `ukf analyze` writes the factor summary to `docs/results`; `ukf reproduce` runs analyze,
  validate and gallery and writes `docs/results/manifest.json` (hashes of raw files and outputs,
  versions, git commit); `ukf reproduce --check OLD.json` names what changed.
* `ukf dashboard`: a Streamlit app (factors, risk, mixes, gallery) on `ukfactors.explore`, whose
  statistics are held to `stats.table` by a validation check.
* `ukf paper`: a reportlab typesetter for the project's Markdown dialect, and the 30-page working
  paper [paper/uk-value-momentum-working-paper.pdf](paper/uk-value-momentum-working-paper.pdf)
  (15 sections, 3 appendices, 20 figures, 9 tables).
* [Executive summary](docs/EXECUTIVE-SUMMARY.md), [twelve key figures](docs/KEY-FIGURES.md) and
  ADR 0025.
* Five validation checks (77 in all): raw files match their records, dashboard statistics match
  the analysis, eleven of the paper's numbers recomputed, manifest comparison detects changes,
  every paper figure is a gallery chart. `tests/test_platform.py` has seventeen tests.
* `paper` and `dashboard` extras; CI uploads a coverage report.

### Fixed

* The dashboard's cache is keyed by the data directory, so a changed `UKF_DATA` cannot show stale
  data.

## v0.14.0: Combination, timing and multiple testing

### Added

* `ukfactors.rigour`:
  * out-of-sample factor combinations (equal weight, inverse volatility, equal risk contribution,
    long-only maximum Sharpe on a Ledoit-Wolf covariance) and the in-sample frontier;
  * volatility scaling, Ehsani-Linnainmaa factor momentum, a return-based value-spread proxy with
    Campbell-Thompson out-of-sample R-squared;
  * Bonferroni, Holm and Benjamini-Hochberg-Yekutieli adjustments, the deflated Sharpe ratio, PBO
    by combinatorially symmetric cross-validation, White's reality check and Hansen's SPA.
* `ukfactors.gallery.rigour`: eleven charts and a ledger of the project's 104 rebuildable
  strategies.
* The note [Combination, timing and multiple testing](docs/notes/combination-and-multiple-testing.md)
  and ADR 0024.
* Six validation checks (72 in all): the expected maximum Sharpe ratio against simulation, PBO on
  noise and on a planted edge, reality-check and SPA size, equal risk contributions, adjustments
  against statsmodels, and no look-ahead in the combination weights. `tests/test_rigour.py` has
  seven tests.

## v0.13.0: Machine learning in the UK cross-section

### Added

* `ukfactors.ml`:
  * twenty ranked price and trading signals;
  * purged K-fold cross-validation with an embargo;
  * six models (OLS-3, OLS, elastic net, random forest, LightGBM, a neural network) refitted every
    December;
  * out-of-sample R-squared, Diebold-Mariano tests, decile portfolios and TreeSHAP values;
  * a stored walk-forward result keyed by the panel and settings, because the full run takes
    about three hours.
* `ukfactors.gallery.learning`: eleven charts.
* The note [Machine learning in the UK cross-section](docs/notes/machine-learning-cross-section.md)
  and ADR 0023.
* Four validation checks (66 in all): a planted nonlinear signal, no look-ahead in the twenty
  signals, purged-fold gaps, and Diebold-Mariano size. `tests/test_ml.py` has six tests.
* `scikit-learn` and `lightgbm` as dependencies.

## v0.12.1: Corrections to Days 10-12

### Fixed

* **Day 10, the AIM treated group.**
  * The list was written from memory, and 20 of its 63 priced companies did not belong. Next,
    Greggs and four others were on the main market; others joined AIM during the window.
  * Both groups now come from the London Stock Exchange's own lists of all companies, five Wayback
    Machine copies from January 2012 to October 2016 (`ukfactors.data.lse`).
  * `yahoo.AIM_COMPANIES` gives each of 63 treated tickers with the names printed in the lists.
  * `yahoo.AIM_ALUMNI` keeps out the 15 FTSE 350 members found on AIM in any list.
  * Every Day 10 result, chart and table was recomputed. The note opens with a correction.
* **Day 11, FCA matching.**
  * WH Smith (616 disclosures, the third most shorted company) and Eurowag were wrongly counted
    as never shorted. Two aliases now match them, and every Day 11 number was recomputed.
  * The claim that all unmatched companies had been checked by hand is replaced by a full search.
  * The reporting threshold is corrected (0.2%, and 0.1% from 2020 to February 2024).
* **Day 12, wording.**
  * The event days were not chosen blind.
  * The hindsight-beta comparisons were exploratory.
* **Chart titles.** Two Day 10 titles are corrected: Amihud and zero-return days, and the event
  study's range.

### Added

* A validation check that the AIM groups match the Exchange's lists (62 in all) and two tests.
* `xlrd` as a dependency, to read the Exchange's `.xls` files.

## v0.12.0: Brexit, sterling and the gilt crisis (Day 12)

### Added

* `ukfactors.shocks`:
  * fixed event days, and market, sterling and gilt drivers on common days;
  * pre-event betas, and daily long/short factors from month-end lists;
  * market-model event windows with empirical p-values;
  * daily cross-sectional slopes, exact attribution and list persistence;
  * a size and power simulation of event-study tests.
* `yahoo.fetch_indices` (FTSE indices and gilt funds) and `fred.gbpusd_daily`.
* Twelve charts, the Day 12 note, ADR 0022.
* Five validation checks (61 in all) and 9 tests.

## v0.11.0: Short sellers (Day 11)

### Added

* `ukfactors.data.fca`:
  * the FCA's short-position disclosures, 2012-2026, stored locally only;
  * cleaning of duplicates and same-day conflicts;
  * public positions as spells, with a rule for stale positions;
  * short interest at any date, openings and closings;
  * matching to the FTSE 350 by normalised name, with aliases.
* `ukfactors.data.yahoo.fetch_daily`: daily returns of today's FTSE 350; `ukf data fetch` now also
  fetches these and the FCA file.
* `ukfactors.shorts`:
  * month-end short interest by company;
  * short interest by decile of any signal;
  * portfolio returns by short-interest group, spreads with Newey-West t and market alpha;
  * a shuffling placebo;
  * daily event studies;
  * the concentration of holders;
  * a disclosure simulator and a brute-force check.
* Ten charts, the Day 11 note, ADR 0021.
* Four validation checks (56 in all) and 8 tests.

## v0.10.0: The AIM stamp-duty experiment (Day 10)

### Added

* `ukfactors.aim`:
  * two-way fixed effects with standard errors clustered by company;
  * difference in differences, with groups and an AIM-specific trend;
  * event studies by quarter, matched controls and balance tables;
  * cumulative abnormal returns;
  * a synthetic control with placebos in space and in time;
  * momentum within a market;
  * a panel simulator for the checks.
* `ukfactors.data.yahoo`:
  * the hand-picked AIM list and the control-group rules;
  * `event_measures` (value traded, Amihud, Abdi-Ranaldo spread, volatility, zero-return share);
  * `fetch_event`, which `ukf data fetch` now calls. The data are stored locally only.
* Ten charts, the Day 10 note, ADR 0020.
* Five validation checks (52 in all) and 8 tests.

## v0.9.0: Costs and stamp duty (Day 9)

### Added

* `ukfactors.costs`: Abdi-Ranaldo and Corwin-Schultz spread estimators, pooled spreads by
  liquidity decile with an isotonic fit, simulated quotes, equal-weighted long/short legs with
  exit bands and holding periods, a trade-level engine for turnover, spread cost, stamp duty and
  borrowing, break-even multiples and a summary table.
* `ukfactors.data.yahoo.fetch_liquidity`: monthly liquidity estimates from daily OHLCV, stored
  locally only; `ukf data fetch` now fetches them.
* Ten charts, the Day 9 note, ADR 0019.
* Four validation checks (47 in all) and 8 tests.

## v0.8.0: Risk or mispricing? (Day 8)

### Added

* `ukfactors.pricing`: the GRS test, Fama-MacBeth with Shanken standard errors, macro innovations
  (three-month rate, term spread, sterling) and factor exposures, before-and-after publication
  tests, spreads by size group, and rolling pricing errors.
* Ten charts, the Day 8 note, ADR 0018.
* Four validation checks (43 in all) and 9 tests.

## v0.7.0: Crashes and tail risk (Day 7)

### Added

* `ukfactors.crashes`: bear and panic states, the Daniel-Moskowitz option regression, returns by
  state, constant-volatility and out-of-sample dynamic scaling, distribution moments, generalised
  Pareto peaks over threshold with VaR and expected shortfall, and the Hill estimator.
* Ten charts, the Day 7 note, ADR 0017.
* Four validation checks (39 in all) and 9 tests.

## v0.6.0: Quality and value traps (Day 6)

### Added

* `ukfactors.quality`: the QMJ sample, value-quality mixes, value's alpha with and without QMJ,
  returns by window, quality in market falls, the country table, a bootstrap of the Sharpe gain,
  and stock-level trap buckets (long-term losers split by volatility, with trap rates).
* Ten charts, the Day 6 note, ADR 0016.
* Four validation checks (35 in all) and 9 tests.

## v0.5.0: Value's lost decade (Day 5)

### Added

* `ukfactors.lostdecade`: episode statistics, a sup-Wald break test with a block-bootstrap p-value,
  the bootstrap probability of a loss, the expanding mean with a Newey-West band, attribution to
  factor loadings, the gilt-yield beta, and the value and growth legs against the market.
* Twelve charts, the Day 5 note, ADR 0015.
* Four validation checks (31 in all) and 10 tests.

## v0.4.0: Time-series momentum on UK assets (Day 4)

### Added

* `ukfactors.tsmom`: constant-maturity gilt returns from yields, the pound's carry-trade excess
  return, ex-ante EWMA volatility, sign / linear / moving-average signals, volatility-scaled
  time-series momentum with overlapping holding periods and an optional skip, lookback grids,
  MOP's pooled predictive regression with month-clustered errors, the quarterly smile regression,
  a time-shift placebo, crisis tables, and stock-level time-series vs cross-sectional strategies.
* `fred.gilt_yield`: the OECD UK ten-year yield (`IRLTLT01GBM156N`).
* Twelve charts, the Day 4 note, ADRs 0013-0014.
* Four validation checks (27 in all) and 14 tests (101 in all).

## v0.3.0: Industry momentum and sector rotation (Day 3)

### Added

* `ukfactors.industry`: twelve groups (ICB industries, investment trusts separate), industry
  returns, industry momentum, stock-level industry and industry-neutral signals, Fama-MacBeth
  regressions, lagged cross-correlations, relative returns, placebo groupings, dispersion, spanning,
  within-group momentum, yearly rotation.
* `momentum.ranks`, `overlapping` and `event_time` take an exact leg `count` for small
  cross-sections.
* Twenty charts, the Day 3 note (12 tables), ADR 0012.
* Four validation checks (23 in all) and 13 tests (87 in all, 99% coverage).

### Fixed

* Industry legs held four long and three short through a floating-point boundary in the percentile
  ranks; exact counts now (ADR 0012). One-month industry momentum is 5.5% a year (*t* = 2.1), not 4.5%.

## v0.2.0: The anatomy of momentum (Day 2)

### Added

* `ukfactors.momentum`: formation returns, Jegadeesh-Titman overlapping portfolios and the J x K
  grid, event-time profiles, residual momentum (Blitz-Huij-Martens), the 52-week high, decile
  returns, quintile transitions, spells, industry composition, the UK market's sterling total
  return, market states (Cooper-Gutierrez-Hameed), conditional betas (Grundy-Martin), calendar-month
  and seasonal-dummy regressions, predictive regressions, summaries.
* `ukfactors.sectors`: ICB industries from Wikipedia's free-text sector labels; constituents now
  carry their sector.
* Twenty-two charts, the Day 2 note (19 tables), ADRs 0009-0011.
* Six validation checks (19 in all): Jegadeesh-Titman portfolios against a brute-force loop,
  residual momentum against statsmodels, signals that use only the past, event time against the
  K = 1 strategy, serially clean stock returns, unit flips that reverse.
* Eighteen tests (74 in all, 99% coverage).

### Fixed

* **Stock prices.** Yahoo's monthly bars mishandle dividend adjustments; prices are now daily
  adjusted closes sampled at month end (ADR 0011).
* **Cleaning.** Impossible-move ceiling +300% (was +400%), and unit flips of at least a factor of 3
  that reverse within 36 months are caught. 22 series excluded, 327 kept (39 and 310 before).
* **Day 1 corrected.** The survivors' premium is 4.0% a year (was 7.7%), and survivor momentum
  earns 4.1% against AQR's 6.1% (was 6.8%); see the Errata in the Day 1 note. Factor-level results
  are unchanged.
* The 52-week-high ranking lost months to ties; ties are now broken by 12-1 momentum.
* A sector rule matched "biotechnology" to Technology before Health Care.

## v0.1.1: Day 1 extended

### Added

* `ukfactors.analysis`: factor regressions with Newey-West errors, the value-momentum frontier and
  tangency weight, rolling correlations, calendar-year returns, start-date sensitivity,
  autocorrelations and Ljung-Box tests, drawdown episodes, factors rebuilt from Exeter's 2x3
  portfolios, 5x5 grids and deciles, market states, bootstrap Sharpe distributions.
* Thirteen new charts (24 in all): alphas, the mix, rolling correlation, the 5x5 grids, the six
  factor legs, deciles, calendar years, start dates, bootstrap distributions, autocorrelation,
  drawdown episodes, rates and currency, market states.
* The Day 1 note doubled to about twenty pages: a new Section 6 with eleven tables (20 in all) and
  five new references.
* Four validation checks (13 in all): regressions and autocorrelations against statsmodels, the
  tangency weight against a brute-force search, and Exeter's factors against their portfolios.
* ADR 0004 (alphas reported raw, against the market and against the other factors) and ADR 0005
  (Exeter's portfolios, with the 25 size-momentum sort flagged as annual).
* Seventeen tests (56 in all, 98% coverage); synthetic Exeter portfolio files in the fixtures.

### Found

* UK value's alpha is significant once momentum is controlled for (7.6% a year, *t* = 3.5).
* Exeter's 25 size-momentum portfolios are re-formed once a year and show almost no momentum
  premium.

### Fixed

* Chart subtitles were cut off at the right edge; the wrap width is now narrower.

## v0.1.0: Fifty-four years of UK factors (Day 1)

### Added

* `ukfactors.data`: loaders for AQR's *Value and Momentum Everywhere* and *Quality Minus Junk*
  workbooks, the Exeter Xfi Centre factors and portfolios, FRED's UK rate and GBP/USD, and
  today's FTSE 350 from Wikipedia and Yahoo. Every download is fingerprinted in a manifest.
* `ukfactors.panel`: one monthly panel in sterling, 1972 to 2026, converting AQR's dollar
  series to sterling.
* `ukfactors.stats`: Newey-West *t*-statistics, Lo (2002) Sharpe ratio standard errors,
  stationary-bootstrap intervals, drawdowns, decade statistics.
* `ukfactors.survivorship`: removes Yahoo's pence/pound and ×10 unit flips, builds 12-1
  momentum, and measures the survivorship bias.
* `ukfactors.validation`: nine checks, all passing on the real data.
* `ukf` command line: `data fetch|list`, `stats`, `validate`, `gallery`.
* Eleven charts, the Day 1 note, ADRs 0001-0003, 39 tests on synthetic data (98% coverage).

### Found

* AQR's UK factors are in US dollars.
* Exeter's downloadable files differ from the statistics in its 2013 paper, and end in June
  2016, not December 2017.
