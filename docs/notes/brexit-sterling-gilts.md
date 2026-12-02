# Brexit, sterling and the gilt crisis: what large UK shocks do to value and momentum

*Day 12 of 15 · uk-value-momentum v0.12.0, wording corrected in v0.12.1*

## Summary

Three shocks stand out in the last decade of UK markets: the Brexit vote of June 2016, the pandemic
(the crash of March 2020 and the vaccine news of November 2020), and the gilt crisis of autumn 2022.
This note asks what each did to value and momentum, whether the moves could have been read from
exposures estimated beforehand, and how far an event study can be trusted to answer.

**Data.** Daily returns of today's FTSE 350 operating companies (213 with a return on Brexit day, 250
in 2022), FTSE indices and gilt funds from Yahoo, and sterling from the Federal Reserve. The five
event days were chosen from the public record, not searched for. They were not chosen blind:
index, gilt and sterling returns on seven candidate dates were printed in a data check before the
list was fixed, though no factor result had been computed. Betas, portfolios and market models use
only data from before each event.

**Findings:**

1. **The two UK shocks differ in kind.** On 24 June 2016 the FTSE 250 fell 7.2% and the FTSE 100
   3.1%, sterling fell 7.8% and long gilts rose 5.1%. On 23 September 2022 both indices fell 2.0%,
   sterling fell 3.1% and long gilts fell 4.0%. Gilts offset the fall in shares in 2016 and added to
   it in 2022.
2. **Momentum was on the right side of Brexit.** Its market-model abnormal return was +1.6% on the
   day (empirical p = 0.08) and +7.5% over five days (p = 0.01). The plan for this day assumed the
   opposite.
3. **Momentum's disaster was good news.** On the vaccine announcement of 9 November 2020 it lost
   19.1% in a day and 39.8% over 20 days. Past winners fell 3.4% on the day and past losers rose
   16.8%.
4. **The mini-budget barely touched the factors.** None of the four factors has a one-day p-value
   below 0.05.
5. **Cheap shares beat dear ones after Brexit,** by 8.2% abnormal on the day and 13.1% over 20 days.
   The dear fifth held 19 consumer discretionary companies and fell 11.5%. The cheap fifth fell 4.1%.
6. **Sterling betas from before the vote did not rank Brexit-day returns.** The correlation is
   −0.00 over 208 companies. Betas from the year after the vote correlate −0.35 with the
   same returns, with a slope of −0.080 against sterling's −0.078.
7. **Precious-metal miners are one reason.** Basic materials had a pre-vote sterling beta of +0.76,
   which predicted a large loss. They returned +0.5%: the three gold and silver miners gained 6-18%.
   Without basic materials the correlation is −0.13 before the vote and −0.62 in hindsight.
8. **On the average day about half of a driver's move reaches shares through their betas:** 47% for
   sterling and 46% for gilts, over 3,247 days. On Brexit day it was −4% for sterling.
9. **The gilt crisis stayed mostly in gilts.** In four sessions long gilts lost 20% and index-linked
   gilts 25%, the FTSE 250 8% and the FTSE 100 3%. Over the episode, shares' daily response to gilts
   was no tighter than usual (correlation +0.33, against +0.34 on all days).
10. **Nine of 20 one-day factor moves are outside 95% of ordinary days,** and seven of 20 over twenty
    days. With 20 cells, one would be expected by chance.
11. **The window decides the story.** Momentum's abnormal return changes sign between a 1-day and a
    60-day window in three of the five events.
12. **The usual cross-sectional test is wrong here.** With one event day shared by 15 companies of one
    industry, it rejects a true null 24% of the time at the 5% level. The portfolio test rejects 6%.

**The answer.**

- **Value and momentum.** Each shock hit them differently, and the largest factor move of the decade
  came on good news.
- **Predictability.** Exposures estimated beforehand would not have ranked the winners and losers of
  Brexit day. They line up only in hindsight.
- **Inference.** Each event is one observation. An event study shows how unusual a day was; it
  cannot say what the next shock will do.

## 1. Events and data

