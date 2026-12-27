---
title: Value and Momentum in the United Kingdom, 1972-2026
subtitle: Premia, crashes, costs, stamp duty, short sellers and the limits of the evidence
author: Elmar Farajov
affiliation: Independent research · github.com/elmarfarajov/uk-value-momentum
date: December 2026
keywords: momentum, value, quality, factor investing, UK stock market, stamp duty, transaction costs, short selling, machine learning, multiple testing
jel: G11, G12, G14, G18
abstract: This paper studies the two best-known equity premia, value and momentum, in the United
  Kingdom over fifty-four years. It assembles every free survivorship-free source of UK factor
  returns into one monthly sterling panel (AQR and the Exeter Xfi Centre, 1972-2026) and adds
  stock-level data on today's FTSE 350, effective spreads, the London Stock Exchange's lists of
  AIM companies and the Financial Conduct Authority's register of net short positions. Momentum
  is the strongest and steadiest UK premium: AQR's rank-weighted factor earned 7.2% a year in
  sterling from 1972 (Sharpe ratio 0.49, Newey-West t = 3.3) and the Fama-French-style UMD 12.8%
  from 1987 (Sharpe 0.83, t = 4.5). Value is weak on its own (3.0% a year, Sharpe 0.21) but is a
  premium once momentum and quality are held constant, and it hedges both. Momentum crashes when
  a falling market rebounds; holding it at constant volatility raises its Sharpe ratio from 0.83 to
  1.28. The evidence on whether momentum is risk or mispricing favours mispricing. In practice the
  UK premium is marginal: after spreads, borrowing costs and the 0.5% stamp duty, a monthly
  stock-level momentum strategy on the FTSE 350 nets −0.4% a year, and stamp duty alone is the
  difference between a small profit and a loss. The 2014 abolition of stamp duty on AIM, a natural
  experiment, shows no large rise in trading. Machine learning does not beat a three-signal linear
  model with statistical confidence. Simple out-of-sample combinations of value, momentum, quality
  and trend reach Sharpe ratios of 1.33-1.39. Of 104 strategies rebuilt from the project's code,
  15 survive a Holm correction. Every number is reproduced by one command from the raw data.
---

## Introduction

Value and momentum are the two equity anomalies with the longest academic record. Buying shares
that are cheap relative to their fundamentals, and buying shares that have risen over the past
year while selling those that have fallen, have both earned premia in the United States since at
least the 1960s (Fama and French 1992, 1993; Jegadeesh and Titman 1993), and in most other
developed markets (Rouwenhorst 1998; Asness, Moskowitz and Pedersen 2013). The United Kingdom is
the largest European equity market and has its own long factor histories (Dimson, Nagel and
Quigley 2003; Gregory, Tharyan and Christidis 2013), yet it is usually studied as one country among
many in international panels. Its institutions differ in ways that matter for these premia: the UK
charges a 0.5% stamp duty on every purchase of shares on the main market, its tax year ends in
April rather than December, it publishes every large short position by name, and it abolished
stamp duty on its junior market in 2014.

This paper asks five questions of UK value and momentum, in the order an investor would:

1. **What have the premia earned, and how sure can we be?** (Section 5.)
2. **Where does momentum come from, and when does it fail?** Its anatomy by horizon, industry and
   asset class (Section 6) and its crashes (Section 8).
3. **What happened to value?** Its lost decade and its relation to quality (Section 7).
4. **Is the premium risk or mispricing?** (Section 9.)
5. **Can an investor keep it?** Trading costs, stamp duty, the AIM natural experiment, short
   sellers, macro shocks, machine learning and combination, all held to multiple-testing
   standards (Sections 10 to 13).

The answers in brief. Momentum is the strongest and most robust premium in the UK. The momentum factor
(UMD) survives every test of statistical luck in the project, including deflation for the number of strategies
tried. It is concentrated among small companies and losers, it has no exposure to macroeconomic
risk, and it did not shrink after publication, which together fit mispricing better than
compensation for risk. Value on its own is too weak to separate from zero. It is a premium once
its implicit short positions in momentum and quality are removed, and it earns its place in a
portfolio as a hedge. The UK premium is, however, marginal for an investor who trades shares: the
costs of a monthly momentum strategy on today's FTSE 350 are about as large as its gross return,
and the 0.5% stamp duty decides the sign. The rest of this introduction lists the contributions,
some of which are corrections to the data rather than findings about markets.

### Contributions {-}

- **A clean sterling panel.** AQR publishes its UK factors in US dollars without saying so. The
  paper documents this (AQR's UK market correlates 0.996 with Exeter's market translated into
  dollars and 0.82 with the sterling series) and converts every series. It also shows that the
  Exeter Xfi Centre's downloadable factors are not those in its own published paper: momentum
  averages 0.99% a month in the files against 0.77% in the paper.
- **Survivorship measured, not assumed.** Free UK stock data is a sample of survivors. Today's
  FTSE 350 beat the UK market by 4.0% a year since 2000, a return no investor could have earned.
  Every stock-level result is compared with a survivorship-free factor before it is believed.
- **A UK tax-year effect in momentum.** UK momentum loses in April, the month the UK tax year ends,
  in all three sources (t between −2.8 and −3.5). January, the US tax-loss month, shows nothing.
- **Costs with an exact component.** Effective spreads estimated from daily prices, every trade
  accounted for, and stamp duty, the one cost known exactly, priced separately.
- **A natural experiment.** The 2014 abolition of stamp duty on AIM is studied with difference in
  differences, an event study and a synthetic control, on a treatment group built from the London
  Stock Exchange's own lists.
- **A ledger of everything tried.** All 104 strategies the project can rebuild are put through
  Holm, deflated Sharpe ratio, probability of backtest overfitting and reality-check tests, and the
  results are sorted into robust, fragile and not established.
- **Reproducibility.** One command (`ukf reproduce`) rebuilds every table and chart from the raw
  files and records their hashes; 77 validation checks hold each statistical method to an
  independent reference.

## Related literature

**Value.** Graham and Dodd (1934) and Basu (1977) found that cheap shares earn more. Fama and
French (1992, 1993) built the HML factor from book-to-market. Asness and Frazzini (2013) showed
that updating prices monthly (HML Devil) gives a stronger factor. The decline of value after 2007
is documented by Arnott, Harvey, Kalesnik and Linnainmaa (2021), Fama and French (2021) and Lev and
Srivastava (2022). In the UK, Dimson, Nagel and Quigley (2003) find a value premium from 1955.

**Momentum.** Jegadeesh and Titman (1993) documented returns to buying past winners and selling
past losers; Carhart (1997) made it a factor; Rouwenhorst (1998) and Liu, Strong and Xu (1999)
found it outside the US, the latter in the UK. Its anatomy has been studied through formation
horizons (Novy-Marx 2012), residual returns (Blitz, Huij and Martens 2011), the 52-week high
(George and Hwang 2004), industries (Moskowitz and Grinblatt 1999) and market states (Cooper,
Gutierrez and Hameed 2004). Its crashes are the subject of Daniel and Moskowitz (2016) and Barroso
and Santa-Clara (2015). Time-series momentum is due to Moskowitz, Ooi and Pedersen (2012), and
factor momentum to Ehsani and Linnainmaa (2022).

**Quality and combination.** Asness, Frazzini and Pedersen (2019) define quality minus junk.
Asness, Moskowitz and Pedersen (2013) show that value and momentum are negatively correlated
everywhere, so that combinations dominate. DeMiguel, Garlappi and Uppal (2009) show that naive
diversification is hard to beat out of sample.

**Risk or mispricing.** Tests in this paper follow Gibbons, Ross and Shanken (1989), Fama and
MacBeth (1973) with Shanken (1992) errors, Daniel and Titman (1997), Chordia and Shivakumar (2002)
and McLean and Pontiff (2016).