| Event | Day 0 | News |
|---|---|---|
| Brexit vote | 24 June 2016 | Result known overnight after the vote of 23 June |
| Covid crash | 9 March 2020 | Pandemic spread and the collapse of the oil price |
| Vaccine news | 9 November 2020 | Pfizer and BioNTech's trial results |
| Mini-budget | 23 September 2022 | The government's unfunded tax cuts |
| Bank rescue | 28 September 2022 | Bank of England buys long gilts to stop forced sales by pension funds |

*Table 1. Event days: the first London session that could trade on the news.*

The mini-budget and the rescue are three sessions apart, so their longer windows overlap. They are
reported separately but are not two independent pieces of evidence.

| Event | FTSE 100 | FTSE 250 | All gilts | Long gilts | Index-linked | Sterling (USD) |
|---|---|---|---|---|---|---|
| Brexit vote | −3.2% | −7.2% | +2.8% | +5.1% | +5.1% | −7.8% |
| Covid crash | −7.7% | −6.4% | +1.4% | +3.2% | 0.0% | +0.7% |
| Vaccine news | +4.7% | +5.2% | −1.3% | −2.4% | −1.7% | −0.2% |
| Mini-budget | −2.0% | −2.0% | −2.7% | −4.0% | −4.2% | −3.1% |
| Bank rescue | +0.3% | +0.1% | +7.2% | +17.1% | +15.3% | +0.7% |

*Table 2. Returns on the event days. The Brexit-day index moves match the reported −3.15% and −7.2%.*

- **Sterling.** The Federal Reserve's noon New York rate is taken half an hour after London's close,
  so it is close to simultaneous with share prices. Days on which either market was shut are merged
  into the next common day for every series.
- **Companies.** The sample is today's FTSE 350 without investment trusts. It is a survivor sample:
  companies that failed after one of these shocks are missing (ADR 0022).
- **No revenue data.** The share of revenue earned abroad is not freely available. A company's
  sterling beta stands in for it, with the results of section 4.
- **No book values.** "Cheap minus dear" is long-term reversal (ADR 0015).

## 2. Methods

**Factors.** Four daily long/short portfolios, equal-weighted, from quintiles formed at the previous
month end:

| Factor | Long | Short |
|---|---|---|
| Momentum | highest 12-1 return | lowest |
| Cheap minus dear | lowest 60-13 return | highest |
| Less traded minus more traded | lowest 12-month value traded | highest |
| Sterling | highest sterling beta | lowest |

*Table 3. The factors.*

**Betas.** Each company's returns are regressed on the All-Share, sterling and the all-gilts fund over
the 250 common days to the month end before, with at least 200 observations.

**Abnormal returns.** A market model is fitted over the 240 days that end just before day −10.
Abnormal returns are summed over event days 0 to k−1. The model's intercept is carried through
the window, so for a factor with a strong run before the event the 20- and 60-day figures include a
drift term.

**Inference.** The z-score divides the sum by the estimation-window standard deviation times √k. The
p-value is empirical: the share of windows of the same length, every fifth day and more than 60 days
from all five events, with an abnormal return at least as large in absolute value. There are 491 to
503 such windows, so the smallest possible p-value is 0.002.

**Daily slopes.** Each day, returns are regressed across companies on last month end's three betas.
With exact betas the slope on the sterling beta would equal sterling's return that day.

**Attribution.** A factor's event-day return is split exactly into its pre-event betas times the
day's three driver returns, and the rest.

| Check | Result |
|---|---|
| Market-model abnormal returns against statsmodels | 6.9e-18 |
| Three-factor betas against statsmodels, 10% of days missing | 2.0e-15 |
| Attribution adds up to the factor's return | 5.2e-18 |
| Size of the tests under a planted shared shock (1,000 draws) | portfolio 6.2%, cross-section 43.1% |
| Brexit-day index returns as reported | within 0.015 points |

*Table 4. Validation checks (5 new, 61 in all, all pass).*

## 3. The shocks

![Two shocks](../images/bx-two-days.png)

**2016.** The FTSE 100 was above its pre-vote level within a week, helped by the fall in sterling
that raises the value of its foreign earnings. The FTSE 250 needed over a month. Sterling did not
recover.

**2022.** Both indices and gilts fell together and recovered together after the Bank's purchases and
the change of chancellor.

![Industries](../images/bx-sectors.png)

| Industry | Brexit | Covid crash | Vaccine | Mini-budget | Rescue |
|---|---|---|---|---|---|
| Real Estate | −13.2% | −4.8% | +9.4% | −3.7% | +3.5% |
| Consumer Discretionary | −9.9% | −5.6% | +8.9% | −2.4% | +0.1% |
| Financials | −8.0% | −7.4% | +5.4% | −1.8% | −1.5% |
| Technology | −7.2% | −6.1% | −0.4% | −2.5% | +0.3% |
| Industrials | −6.0% | −6.3% | +6.6% | −1.6% | +0.0% |
| Telecommunications | −4.5% | −5.8% | +3.0% | −0.1% | −1.4% |
| Consumer Staples | −3.6% | −4.8% | +6.1% | −2.2% | −1.0% |
| Utilities | −3.3% | −6.6% | +2.3% | −1.4% | +2.1% |
| Energy | −1.7% | −17.4% | +7.0% | −5.5% | +0.4% |
| Health Care | −1.6% | −5.1% | +1.0% | −0.3% | +1.4% |
| Basic Materials | +0.5% | −6.0% | −1.8% | −3.4% | +1.4% |

*Table 5. Equal-weighted industry returns on the event days (five or more companies).*

The industry pattern of Brexit day correlates −0.65 with that of the vaccine news. The companies the
vote hurt (property, retail, travel) are those that re-opening helped. Its correlation with the
mini-budget is +0.04: the second political shock was not a repeat of the first.

## 4. Could the exposures have been known?

![Brexit across companies](../images/bx-cross-section.png)

| | Beta before the vote | Beta in the year after (hindsight) |
|---|---|---|
| Correlation with the Brexit-day return | −0.00 | −0.35 |
| Slope (sterling moved −0.078) | −0.000 | −0.080 |
| Correlation without basic materials | −0.13 | −0.62 |

*Table 6. Sterling betas and Brexit-day returns, 208 companies. The two betas correlate +0.53 across
companies.*

A company that earns in pounds should have a higher sterling beta than one that earns in dollars, and
should have fallen more. Estimated in the year before the vote, the betas do not show this. Estimated
in the year after, they do, and the slope matches sterling's fall almost exactly.

Two points follow.

- **Beta is not a fixed exposure.** Before the vote, sterling's beta was high for basic materials
  (+0.76) and energy (+0.55), where it is likely to reflect commodity prices and risk appetite, and
  close to zero for retailers and property. After it, the domestic industries' betas rose: real
  estate from +0.10 to +0.24, consumer discretionary from +0.01 to +0.20.
- **The hindsight column is not a forecast.** It uses a year of data after the event. It shows that
  the channel existed, not that an investor could have used it.
- **These comparisons were exploratory.** The planned test was the first column. The hindsight
  betas, the split without basic materials and the other beta specifications tried were all run
  after that test came out null. They should be read as a search for an explanation, not as
  confirmation of one.

![Rolling betas](../images/bx-rolling-beta.png)

The FTSE 250's sterling beta relative to the FTSE 100 tells the same story: 0.14 on the eve of the
vote, 0.30 on average in 2017-19. Each event day and the day after are left out of these regressions.
With them in, the beta jumps on Brexit day and falls back exactly a year later, which is one
observation entering and leaving the window.

![Betas every day](../images/bx-slopes.png)

| Driver | Days | Correlation of slope and driver | Pass-through |
|---|---|---|---|
| Sterling | 3,247 | 0.33 | 47% |
| Gilts | 3,247 | 0.34 | 46% |

*Table 7. Daily cross-sectional slopes against the driver's own return. Pass-through is the OLS
coefficient of the slope on the driver.*

On ordinary days the betas work, with the attenuation that estimation error brings. Brexit day lies
far off the line: a 7.8% fall in sterling came with a slope of +0.3%. The day's news was about the
UK economy as well as the currency, and estimated betas did not separate the two.