**Costs and taxes.** Trading costs of anomalies are measured by Korajczyk and Sadka (2004),
Lesmond, Schill and Zhou (2004), Novy-Marx and Velikov (2016) and Frazzini, Israel and Moskowitz
(2018). Spreads are estimated from daily prices following Corwin and Schultz (2012) and Abdi and
Ranaldo (2017). On transaction taxes, Umlauf (1993), Bond, Hawkins and Klemm (2005), Matheson
(2011), Capelle-Blancard and Havrylchyk (2016) and Colliard and Hoffmann (2017) are the main
references.

**Short sellers.** Diamond and Verrecchia (1987), Dechow, Hutton, Meulbroek and Sloan (2001),
Asquith, Pathak and Ritter (2005), Boehmer, Jones and Zhang (2008) and Jones, Reed and Waller (2016)
show that short sellers are informed; Jank, Roling and Smajlbegovic (2021) study disclosure rules.

**Machine learning and multiple testing.** Gu, Kelly and Xiu (2020) is the benchmark for machine
learning in the cross-section; Lopez de Prado (2018) for purged cross-validation. Harvey, Liu and
Zhu (2016), Bailey and Lopez de Prado (2014), Bailey, Borwein, Lopez de Prado and Zhu (2017), White
(2000) and Hansen (2005) give the tools for asking which results could be luck.

## Data

### Factor returns

Table: The sources.

| Source | Series | Period | Notes |
|---|---|---|---|
| AQR, Value and Momentum Everywhere | VAL, MOM (rank-weighted, UK) | 1972-01 to 2026-07 (VAL from 1981-07) | US dollars; converted to sterling |
| AQR, Quality Minus Junk | MKT, SMB, HML, HML Devil, UMD, QMJ (GBR sheets) | MKT 1986-, UMD 1987-, SMB/HML 1988-, QMJ 1993- | US dollars; converted to sterling |
| Exeter Xfi Centre (Gregory, Tharyan and Christidis 2013) | RMRF, SMB, HML, UMD and 6, 10, 25 portfolios | 1980-10 to 2016-06 | sterling; academic use |
| FRED | UK three-month rate, ten-year gilt yield, GBP/USD | 1972-2026 | gilt priced from the yield |
| Yahoo Finance | daily prices and volume of today's FTSE 350, AIM companies, FTSE indices | 1999-2026 | survivor sample |
| London Stock Exchange (Wayback copies) | list of all companies, 2012-2016 | five lists | AIM treatment group |
| FCA | net short positions of 0.5% or more | 2012-11 to 2026-07 | 108,850 disclosures |

The factor panel is monthly and in sterling. AQR's UK series are in US dollars. A long/short
factor return in sterling is the dollar return divided by one plus the pound's monthly change
against the dollar; the market is converted to a sterling excess return over the UK rate. The
Exeter files reproduce the market in Gregory, Tharyan and Christidis (2013, Table 1) exactly, but
not the other factors: momentum averages 0.99% a month in the files and 0.77% in the paper, HML
0.39% against 0.31%. The files are used as published and the gap is reported.

The two independent sources agree on momentum and not on value. Over 1987 to 2016, AQR's and
Exeter's UMD correlate 0.94. Their HML series correlate 0.77 and average 4.9% a year in AQR against
1.5% in Exeter. A UK value result therefore depends on how value is built, and the paper reports
both.

### Stock-level data and survivorship

Free UK stock prices exist only for companies that still trade. The stock-level sample is today's
FTSE 350, with prices from daily closes (monthly bars from Yahoo mishandle dividends; this was
found and corrected during the project). Today's FTSE 350 beat the UK market by 4.0% a year
since 2000 (Figure 1). Momentum built on these survivors earns 4.1% a year against 6.1% for AQR's
survivorship-free factor over the same months: the losers that survived rebounded, which flatters
the short leg's losses. Every stock-level result in this paper is therefore comparative, a
measurement on a biased sample checked against a survivorship-free factor, and the direction of the
bias is stated each time.

![Free data remembers only the winners: today's FTSE 350 against the market, and momentum on survivors against AQR's survivorship-free factor.](../docs/images/survivorship.png){width=0.95}

### Corrections made on the way

Three data problems were found during the project and corrected, and are reported because they
would change results elsewhere. Yahoo Finance's monthly bars mishandle dividends, so prices are
taken from daily closes. A first list of AIM companies, written from memory, contained main-market
companies; the treatment group was rebuilt from five archived copies of the London Stock Exchange's
own list. A name-matching step missed two heavily shorted companies in the FCA file and was
extended with aliases. Appendix B lists every correction.

## Methods

All returns are monthly and simple; means and volatilities are annualised by 12 and √12.

**Inference on means.** A factor's mean return is tested with a Newey-West t-statistic, using the
Bartlett kernel and the automatic lag length of Newey and West (1994). Sharpe ratios carry the
standard error of Lo (2002) and a 95% interval from the stationary bootstrap of Politis and Romano
(1994), which keeps the factors' autocorrelation.

$$ t_NW = r̄ / √( Ω̂ / T ),  Ω̂ = γ̂₀ + 2 Σ_{j=1..L} (1 − j/(L+1)) γ̂_j $$

**Factor regressions.** Alphas are intercepts of time-series regressions on the market and the
other factors, with Newey-West errors. The GRS test (Gibbons, Ross and Shanken 1989) asks whether a
model's alphas on a set of test portfolios are jointly zero. Fama-MacBeth (1973) cross-sectional
regressions estimate prices of risk, with Shanken (1992) errors for the estimated betas.

**Event studies and natural experiments.** Abnormal returns use market models estimated before
each event. Because many companies share one event day, inference uses portfolio tests rather than
the cross-sectional test, which over-rejects (Section 11). The AIM study uses two-way fixed-effects
difference in differences with standard errors clustered by company (Bertrand, Duflo and
Mullainathan 2004), and a synthetic control (Abadie, Diamond and Hainmueller 2010) with placebos in
space and in time.

**Tail risk.** Extreme losses are modelled with a generalised Pareto distribution fitted beyond a
threshold, and the Hill (1975) estimator (McNeil, Frey and Embrechts 2015).

**Machine learning.** Models are refitted each December on all earlier months and predict the next
twelve. Hyperparameters are chosen by purged and embargoed cross-validation (Lopez de Prado 2018,
ch. 7): training months whose labels overlap a validation fold, or whose momentum signals contain
the fold's returns, are dropped.

**Multiple testing.** Every strategy the project can rebuild is entered in a ledger. Holm's
correction controls the family-wise error rate; the deflated Sharpe ratio (Bailey and Lopez de
Prado 2014) compares each Sharpe ratio with the expected maximum of as many tries; the probability
of backtest overfitting (Bailey et al. 2017) asks how often the in-sample winner falls below the
median out of sample; White's (2000) reality check and Hansen's (2005) SPA test ask whether the
best strategy beats a benchmark after the search.

$$ DSR = Φ( (SR̂ − SR₀) √(T − 1) / √(1 − γ̂₃ SR̂ + (γ̂₄ − 1)/4 · SR̂²) ) $$

where SR₀ is the expected maximum Sharpe ratio of N independent trials of zero-mean strategies.

**Validation.** Each method is held to an independent reference: the Newey-West t to statsmodels,
the bootstrap to its nominal coverage, the momentum signal to a look-ahead test, the AQR conversion
to Exeter's sterling series, the PBO to pure noise and to a planted edge, and so on. The 77 checks
are listed in the repository's validation report; all pass on the full data.

## The premia

Table 2 summarises every UK factor in sterling. It is produced by `ukf analyze` from the raw files.

Table: UK factors in sterling. Annualised mean and volatility; Sharpe ratio with a 95% stationary-bootstrap interval; Newey-West t; worst peak-to-trough fall.