## 5. Factors through the shocks

![Factor paths](../images/bx-factor-paths.png)

| Factor | Event | 1 day | 5 days | 20 days | 60 days | p (1 day) | p (20 days) |
|---|---|---|---|---|---|---|---|
| Momentum | Brexit vote | +1.6% | +7.5% | +9.8% | +11.0% | 0.083 | 0.028 |
| | Covid crash | +1.6% | +0.5% | +3.6% | +1.6% | 0.083 | 0.369 |
| | Vaccine news | −19.1% | −30.0% | −39.8% | −39.8% | 0.002 | 0.002 |
| | Mini-budget | +0.6% | +4.4% | +2.9% | −3.7% | 0.459 | 0.433 |
| | Bank rescue | +0.3% | +0.3% | −3.6% | −5.9% | 0.644 | 0.365 |
| Cheap minus dear | Brexit vote | +8.2% | +12.1% | +13.1% | +9.3% | 0.002 | 0.004 |
| | Covid crash | −2.0% | −4.0% | −6.9% | −2.2% | 0.016 | 0.073 |
| | Vaccine news | +5.0% | +12.3% | +20.2% | +19.2% | 0.002 | 0.002 |
| | Mini-budget | −1.2% | −2.0% | −5.1% | −7.9% | 0.073 | 0.133 |
| | Bank rescue | −0.5% | −1.5% | −5.4% | −5.3% | 0.409 | 0.117 |
| Less traded minus more | Brexit vote | +0.2% | +0.1% | +3.0% | +7.2% | 0.652 | 0.242 |
| | Covid crash | −2.9% | −10.9% | −11.3% | +0.4% | 0.002 | 0.002 |
| | Vaccine news | −2.2% | −0.5% | −1.0% | +0.2% | 0.004 | 0.694 |
| Sterling | Brexit vote | −2.5% | −4.2% | −6.3% | +1.2% | 0.010 | 0.074 |
| | Covid crash | +1.8% | −0.2% | −19.2% | −2.5% | 0.034 | 0.002 |
| | Vaccine news | +5.4% | +6.9% | +8.5% | +7.2% | 0.002 | 0.014 |

*Table 8. Market-model abnormal returns. The size and sterling factors' 2022 rows, all with p above
0.12 at 1 and 20 days, are omitted.*

![The shocks compared](../images/bx-comparison.png)

- **Brexit** helped both factors, for different reasons. The dear fifth held 19 consumer discretionary
  companies and the cheap fifth one. Momentum's winners held more of them than its losers (12 against
  5), but its losers held more financials (9 against 4) and fell 7.4% against the winners' 4.2%.
- **The vaccine news** is the momentum crash of Day 7 in a single day: after a bear market the losers
  were the shares with most to gain from recovery, and they rebounded together. Cheap minus dear
  gained 20.2% in 20 days from the same rebound.
- **2022** moved the indices and gilts far more than the factors.

The windows matter:

![Window sensitivity](../images/bx-windows.png)

## 6. Which side momentum was on

![Which side momentum was on](../images/bx-wrong-side.png)

| Event | Momentum | Market | Sterling | Gilts | Rest |
|---|---|---|---|---|---|
| Brexit vote | +3.2% | +1.8% | +2.3% | +0.4% | −1.3% |
| Covid crash | +3.4% | +1.0% | +0.1% | +0.5% | +1.9% |
| Vaccine news | −20.2% | −3.0% | +0.1% | −0.0% | −17.3% |
| Mini-budget | +0.8% | +0.9% | +0.4% | +0.5% | −1.0% |
| Bank rescue | +0.3% | −0.1% | −0.1% | −1.4% | +1.9% |

*Table 9. Momentum's raw event-day return, split by pre-event betas.*

Before the vote, winners had a sterling beta 0.30 below losers', and a fall in sterling should have
helped them. The split credits sterling with +2.3% of momentum's +3.2%. That figure is accounting:
section 4 shows that the same betas did not rank returns across companies on the day.