| Factor | Period | Mean | Vol. | Sharpe | 95% interval | t (NW) | Skew | Max DD |
|---|---|---|---|---|---|---|---|---|
| MOM (AQR) | 1972-01 to 2026-07 | 7.2% | 14.6% | 0.49 | [0.21, 0.81] | 3.32 | −0.50 | 59% |
| VAL (AQR) | 1981-07 to 2026-07 | 3.0% | 14.2% | 0.21 | [−0.14, 0.59] | 1.14 | −0.28 | 70% |
| UMD (AQR) | 1987-01 to 2026-07 | 12.8% | 15.4% | 0.83 | [0.42, 1.34] | 4.51 | −1.71 | 53% |
| HML (AQR) | 1988-07 to 2026-07 | 5.6% | 11.3% | 0.49 | [0.09, 0.91] | 2.33 | 0.14 | 49% |
| HML Devil (AQR) | 1988-07 to 2026-07 | 3.7% | 13.7% | 0.27 | [−0.12, 0.66] | 1.34 | 0.21 | 61% |
| QMJ (AQR) | 1993-07 to 2026-07 | 5.3% | 9.3% | 0.57 | [0.23, 0.95] | 2.94 | −0.13 | 26% |
| SMB (AQR) | 1988-07 to 2026-07 | −2.3% | 11.8% | −0.20 | [−0.55, 0.14] | −1.11 | −0.23 | 71% |
| MKT (AQR) | 1986-01 to 2026-01 | 4.7% | 14.8% | 0.32 | [0.04, 0.69] | 2.03 | −0.94 | 52% |
| UMD (Exeter) | 1980-10 to 2016-06 | 11.8% | 14.9% | 0.79 | [0.40, 1.25] | 4.18 | −0.95 | 48% |
| HML (Exeter) | 1980-10 to 2016-06 | 3.4% | 11.0% | 0.31 | [−0.16, 0.80] | 1.36 | −0.52 | 55% |

![Fifty-four years of UK value and momentum: growth of one pound in each zero-cost factor, in sterling.](../docs/images/long-history.png)

**Momentum is the strongest and steadiest premium.** AQR's rank-weighted momentum earned 7.2% a
year from 1972, with a Sharpe ratio of 0.49 and a t of 3.3; its bootstrap interval excludes zero.
UMD earned 12.8% a year from 1987 (Sharpe 0.83, t = 4.5). Its Sharpe ratio stays between 0.23 and
0.61 whatever start year is chosen.

**Value is weak and fragile.** AQR's value earned 3.0% a year from 1981 (Sharpe 0.21, t = 1.1),
and its interval includes zero. It had not regained its March 2007 peak by July 2026, and it lost
money in both the 1990s and the 2010s. Its Sharpe ratio is negative for every start year from 2004
to 2014. Fama-French HML did better (Sharpe 0.49, t = 2.3).

**Value is a premium once momentum is held constant.** Value's CAPM alpha is 2.2% a year
(t = 0.8). Controlling for momentum it is 7.6% (t = 3.5), and HML Devil's rises from 2.4% to 10.0%
(t = 4.8). A cheap share is often one whose price has fallen, so value holds an implicit short
position in momentum, and that position drags its raw record down.

**Value and momentum hedge each other.** Their correlation in the UK is −0.61. An equal mix had a
Sharpe ratio of 0.86 from 1981, against 0.21 for value and 0.54 for momentum alone over the same
months (Figure 3). The worst drawdown falls from 70% and 59% to 18%.

![Half value, half momentum: the Sharpe ratio and worst drawdown of every mix, and the growth of one pound.](../docs/images/value-momentum-mix.png)

**Momentum is a story about losers and small firms, and pays when the market falls.** In Exeter's
portfolios, small past losers earned 1.1% a year over cash for 36 years. Momentum among small firms
earned 14.8% a year (t = 5.2) against 8.8% among big ones. Momentum earned 17.8% a year in down
months and 1.6% in up months, and gained 4.0% a month on average in the market's worst 5% of
months. Factor returns are autocorrelated (first-order autocorrelation about 0.24, Ljung-Box
p < 0.001); the market's is 0.05.

## The anatomy of momentum

### Horizons, the skip month and long-run reversal

On the survivor sample since 2001, every formation period from three to twelve months earns 5% to
8% a year when held for one month; held twelve months, the same signals earn −1.8% to +1.8%. The
skip month matters: twelve-month momentum without a skip has a Sharpe ratio of 0.14 and with a
one-month skip 0.32, because last month's winners lose the next month (the top decile of one-month
returns earns 8.4% a year less than the bottom, t = −2.7; Jegadeesh 1990; Lehmann 1990).

Momentum is a few good months followed by years of giving back. Cohorts of winners minus losers
gain 1.2% in their first three months and lose in every month from the fourth to the twenty-fourth;
by month 60 the cumulative spread is −14.0% (Figure 4). This is the long-run reversal of De Bondt
and Thaler (1985), and it suggests that part of momentum is an overreaction that later corrects.

![Momentum is a few good months followed by years of giving back: winners minus losers by month after formation.](../docs/images/event-time.png)

In the UK the recent half of the signal carries momentum: months t−6 to t−2 earn 5.4% a year and
months t−12 to t−7 3.2%, the opposite of Novy-Marx's (2012) US finding. Ranking on residual
returns, unexplained by market, size and value, halves the risk: a Sharpe ratio of 0.49 against
0.28, a worst drawdown of 41% against 71%, and a market beta of −0.08 against −0.54. Nearness to
the 52-week high, measured at month ends, does not work (−0.7% a year), although it correlates
0.88 with momentum. Momentum trades a lot: 27% of the long leg is replaced every month, and 77% of
top-quintile stocks are still there a month later but only 25% a year later.

### April, the end of the UK tax year

UK momentum loses in April (Figure 5). Momentum earns 2.0 points a month less in April than in
other months in AQR's MOM (t = −2.8), 2.9 points less in UMD (t = −2.8) and 3.3 points less in
Exeter's UMD (t = −3.5). January, the US tax-loss month, shows nothing. The losers drive it:
Exeter's past losers earn 3.6% over cash in April and −0.2% in other months. The UK tax year ends on
5 April, so tax-loss selling falls in March and early April, and the rebound of the sold losers
hurts the short leg (Reinganum and Shapiro 1987). Residual momentum has no April effect (−0.2
points, t = −0.2): the April rebound works through factor exposures, not stock-specific returns.

![UK momentum loses in April, the month the tax year ends: mean monthly return of AQR's UK momentum by calendar month, 1972-2026, with 95% intervals.](../docs/images/calendar.png){width=0.85}

### Market states and industries

UMD earns 14.6% a year after a 24-month market rise (t = 6.3) and 1.8% after a fall; Exeter's UMD
shows the same pattern (12.7% against 2.5%). Only 68 months follow a falling market, so the
difference is not significant, and AQR's rank-weighted MOM shows no such pattern. UMD's 24-month
beta rises 0.76 for every unit of past market return; it reached −1.34 in May 2022.

Unlike in the US (Moskowitz and Grinblatt 1999), UK stock momentum is stock-specific. Ranking each
stock against its own industry gives industry-neutral momentum with the same Sharpe ratio as raw
stock momentum (0.32), and the two correlate 0.95. Twelve-month industry momentum is weak (Sharpe
0.12) and sits at the 39th percentile of 200 random groupings of the same stocks. Industry
momentum lives at one month instead: ranking industries on last month's return earns 5.5% a year
(t = 2.1). In Fama-MacBeth regressions a stock's own last-month return predicts a lower return
(−0.19 points per standard deviation, t = −2.7) and its industry's a higher one (+0.14, t = 2.5):
short-term reversal is a stock effect, while at the industry level news keeps diffusing (Hou 2007; Figure 6).
Momentum is strongest among investment trusts (Sharpe 0.50, t = 2.3).

![Last month: stocks reverse, industries continue. Fama-MacBeth slopes with 95% Newey-West intervals, and the growth of one pound in one-month industry and stock strategies, 2001-2026.](../docs/images/one-month.png)

### Time-series momentum

Time-series momentum asks each asset about its own past: hold it if its excess return over the
past year was positive, short it otherwise (Moskowitz, Ooi and Pedersen 2012). Applied to UK
equity, a constant-maturity ten-year gilt priced from the yield and the pound against the dollar,
each scaled to 10% volatility, the diversified portfolio earned 2.9% a year at 8.2% volatility
(Sharpe 0.36) from 1973, with a worst drawdown of 21%. Trend following paid in all three asset
classes (Sharpe ratios: gilts 0.32, equity 0.21, the pound 0.13). Only 1% of 500 placebos that
shift each asset's signal by a random number of months match the actual Sharpe ratio.

Trend following has a smile (Figure 7): quarterly returns against the UK market fit a U-shape with
curvature 1.02 (t = 3.6) and no linear exposure (−0.04, t = −0.9). It behaves like a long straddle
on the market, as Fung and Hsieh (2001) found for trend-following funds, and it made money in six
of seven UK stress episodes, including +27% in the dot-com bust and +21% in the 2022 gilt crisis.
Timing six UK equity factors by their own twelve-month return gives a Sharpe ratio of 0.88. Among
stocks, time-series momentum is cross-sectional momentum in disguise: the two correlate 0.78 and
the time-series strategy has no alpha over the cross-sectional one (t = 0.1).

![Trend following pays most when the stock market moves most, in either direction: quarterly time-series momentum returns against the UK market excess return.](../docs/images/tsm-smile.png){width=0.8}

## Value, its lost decade, and quality

### The lost decade

From January 2007 to September 2020 UK value lost money, as it did in the US and Europe (Figure 8).
How much depends on the definition: HML, updated once a year, lost 18%; HML Devil, which uses
current prices, lost 44%; AQR's multi-measure VAL lost 66%. AQR's value lost 65% in the UK, 51% in
the US and 58% in Europe, and gained 16% in Japan. Resampling HML's pre-2007 record in blocks, a
165-month loss this deep has a probability of about 5%; for VAL about 1%. There is no significant
break in the mean: the largest Wald statistic for a change in HML's average (Andrews 1993) is 6.1
against a 5% critical value of 8.85, and it comes at the end of the decade, not its start.

![UK value lost money for fourteen years; how much depends on how value is measured. Growth of one pound in each value factor; the shaded period is January 2007 to September 2020.](../docs/images/ld-cumulative.png)

An investor would have halved, not abandoned, the estimate. HML's expanding mean fell from 6.8% a
year in 2006 to 3.5% in September 2020, a band that still contained both zero and 6.8%; by July
2026 it was back to 5.6% and excluded zero. During the decade value became a bet on gilt yields:
HML gained 3.8% for each percentage point rise in the ten-year yield (t = 3.5), against −0.7%
before 2007, and yields fell 4.3 points over the decade. Growth stocks won rather than value stocks
losing: from 2007 to June 2016 Exeter's value decile beat the market by 4% in total and the growth
decile by 47%. The decomposition of Arnott et al. (2021) into changes in valuation spreads needs
book values, which free UK data does not provide, so it is not attempted.

### Quality as the remedy for value traps

A value trap is a share that is cheap for a good reason. Asness, Frazzini and Pedersen's (2019)
quality minus junk buys profitable, growing, safe companies and sells the opposite. In the UK cheap
shares are usually junk: HML's correlation with QMJ is −0.30, and below zero in 90% of rolling
three-year windows. Holding both halves the risk for the same return (Figure 9): HML earned 5.5% a
year at 11.0% volatility, QMJ 5.4% at 9.3%, and the 50/50 mix 5.5% at 6.0%, a Sharpe ratio of 0.90.
In 1,000 block-bootstrap histories the mix fails to beat HML in 0.9%. Controlling for quality
raises value's alpha from 8.0% (t = 3.4) to 9.7% (t = 3.9).

![Value and quality took turns; holding both earned value's return with half the risk. Growth of one pound, July 1993 to January 2026.](../docs/images/qv-cumulative.png)

Quality paid for value's lost decade: from January 2007 to September 2020 HML lost 1.4% a year and
QMJ gained 10.5%, and the mix compounded +89%. Since October 2020 the roles have reversed. Quality
is a hedge: its quarterly market beta is −0.43 (t = −7.5). Across AQR's 24 countries the QMJ-HML
correlation is negative in 20, and the mix beats the better single factor in 18. At stock level,
among the cheapest 30% of FTSE 350 survivors, the safest third lost 30% or more over the next year
in 4.9% of stock-years and the riskiest third in 14.1%; but the riskiest third still earned the
most, a result the survivor sample flatters because the risky cheap stocks that failed are missing.

## Crashes and tail risk

Momentum is the best-paid UK factor and the one with the worst crashes. UMD's worst month, April
2009, lost 33% while the market rose 11%; its second worst, November 2020, the vaccine news, lost
25%. Of the twelve worst months, seven followed a two-year market fall and in nine the market rose (Figure 10).
After a two-year fall UMD's beta is −0.21 when the market falls and −1.08 when it rises: momentum is
short a call in bear markets (Daniel and Moskowitz 2016). Bear markets are not bad for momentum on
average (12% a year, against 13% in bull markets); the losses are concentrated in panic months in
which the market rose.

![UMD's twelve worst months since 1987, with the market's return in the same month; red bars follow a two-year market fall.](../docs/images/cr-worst.png){width=0.9}

Holding momentum at constant volatility (Barroso and Santa-Clara 2015) raises UMD's Sharpe ratio
from 0.83 to 1.28 and turns its skewness from −1.71 to +0.24; the worst fall shrinks from 53% to
32% (Figure 11). Over the out-of-sample period from 1997 shown in the figure the gains are 0.76 to
1.25. Daniel and Moskowitz's dynamic weight, forecast out of sample, also helps (0.76 to 0.94), but
its weight is unbounded and reached 15 in June 2005; capped at two it gives 1.22. Scaling helped
momentum in all 24 of AQR's countries (median gain +0.21; the UK +0.44).

![Holding momentum at constant volatility raised its Sharpe ratio and removed the crashes. Growth of one pound from July 1997.](../docs/images/cr-scaled.png)

The left tail is fat but its index is poorly pinned down. A generalised Pareto fit beyond the worst
tenth of months gives a tail index of 0.24 for UMD, but 0.36 or 0.14 at the worst 15% or 5%. A
normal model understates momentum's extreme losses by more than half: UMD's one-in-a-thousand-month
loss is 13% under a normal model, 29% empirically and 32% from the fitted tail, with an expected
loss beyond it of 46%.

## Risk or mispricing

A premium can be compensation for a risk investors bear or a mispricing they have not traded away.
If it is risk, a factor model should price the test portfolios, the premium should line up with
macroeconomic risk, it should survive publication, and it should not depend on how hard the stocks
are to trade.

Table: Four tests of risk against mispricing, Exeter's UK portfolios, October 1980 to June 2016 (AQR for the longer history).

| Prediction if risk | Value | Momentum |
|---|---|---|
| A factor model prices the test portfolios | GRS rejects CAPM, three- and four-factor models on 31 portfolios (four-factor GRS 2.0, p = 0.002); on 25 size-value portfolios alone even the CAPM is not rejected (p = 0.54) | priced only by a factor built from itself: Fama-MacBeth price of risk 10.0% a year (Shanken t = 2.7) |
| Exposure to macroeconomic risk | — | none: three-month rate, term spread and sterling explain 0.4% of UMD's variance |
| Survives publication | shrank: VAL 8.6% to 0.8% a year after 1993 (t of change −1.7), Exeter HML 7.1% to 1.2% | did not: MOM 5.6% to 8.3%, Exeter UMD unchanged at about 12% |
| Independent of trading difficulty | no gap: 3.9% small against 2.8% big (t = 0.4) | concentrated: 14.8% small against 8.8% big (t = 3.0) |

The UK evidence fits mispricing better than risk for momentum (Table 3, Figure 12). It survives
publication, is concentrated where arbitrage is costly (Hong, Lim and Stein 2000; Israel and
Moskowitz 2013), has no macro exposure, and is "priced" only by a factor built from itself. Macro
betas can fit a third of the cross-section only with a zero-beta rate of 19% a year, which is not a
risk explanation. For value the evidence is too weak to decide: its premium in this sample is small
and fragile, and its post-publication decline (McLean and Pontiff 2016) fits either arbitrage or bad
luck.

![Value shrank after it was published; momentum did not. Annualised mean before and after December 1993.](../docs/images/rp-publication.png){width=0.85}

## Can an investor keep it?

### Spreads, turnover and stamp duty

A factor premium is earned by a portfolio that trades at no cost. In the UK each purchase of shares
on the main market also pays 0.5% stamp duty. Free UK bid-ask data do not exist, so effective
spreads are estimated from Yahoo's daily high, low and close prices with Abdi and Ranaldo (2017),
pooled within liquidity deciles: the usual practice of clipping monthly estimates at zero and then
averaging reads 0.41% when the true spread is zero. Since 2015 the median spread is 1.52% in the
least liquid tenth of today's FTSE 350 and 0.51% in the middle.

Table: Long/short strategies on today's FTSE 350, March 2005 to September 2026, a year. Costs: half-spread on every trade, 0.5% stamp duty on long-leg purchases, 1% a year to borrow the short leg.

| Strategy | Turnover (× capital) | Gross | Spread | Stamp duty | Borrow | Net |
|---|---|---|---|---|---|---|
| Momentum (12-1) | 14 | 6.7% | 4.4% | 1.8% | 1.0% | −0.4% |
| Momentum, exit band 20% | 8.6 | 5.7% | — | — | — | +0.9% |
| Short-term reversal | 42 | 6.0% | — | — | — | −13.5% |
| Long-term reversal (60-13) | 8 | 3.9% | — | — | — | −0.5% |

![After spreads, stamp duty and borrowing, momentum's 6.7% gross premium becomes −0.4%; reversal strategies lose more.](../docs/images/tc-cost-stack.png)

Momentum's 6.7% gross premium becomes −0.4% net (Table 4, Figure 13). **Stamp duty is the
difference**: without it momentum would net +1.3% a year; at the 2% rate charged before 1984 it
would net −5.7%. Trading less recovers part of the premium: holding a winner until it leaves the top
20% instead of the top 10% cuts turnover from 14 to 8.6 times a year and nets +0.9%. Charged the
replica's costs, AQR's survivorship-free UK momentum keeps 6.3% of its 13.5% a year over the same
period, and its Sharpe ratio falls from 0.88 to 0.41; because published factors trade less than the
replica, this is an upper bound on their costs.

### A natural experiment: stamp duty abolished on AIM

Measuring the tax by accounting is not evidence of its effect. The UK ran an experiment. In the
Budget of 20 March 2013 the Chancellor announced that shares on growth markets such as AIM would be
freed from stamp duty, and the exemption took effect on 28 April 2014; main-market shares kept
paying 0.5%. The same Budget let AIM shares be held in ISAs from 5 August 2013, which separates a
demand shock from a cost shock. The treated group is 62 operating companies that the London Stock
Exchange's own lists show on AIM in every list from 2012 to 2016; the control is 181 main-market
operating companies of today's FTSE 350.

![AIM trading did not rise when the tax went: log value traded relative to 2012, AIM against the main market.](../docs/images/aim-paths.png)

Trading did not rise when the tax went (Figure 14). Over two years either side of abolition, AIM's
value traded changed by −3% against the main market (95% interval −25% to +27%), which rules out a
large rise but not a modest one. No specification shows a significant rise in trading. Liquidity
measures did not clearly improve, and spreads point the wrong way for a cost cut. Prices moved on
ISA eligibility, not on the announcement: AIM beat matched main-market companies by 3.4% in the six
trading days from 5 August 2013 (t = 2.5) and by −0.1% around the Budget. The synthetic control
shows a gap that opened a year before abolition and did not grow with it, and AIM's fit ratio ranks
160th of 174 in-space placebos (p = 0.92). Momentum's profits in AIM did not change measurably
(+2.6% a year relative change, s.e. 10.0%). The survivor sample is the largest threat: AIM's
survivors traded far below their 2012 level in 2010 and then caught up, so designs that lean on long
pre-trends inherit the bias; the two-year window, where pre-trends are flat, does not. What the
experiment rules out is a large, fast response to the tax.

## Who is on the other side: short sellers and shocks

### Short sellers

Since November 2012 every net short position of 0.5% of a UK company's shares or more has been
published by name. Matched to today's FTSE 350 operating companies, the FCA's register shows that
short sellers short past losers and cheap shares: in the bottom momentum decile 54% of companies
have a public short, against 25% in the top decile, and in the cheapest decile by long-term reversal
45% against 33% in the dearest. They sit on the same side as momentum and the opposite side to
value.

![Shorted companies lag the unshorted by 3.1% a year; above 5% of shares the sign flips.](../docs/images/sh-portfolios.png)

Shorted companies earn less: equal-weighted, they lag the unshorted by 3.1% a year (t = −1.7), with
an alpha of −5.0% (t = −3.0), and the spread is below 99.4% of 500 placebos that shuffle the short
flags within each month (Figure 15). The relation is not monotone: companies with 2-5% of shares
shorted lag by 7.4% (t = −2.4), but those above 5% beat the unshorted by 10.6% (t = 1.7), the
signature of crowded shorts and squeezes (Engelberg, Reed and Ringgenberg 2018). A new short
position follows a 1.2% fall and precedes a further drift of 0.7% over the 60 days after the FCA
publishes it. The industry is concentrated: the ten largest holders carry 59% of disclosed short
interest. The evidence is a few points a year in a survivor sample, with t-statistics near 2 and
signs that change with the period.

### Brexit, the pandemic and the gilt crisis

Five event days were fixed from the public record: the Brexit vote (24 June 2016), the Covid crash
and the vaccine news of 2020, and the mini-budget and gilt-market rescue of 2022. Momentum was on
the right side of Brexit (+1.6% abnormal on the day, +7.5% over five days). Its largest move of the
decade came on good news: on the vaccine announcement of 9 November 2020 it lost 19.1% in a day, as
past losers rose 16.8%. Sterling betas estimated before the vote did not rank Brexit-day returns
(correlation −0.00 across 208 companies); betas from the year after correlate −0.35 with the same
returns. The gilt crisis stayed mostly in gilts: in four sessions long gilts lost 20% and the FTSE
100 3%. The usual cross-sectional event test is wrong in this setting: with one event day shared by
companies in the same industry it rejects a true null 24% of the time at the 5% level, against 6%
for the portfolio test (Kolari and Pynnönen 2010). Each event is one observation; an event study
shows how unusual a day was, not what the next shock will do. Figure 16 shows the two sharpest UK shocks of the decade.

![Brexit hit domestic shares (−7.2% FTSE 250, −3.1% FTSE 100); the mini-budget hit gilts and spared neither index. Level from the close before the event = 100.](../docs/images/bx-two-days.png)

## Machine learning in the cross-section

Gu, Kelly and Xiu (2020) found that trees, boosting and neural networks roughly double the
out-of-sample R-squared of linear models in US shares. On today's FTSE 350 operating companies,
with twenty price and trading signals, a walk-forward from 2008 and hyperparameters chosen by purged
cross-validation, none of five models beats a three-signal linear model (OLS-3: size, 12-1 momentum
and long-term reversal) with any statistical confidence. Monthly out-of-sample R-squared figures lie
between −0.07% and 0.18%, and no Diebold-Mariano (1995) test against OLS-3 has |t| above 1.5 (Figure 17).

![Out-of-sample R-squared of each model, pooled over 224 months from January 2008, with the Diebold-Mariano t against OLS-3.](../docs/images/ml-oos-r2.png){width=0.85}

Table: Decile long/short portfolios from model forecasts, March 2011 to August 2026, before and after the costs of Section 10.

| Portfolio | Gross | Gross Sharpe | Turnover / month | Cost | Net | Net Sharpe |
|---|---|---|---|---|---|---|
| Momentum (12-1) | 5.3% | 0.23 | 118% | 6.8% | −1.6% | −0.07 |
| OLS-3 | 13.9% | 0.95 | 85% | 5.9% | 8.0% | 0.55 |
| OLS (20 signals) | 15.7% | 1.17 | 282% | 14.8% | 0.9% | 0.07 |
| Elastic net | 18.3% | 1.31 | 272% | 14.8% | 3.5% | 0.25 |
| Random forest | 21.8% | 1.52 | 192% | 9.0% | 12.8% | 0.88 |
| Gradient boosting | 18.7% | 1.27 | 226% | 11.1% | 7.6% | 0.51 |
| Neural network | 16.8% | 1.17 | 265% | 14.0% | 2.8% | 0.19 |

![After costs the best model, a random forest, has a net Sharpe ratio of 0.88 (gross 1.52); momentum alone −0.07.](../docs/images/ml-net-sharpe.png){width=0.85}

In portfolios every model that uses all twenty signals earns more before costs than OLS-3, but they
trade two to three times the book each month and costs remove most of the gain (Table 5, Figure 18).
Only the random forest keeps a clearly higher net return (12.8% against 8.0%, Sharpe 0.88 against
0.55), and it is one of six models tried; Section 13 shows it fails the deflated Sharpe ratio. The
signals boosting relies on most after seasonality and last month's reversal are illiquidity,
volatility and size, which a sample of today's survivors probably rewards for the wrong reason.

## Combination, timing and multiple testing

### Combining six UK factors

The combination universe is AQR's five UK factors in sterling plus the time-series momentum of
Section 6, July 1993 to January 2026. Value and momentum correlate −0.32, value and quality −0.30,
and quality and the market −0.53, so mixes beat their parts. Estimated only from past data, the
simplest mixes do best out of sample (Table 6, Figure 19): risk parity reaches a Sharpe ratio of
1.39 and equal weights 1.33, against 0.73 for the best single factor over the same months and 1.03
for an estimated maximum-Sharpe portfolio, whose estimation error costs more than its optimism gains
(DeMiguel, Garlappi and Uppal 2009).

Table: Out-of-sample combinations of six UK factors, July 1998 to January 2026. Weights from an expanding window and a Ledoit-Wolf (2004) covariance of earlier months.

| Combination | Mean | Volatility | Sharpe | t | Worst drawdown at 10% volatility |
|---|---|---|---|---|---|
| Equal weight | 4.9% | 3.7% | 1.33 | 6.4 | 24% |
| Inverse volatility | 4.4% | 3.5% | 1.24 | 6.7 | 20% |
| Risk parity | 4.7% | 3.4% | 1.39 | 7.1 | 21% |
| Maximum Sharpe | 6.1% | 6.0% | 1.03 | 5.1 | 32% |

![Simple mixes beat optimised ones: the in-sample frontier with the out-of-sample combinations.](../docs/images/rig-frontier.png)

Timing mostly fails. Volatility scaling rescues momentum (Sharpe 0.81 to 1.32 over this period),
but factor momentum as a timing rule earns a Sharpe ratio of 0.68, about half of what holding all
the factors earns, and a return-based value spread forecasts nothing out of sample.

### What survives

The project tried many things. Every strategy it can rebuild, 104 in all, was entered in one
ledger: published factors, the momentum grid of Section 6, time-series momentum variants, the
machine-learning portfolios and the combinations. Of the 104, 33 have |t| above 1.96, 19 clear the
threshold of 3.0 proposed by Harvey, Liu and Zhu (2016), and 15 survive a Holm correction (Figure
20).

![104 strategies tested in this project, sorted by Newey-West t: 33 clear 1.96, 19 clear Harvey-Liu-Zhu's 3.0, 15 survive Holm.](../docs/images/rig-tstats.png)

Table: Overfitting tests on three strategy families.

| Family | Strategies | Months | Best Sharpe | PBO | White p | Hansen SPA p |
|---|---|---|---|---|---|---|
| Momentum J × K (survivors, gross) | 50 | 307 | 0.41 | 22% | 0.09 | 0.02 |
| Time-series momentum lookback × hold | 28 | 613 | 0.66 | 4% | < 0.001 | < 0.001 |
| Machine-learning portfolios, net of costs | 7 | 186 | 0.88 | 11% | 0.007 | < 0.01 |

Taking the four tests together, the UK results sort into three groups.

- **Robust:** the momentum factor (UMD from both AQR and Exeter); time-series momentum on UK assets;
  diversified combinations of value, momentum, quality and trend; volatility-managed momentum.
  These have long, survivorship-free samples and clear every bar.
- **Fragile:** the machine-learning edge after costs (it passes White's test and has a low PBO but
  fails the deflated Sharpe ratio at 0.81); volatility-scaled quality; value on its own (HML t 2.2
  since 1993).
- **Not established:** the stock-level J × K momentum variants on the survivor sample; factor
  momentum as a timing rule; value timing with a return-based spread; the size premium.

## Robustness and limitations

**Robustness.** The main conclusions do not rest on one source or one definition. Momentum's
premium appears in AQR's rank-weighted MOM, AQR's UMD and Exeter's UMD, which correlate 0.94 over
their common period; its April loss appears in all three. Value's weakness appears in both AQR's
and Exeter's HML and in AQR's multi-measure VAL. Sharpe ratios carry bootstrap intervals that keep
autocorrelation, regressions carry Newey-West errors, cross-sectional tests carry Shanken errors,
and every strategy in the paper is in the multiple-testing ledger.

**Limitations.** Five deserve emphasis.

1. **Survivorship at stock level.** Every stock-level result (momentum anatomy, costs, AIM, short
   sellers, machine learning) uses companies that survive today. The bias is measured and signed
   each time, but it cannot be removed with free data.
2. **No book values.** Free UK accounting data is not available, so value at stock level uses a
   price-based stand-in (long-term reversal), and the valuation-spread decomposition of value's lost
   decade is not possible.
3. **Estimated costs.** Spreads are estimated from daily prices, not observed quotes; only stamp duty
   is known exactly. Market impact for large portfolios is not modelled.
4. **Short samples for events.** The AIM experiment has about fifty months either side and wide
   intervals; each macro shock is a single observation.
5. **Licensed data.** AQR's and Exeter's files and Yahoo's prices are not redistributed. The
   repository records the hash of every raw file so that a replication can confirm it used the same
   bytes.

## Conclusion and future research

Over fifty-four years, momentum is the UK's strongest equity premium and value its most fragile.
Momentum survives every statistical test in this paper, behaves like mispricing rather than
compensation for risk, crashes when falling markets rebound, and can be held at constant
volatility to remove most of those crashes. Value is a premium only once its short positions in
momentum and quality are removed; its real contribution is as a hedge, and the simplest
combinations of value, momentum, quality and trend reach out-of-sample Sharpe ratios near 1.4.

For an investor who trades UK shares the picture is less favourable. The costs of a monthly
momentum strategy are about as large as its gross return, and the 0.5% stamp duty decides whether
it makes or loses money. Removing the tax from AIM did not produce a large rise in trading, which
suggests that the tax is a cost to strategies more than a barrier to markets. Machine learning,
applied to price signals on a survivor sample, adds little that survives costs and deflation.

Four extensions would sharpen these answers: survivorship-free stock-level data with accounting
values (to rebuild value from fundamentals and to test value traps without bias); quote-level
spreads and market impact; the new UK short-selling regime from July 2026, which publishes
aggregate positions by issuer; and a pre-registered out-of-sample test of the robust strategies
from 2027.

## Appendix A. Reproducibility {-}

The repository is a Python package, `ukfactors`, with a command-line interface:

- `ukf data fetch` downloads every source into `data/raw` and records its URL, time and SHA-256;
- `ukf analyze` writes the factor summary (Table 2);
- `ukf validate` runs the 77 validation checks;
- `ukf gallery` redraws the 184 charts, including every figure in this paper;
- `ukf reproduce` runs all of the above and writes `docs/results/manifest.json` with the hashes of
  the raw files and of every output, the package and library versions and the git commit;
  `ukf reproduce --check OLD.json` says which raw files or outputs differ from an earlier run;
- `ukf paper` typesets this paper; `ukf dashboard` opens an interactive dashboard.

Continuous integration runs linting, strict typing, the test suite on Python 3.10 to 3.12 with
synthetic data in each source's format, the validation suite without the licensed files, and an
install of the wheel on its own. Decisions that shaped the analysis are recorded in 22
architecture decision records.

## Appendix B. Corrections log {-}

Table: Corrections made during the project.

| Version | What was wrong | Effect |
|---|---|---|
| v0.2.0 | Yahoo monthly bars mishandle dividends | prices from daily closes; Day 1 survivorship premium corrected to 4.0% |
| v0.3.0 | first industry momentum put four industries long and three short | corrected; one-month result stronger |
| v0.9.0 | clipped monthly spread estimates biased upward (~0.4%) | pooled estimator; early defective Yahoo bars excluded, costs from 2005 |
| v0.12.1 | AIM list written from memory included main-market companies | treatment group rebuilt from five LSE lists, 2012-2016 |
| v0.12.1 | FCA name matching missed WH Smith and Eurowag | aliases added |
| v0.14.0 | Hansen SPA recentring was inverted in a first implementation | caught by size and power simulations before use |

\newpage

## Appendix C. The fifteen days {-}

The study was built as fifteen daily notes, each released as a version of the repository with its
own charts, tables and validation checks (Day N is version 0.N.0; Day 15 is 1.0.0). Table 9 lists the
question each day asked and the answer it reached; every number is from the body of this paper.

Table: The fifteen days, in order.

| Day | Question | Answer |
|---|---|---|
| 1 | What have UK value and momentum earned? | Momentum 7.2% a year (Sharpe 0.49, t = 3.3), value 3.0% (Sharpe 0.21); survivor data understates momentum |
| 2 | Which part of the momentum signal pays? | The skip month and months t−6 to t−2; winners give the gain back within two years |
| 3 | Is UK momentum an industry effect? | No: industry-neutral momentum correlates 0.95 with stock momentum |
| 4 | Does trend following work on UK assets? | Sharpe 0.36 from 1973, with a smile against the market (curvature t = 3.6) |
| 5 | Why did value lose for fourteen years? | January 2007 to September 2020; the size of the loss depends on the definition |
| 6 | Does quality cure value traps? | HML with QMJ: value's return at 6.0% volatility, a Sharpe ratio of 0.90 |
| 7 | When does momentum crash? | When a falling market rebounds; constant volatility lifts UMD's Sharpe from 0.83 to 1.28 |
| 8 | Risk or mispricing? | Value shrank after publication, momentum did not |
| 9 | What does trading cost? | Momentum's 6.7% gross premium becomes −0.4% after spreads, stamp duty and borrowing |
| 10 | Did abolishing stamp duty on AIM raise trading? | No: AIM value traded did not rise relative to the main market |
| 11 | What do short sellers know? | Shorted companies lag the unshorted by 3.1% a year |
| 12 | How did UK shocks move the factors? | Momentum lost 19.1% on the vaccine day of 9 November 2020 |
| 13 | Does machine learning beat a linear model? | Not in R-squared; after costs only the random forest keeps an edge (net Sharpe 0.88) |
| 14 | What survives multiple testing? | 15 of 104 strategies survive Holm's correction; simple mixes beat optimised ones |
| 15 | Can it all be rerun? | ukf reproduce, a dashboard, this paper and 77 validation checks |

## References {-}

Abadie, A., Diamond, A. and Hainmueller, J. (2010). Synthetic control methods for comparative case studies. *Journal of the American Statistical Association* 105(490).

Abdi, F. and Ranaldo, A. (2017). A simple estimation of bid-ask spreads from daily close, high, and low prices. *Review of Financial Studies* 30(12), 4437-4480.

Andrews, D. W. K. (1993). Tests for parameter instability and structural change with unknown change point. *Econometrica* 61(4), 821-856.

Arnott, R. D., Harvey, C. R., Kalesnik, V. and Linnainmaa, J. T. (2021). Reports of value's death may be greatly exaggerated. *Financial Analysts Journal* 77(1), 44-67.

Asness, C. S. and Frazzini, A. (2013). The devil in HML's details. *Journal of Portfolio Management* 39(4), 49-68.

Asness, C. S., Frazzini, A. and Pedersen, L. H. (2019). Quality minus junk. *Review of Accounting Studies* 24(1), 34-112.

Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance* 68(3), 929-985.

Asquith, P., Pathak, P. and Ritter, J. (2005). Short interest, institutional ownership, and stock returns. *Journal of Financial Economics* 78(2).

Bailey, D. and Lopez de Prado, M. (2014). The deflated Sharpe ratio. *Journal of Portfolio Management* 40(5).

Bailey, D., Borwein, J., Lopez de Prado, M. and Zhu, Q. (2017). The probability of backtest overfitting. *Journal of Computational Finance* 20(4).

Barroso, P. and Santa-Clara, P. (2015). Momentum has its moments. *Journal of Financial Economics* 116, 111-120.

Basu, S. (1977). Investment performance of common stocks in relation to their price-earnings ratios. *Journal of Finance* 32(3), 663-682.

Bertrand, M., Duflo, E. and Mullainathan, S. (2004). How much should we trust differences-in-differences estimates? *Quarterly Journal of Economics* 119(1).

Blitz, D., Huij, J. and Martens, M. (2011). Residual momentum. *Journal of Empirical Finance* 18(3), 506-521.

Boehmer, E., Jones, C. and Zhang, X. (2008). Which shorts are informed? *Journal of Finance* 63(2).

Bond, S., Hawkins, M. and Klemm, A. (2005). Stamp duty on shares and its effect on share prices. *FinanzArchiv* 61(3).

Capelle-Blancard, G. and Havrylchyk, O. (2016). The impact of the French securities transaction tax on market liquidity and volatility. *International Review of Financial Analysis* 47.

Carhart, M. M. (1997). On persistence in mutual fund performance. *Journal of Finance* 52(1), 57-82.

Chordia, T. and Shivakumar, L. (2002). Momentum, business cycle, and time-varying expected returns. *Journal of Finance* 57(2), 985-1019.

Colliard, J.-E. and Hoffmann, P. (2017). Financial transaction taxes, market composition, and liquidity. *Journal of Finance* 72(6).

Cooper, M. J., Gutierrez, R. C. and Hameed, A. (2004). Market states and momentum. *Journal of Finance* 59(3), 1345-1365.

Corwin, S. and Schultz, P. (2012). A simple way to estimate bid-ask spreads from daily high and low prices. *Journal of Finance* 67(2).

Daniel, K. and Moskowitz, T. J. (2016). Momentum crashes. *Journal of Financial Economics* 122(2), 221-247.

Daniel, K. and Titman, S. (1997). Evidence on the characteristics of cross-sectional variation in stock returns. *Journal of Finance* 52, 1-33.

De Bondt, W. F. M. and Thaler, R. (1985). Does the stock market overreact? *Journal of Finance* 40(3), 793-805.

Dechow, P., Hutton, A., Meulbroek, L. and Sloan, R. (2001). Short-sellers, fundamental analysis, and stock returns. *Journal of Financial Economics* 61(1).

DeMiguel, V., Garlappi, L. and Uppal, R. (2009). Optimal versus naive diversification. *Review of Financial Studies* 22(5).

Diamond, D. and Verrecchia, R. (1987). Constraints on short-selling and asset price adjustment to private information. *Journal of Financial Economics* 18(2).

Diebold, F. X. and Mariano, R. S. (1995). Comparing predictive accuracy. *Journal of Business and Economic Statistics* 13(3), 253-263.

Dimson, E., Nagel, S. and Quigley, G. (2003). Capturing the value premium in the United Kingdom. *Financial Analysts Journal* 59(6), 35-45.

Ehsani, S. and Linnainmaa, J. T. (2022). Factor momentum and the momentum factor. *Journal of Finance* 77(3), 1877-1919.

Engelberg, J., Reed, A. and Ringgenberg, M. (2018). Short-selling risk. *Journal of Finance* 73(2).

Fama, E. F. and French, K. R. (1992). The cross-section of expected stock returns. *Journal of Finance* 47(2), 427-465.

Fama, E. F. and French, K. R. (1993). Common risk factors in the returns on stocks and bonds. *Journal of Financial Economics* 33(1), 3-56.

Fama, E. F. and French, K. R. (2021). The value premium. *Review of Asset Pricing Studies* 11(1), 105-121.

Fama, E. F. and MacBeth, J. D. (1973). Risk, return, and equilibrium: empirical tests. *Journal of Political Economy* 81(3), 607-636.

Frazzini, A., Israel, R. and Moskowitz, T. (2018). Trading costs. Working paper, AQR.

Fung, W. and Hsieh, D. A. (2001). The risk in hedge fund strategies: theory and evidence from trend followers. *Review of Financial Studies* 14(2), 313-341.

George, T. J. and Hwang, C.-Y. (2004). The 52-week high and momentum investing. *Journal of Finance* 59(5), 2145-2176.

Gibbons, M., Ross, S. and Shanken, J. (1989). A test of the efficiency of a given portfolio. *Econometrica* 57, 1121-1152.

Graham, B. and Dodd, D. (1934). *Security Analysis*. McGraw-Hill.

Gregory, A., Tharyan, R. and Christidis, A. (2013). Constructing and testing alternative versions of the Fama-French and Carhart models in the UK. *Journal of Business Finance and Accounting* 40(1-2), 172-214.

Gu, S., Kelly, B. and Xiu, D. (2020). Empirical asset pricing via machine learning. *Review of Financial Studies* 33(5), 2223-2273.

Hansen, P. (2005). A test for superior predictive ability. *Journal of Business and Economic Statistics* 23(4).

Harvey, C. R., Liu, Y. and Zhu, H. (2016). … and the cross-section of expected returns. *Review of Financial Studies* 29(1), 5-68.

Hill, B. (1975). A simple general approach to inference about the tail of a distribution. *Annals of Statistics* 3, 1163-1174.

Hong, H., Lim, T. and Stein, J. C. (2000). Bad news travels slowly: size, analyst coverage, and the profitability of momentum strategies. *Journal of Finance* 55(1), 265-295.

Hou, K. (2007). Industry information diffusion and the lead-lag effect in stock returns. *Review of Financial Studies* 20(4), 1113-1138.

Israel, R. and Moskowitz, T. J. (2013). The role of shorting, firm size, and time on market anomalies. *Journal of Financial Economics* 108(2), 275-301.

Jank, S., Roling, C. and Smajlbegovic, E. (2021). Flying under the radar: the real effects of short-selling disclosure rules. *Journal of Financial Economics* 139(1).

Jegadeesh, N. (1990). Evidence of predictable behavior of security returns. *Journal of Finance* 45(3), 881-898.

Jegadeesh, N. and Titman, S. (1993). Returns to buying winners and selling losers: implications for stock market efficiency. *Journal of Finance* 48(1), 65-91.

Jones, C., Reed, A. and Waller, W. (2016). Revealing shorts: an examination of large short position disclosures. *Review of Financial Studies* 29(12).

Kolari, J. and Pynnönen, S. (2010). Event study testing with cross-sectional correlation of abnormal returns. *Review of Financial Studies* 23(11).

Korajczyk, R. and Sadka, R. (2004). Are momentum profits robust to trading costs? *Journal of Finance* 59(3).

Ledoit, O. and Wolf, M. (2004). A well-conditioned estimator for large-dimensional covariance matrices. *Journal of Multivariate Analysis* 88(2).

Lehmann, B. N. (1990). Fads, martingales, and market efficiency. *Quarterly Journal of Economics* 105(1), 1-28.

Lesmond, D., Schill, M. and Zhou, C. (2004). The illusory nature of momentum profits. *Journal of Financial Economics* 71(2).

Lev, B. and Srivastava, A. (2022). Explaining the recent failure of value investing. *Critical Finance Review* 11(2), 333-360.

Liu, W., Strong, N. and Xu, X. (1999). The profitability of momentum investing. *Journal of Business Finance and Accounting* 26(9-10), 1043-1091.

Lo, A. W. (2002). The statistics of Sharpe ratios. *Financial Analysts Journal* 58(4), 36-52.

Lopez de Prado, M. (2018). *Advances in Financial Machine Learning*. Wiley.

Matheson, T. (2011). Taxing financial transactions: issues and evidence. IMF Working Paper 11/54.

McLean, R. D. and Pontiff, J. (2016). Does academic research destroy stock return predictability? *Journal of Finance* 71, 5-32.

McNeil, A., Frey, R. and Embrechts, P. (2015). *Quantitative Risk Management*, revised edition. Princeton University Press.

Moskowitz, T. J. and Grinblatt, M. (1999). Do industries explain momentum? *Journal of Finance* 54(4), 1249-1290.

Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228-250.

Newey, W. K. and West, K. D. (1987). A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix. *Econometrica* 55(3), 703-708.

Newey, W. K. and West, K. D. (1994). Automatic lag selection in covariance matrix estimation. *Review of Economic Studies* 61(4), 631-653.

Novy-Marx, R. (2012). Is momentum really momentum? *Journal of Financial Economics* 103(3), 429-453.

Novy-Marx, R. and Velikov, M. (2016). A taxonomy of anomalies and their trading costs. *Review of Financial Studies* 29(1).

Politis, D. N. and Romano, J. P. (1994). The stationary bootstrap. *Journal of the American Statistical Association* 89(428), 1303-1313.

Reinganum, M. R. and Shapiro, A. C. (1987). Taxes and stock return seasonality: evidence from the London Stock Exchange. *Journal of Business* 60(2), 281-295.

Rouwenhorst, K. G. (1998). International momentum strategies. *Journal of Finance* 53(1), 267-284.

Shanken, J. (1992). On the estimation of beta-pricing models. *Review of Financial Studies* 5, 1-33.

Umlauf, S. (1993). Transaction taxes and the behavior of the Swedish stock market. *Journal of Financial Economics* 33(2).

White, H. (2000). A reality check for data snooping. *Econometrica* 68(5).

**Data.** AQR Capital Management, LLC, data library: Value and Momentum Everywhere, and Quality Minus Junk: Factors, Monthly. Exeter Xfi Centre for Finance and Investment, UK Fama-French and Carhart factors (academic use). Federal Reserve Bank of St. Louis, FRED. Financial Conduct Authority, short positions register. London Stock Exchange, list of all companies (archived copies). Yahoo Finance.