For the vaccine news the three drivers explain almost nothing. The loss sits in the rest, which is
what a common recovery factor, absent from this model, would look like.

![Who stayed a winner](../images/bx-composition.png)

| Event | Winners kept after 6 months | Losers kept after 6 months |
|---|---|---|
| Median month | 43% | 47% |
| Brexit vote | 35% | 25% |
| Covid crash | 52% | 39% |
| Vaccine news | 31% | 18% |
| Mini-budget | 40% | 60% |

*Table 10. Share of momentum's quintiles at the month end before the event still in the quintile.*

Losers turn over more than winners. Six months after the vaccine news, 18% of the old losers were
still losers; after twelve months, 2%. Few months in the sample show less (3% and 1%).

## 7. How event tests behave

![How event tests behave](../images/bx-event-tests.png)

| Planted return | Random: cross-section | Random: portfolio | Industry: cross-section | Industry: portfolio |
|---|---|---|---|---|
| 0.0% | 18% | 6% | 24% | 6% |
| 0.5% | 49% | 20% | 35% | 11% |
| 1.0% | 85% | 62% | 58% | 26% |
| 2.0% | 99% | 96% | 86% | 68% |

*Table 11. Rejection rates at the 5% level, 1,000 draws of real companies and days: 40 random companies,
and up to 15 companies of one industry, sharing one event day.*

Brown and Warner (1985) planted abnormal returns on random dates to see how event-study tests behave.
Repeating it on UK data shows why this note does not use the cross-section for inference. Companies
that share an event day share its industry and macro shocks. Treating their abnormal returns as
independent rejects a true null four to five times too often. Dating each company's event
separately restores the size (6%), but a referendum has only one date.

The portfolio test has the right size and less power: for a group of one industry it finds a true 1%
effect 26% of the time. Market-wide shocks on a single day are hard to test, and most of the events
in Table 8 clear the bar only because they were very large.

## 8. Limits

- **Five events.** They were picked because they were large. A p-value against ordinary days
  confirms that they were unusual and says nothing about the average effect of a political shock.
- **Survivors.** Companies that failed after the pandemic, for example, are not in the sample, so
  the losers' rebound of November 2020 is likely to be overstated.
- **Multiple tests.** Table 8 comes from 20 factor-event cells and six window lengths, with no
  adjustment for the number of tests.
- **Sterling beta as foreign earnings.** Revenue data would be better. The result that pre-vote
  betas fail is a result about betas, not about foreign revenue.
- **Gilt funds, not gilts.** Fund prices on 28 September 2022 include the market's discount or premium
  at the London close.
- **Placebos leave out 60 days around each event,** which removes the most volatile months. The
  empirical p-values compare with calmer days than a strict unconditional test would.

## References

- Barroso, P. and Santa-Clara, P. (2015). Momentum has its moments. *Journal of Financial
  Economics* 116(1).
- Brown, S. and Warner, J. (1985). Using daily stock returns: the case of event studies. *Journal of
  Financial Economics* 14(1).
- Campbell, J., Lo, A. and MacKinlay, A. C. (1997). *The Econometrics of Financial Markets*, chapter
  4. Princeton University Press.
- Daniel, K. and Moskowitz, T. (2016). Momentum crashes. *Journal of Financial Economics* 122(2).
- Davies, R. and Studnicka, Z. (2018). The heterogeneous impact of Brexit: early indications from the
  FTSE. *European Economic Review* 110.
- Fama, E. and MacBeth, J. (1973). Risk, return, and equilibrium: empirical tests. *Journal of
  Political Economy* 81(3).
- Kolari, J. and Pynnönen, S. (2010). Event study testing with cross-sectional correlation of abnormal
  returns. *Review of Financial Studies* 23(11).
- MacKinlay, A. C. (1997). Event studies in economics and finance. *Journal of Economic Literature*
  35(1).
- Bank of England (2022). *Financial Stability Report*, December 2022.
- Ramiah, V., Pham, H. and Moosa, I. (2017). The sectoral effects of Brexit on the British economy:
  early evidence from the reaction of the stock market. *Applied Economics* 49(26).
