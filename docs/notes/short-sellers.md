# Short sellers: whom they short in the UK, and whether it pays

*Day 11 of 15 · uk-value-momentum v0.11.0, corrected in v0.12.1*

> **Correction (v0.12.1).** The first version said that every unmatched company had been checked
> by hand and was not in the FCA's file under any spelling. That was not true: the search had
> been partial, and its output was cut short.
>
> - **What a full search found.** WH Smith is in the file as "WH SMITH PLC", with 616 disclosures
>   from 2012 to 2026. Eurowag is there once, as "W.A.G Payment Solutions".
> - **What the error did.** Both had been counted as never shorted. WH Smith is in fact the third
>   most shorted company in the sample (3.35% of its shares on average, 127 months).
> - **What changed.** Two aliases now match them. Every number below is recomputed, and most moved
>   by a few hundredths.
> - **One finding changed.** Beside momentum, reversal and size, short interest's Fama-MacBeth
>   slope to 2019 is now significant (t = 2.3, from 1.7).
>
> The rules on reporting thresholds are also corrected (section 1).

## Summary

Momentum's short leg and value's long leg are the same kind of stock: a company whose price has
fallen. Short sellers are the investors who take the other side of value and the same side as
momentum's losers. If they are informed, the stocks they short should keep falling. Momentum's
short leg would then be the part of the premium that informed money already trades. Value's long
leg would hold the traps that short sellers have spotted.

The UK is a good place to look, because since November 2012 every net short position of 0.5% of a
company's shares or more has been published by name. The FCA's file holds 108,850 disclosures by
602 holders in 921 shares, up to 9 July 2026, when individual disclosures ended.

**Sample.** This note matches the disclosures to today's FTSE 350 operating companies and adds
Yahoo prices. It asks:

- whom short sellers short: by momentum, value, size and industry;
- whether short interest predicts returns, in portfolios, in Fama-MacBeth regressions and against a
  placebo;
- what a disclosure itself tells the market, in daily event studies;
- whether shorted losers are different from unshorted ones;
- how concentrated the short-selling industry is.

Findings:

1. **Short sellers short past losers.** In the bottom momentum decile, 54% of companies have a
   public short and mean public short interest is 1.43% of shares. In the top decile it is 25% and
   0.42%. Short interest falls almost monotonically across the ten deciles.
2. **They short cheap shares, not glamour.** By long-term reversal (the value stand-in of ADR
   0015), 45% of the cheapest decile is shorted and 33% of the dearest. Mean short interest in the
   cheapest decile is 1.12%, nearly twice the dearest's 0.59%. UK short sellers bet that cheap
   shares are value traps.
3. **Shorts sit in the middle of the size range.**
   - Only 7% of the least traded and 13% of the most traded companies have a public short, against
     43% in the middle decile. For the largest companies, 0.5% of the shares is too large a
     position to reach.
   - By industry, consumer staples carry the most (1.07% of shares on average) and energy the least
     (0.25%).
   - Ocado (6.2% on average over 159 months) and Sainsbury's (5.9%) are the most shorted companies.
4. **Shorted companies earn less.** Equal-weighted, companies with a public short lag the unshorted
   by 3.1% a year (t = −1.7). Their alpha on the equal-weighted market is −5.0% a year (t = −3.0).
5. **The relation is not monotone.**

   | Public short interest | Return against no short (a year) | t |
   |---|---|---|
   | 0.5-2% | −3.1% | −1.8 |
   | 2-5% | −7.4% | −2.4 |
   | over 5% | +10.6% | +1.7 |

   The companies most heavily shorted beat the unshorted, though not significantly. This is the
   signature of crowded shorts and squeezes.
6. **A linear slope misses it.** In Fama-MacBeth regressions short interest has no predictive power
   on its own (t = −0.3) or beside momentum, reversal and size (t = 0.3) over the full sample.
   Beside them its slope is positive to 2019 (t = 2.3) and negative from 2020 (t = −1.1). The
   sign flips between halves, so it is not a stable signal.
7. **The portfolio spread passes a placebo.** Shuffling the shorted flags across companies within
   each month gives a spread of +0.0% ± 1.2% a year. The actual −3.1% is below 99.4% of 500
   shuffles.
8. **The spread is not stable over time.**

   | Period | Shorted minus unshorted (a year) |
   |---|---|
   | 2012-2016 | −2.8% |
   | 2017-2019 | +1.5% |
   | 2020-2022 | −7.0% |
   | 2023-2026 | −4.1% |

   Each period's interval spans zero.
9. **A new short position follows a fall and precedes a drift.** Over 7,359 openings:
   - In the nine days before the position date, the company falls 1.2% against the equal-weighted
     market.
   - It loses another 0.38% on the position date.
   - It drifts a further 0.7% in the 60 days after the FCA publishes the position (day 1).
   
   The drift is about a twentieth of a typical company's two-month volatility, but across thousands
   of events it is many standard errors from zero.
10. **Closing a position is good news for a day.** The company gains 0.25% on the day a position
    falls below 0.5%. By day 60 it has drifted to −0.39%.
11. **The first short seller in and one joining a crowd are followed by similar drifts:** −0.6% and
    −0.7% after publication. Openings of 1% or more (107 events) have very wide intervals.
12. **Shorted losers do worse than unshorted losers, but not reliably.**
    - Within momentum's loser decile, shorted companies earn 9.6% a year and unshorted ones 14.9%:
      a gap of −4.5% (t = −0.7).
    - Shorted winners lag unshorted winners by 8.2% (t = −1.3).
    - In a survivor sample every loser looks good: the losers that are still in the FTSE 350
      recovered.
13. **The industry is concentrated.** The ten largest holders carry 59% of disclosed short interest
    on average (47-81% by month). Marshall Wace has disclosed positions in 160 of the 232 matched
    companies.
14. **Public shorting has cycles, and rose sharply before the regime changed.**
    - The share of companies with a public short peaked at 37% in February 2019 and fell to 20% in
      July 2021.
    - It reached 51% by June 2026. Open positions rose from 221 a month in 2025 to 409 in June 2026.
    - Disclosures doubled from about 700 a month in 2025 to about 1,500 a month from March 2026.

**The answer.**

- **Whom they short.** UK short sellers concentrate on momentum's losers and on cheap shares. They
  sit on the same side as momentum and the opposite side to value.
- **Whether it pays.** Their positions predict lower returns at moderate size, and the news in a
  new position reaches prices slowly over two months. The heaviest shorts do not pay.
- **What it means for the two factors.** Part of momentum's short leg is a trade that informed
  investors already make, and part of value's long leg is the traps they bet on.
- **How sure the result is.** The evidence is a few percentage points a year in a survivor sample,
  with t-statistics near 2 and signs that change with the period.

## 1. The data

**The rules.** Under the Short Selling Regulation (the EU's, kept in UK law after Brexit):

- **Reporting.** A holder must notify the FCA of a net short position in a UK share once it reaches
  0.2% of the issued capital, and at each 0.1% step after that. The threshold was 0.1% from spring
  2020 until 5 February 2024 (Short Selling (Notification Thresholds) Regulations 2021, reversed
  in 2023).
- **Publication.** The FCA published a position once it reached 0.5%, at every 0.1% step from there,
  and when it fell back below 0.5%. Its spreadsheet keeps the history.
- **Timing.** A position is reported by 15:30 on the next trading day. The position date (day 0)
  is the day the position was reached, and publication follows on day 1.

**The file.** The file used here is `short-positions-daily-update.xlsx`, downloaded on 30 November
2026. It has a single sheet, "Historic Disclosures 10.07.2026", and its last position date is 9
July 2026. After that date the new UK short-selling regime replaced individual disclosures with
figures by company, which this file does not contain (ADR 0021).

**Cleaning.**

| Step | Count |
|---|---|
| Rows in the file | 108,850 |
| Exact duplicate rows removed | 1 |
| Same holder, share and day with two values (larger kept) | 4 |
| Disclosures kept | 108,845 |

*Table 1. Cleaning the disclosures.*

The duplicates the press reported are rare in this vintage of the file.

- **Extreme values.** The largest positions (16-49% of the shares) are in small companies outside
  the FTSE 350, among them Asia Research and Capital Management in Premier Oil and Anavio Capital
  in Canadian Overseas Petroleum. They are real disclosures, and they are kept.
- **Stale positions.** A stale position is one that a holder opened, never closed, and then stopped
  reporting altogether. There are 46, among them positions of funds that wound down, such as Odey
  Asset Management. They are ended the day after the holder's last disclosure in any share.

**Short interest.** For each company and month end, short interest is the sum of the public
positions open that day. It is a lower bound, because positions between the reporting threshold and
0.5% are reported to the FCA but not published. A company "has a public short" if at least one holder has a position of
0.5% or more.

**Matching.** The FCA lists issuers by legal name and ISIN; the FTSE 350 list (Wikipedia) has common
names and tickers.

- **Method.** Names are normalised: upper case, "&" as AND, punctuation removed, legal forms such as
  PLC, P.L.C., "public limited company" and Group removed. Fourteen aliases cover the rest, for
  example Sainsbury's to J Sainsbury, IAG to International Consolidated Airlines and WHSmith to WH
  Smith.
- **Result.** 232 of the FTSE 350's companies are matched, with no ISIN matched twice.
- **Unmatched companies.** 27 remain. Each was searched for in the FCA's names by its distinctive
  words, with the full output read.
  - **Not found.** Thirteen companies have no name in the file under any spelling tried, among
    them BP, 3i, Rank Group, RHI Magnesita, Ithaca Energy and Airtel Africa.
  - **Funds.** Eleven are investment trusts and funds that the sector filter does not catch, such
    as Pershing Square and 3i Infrastructure.
  - **Earlier listings.** Three appear only under earlier listings with other ISINs: Shawbrook
    Group (3 disclosures, 2017), BGEO Group (2, 2013, a predecessor of Lion Finance) and Pollen
    Street Secured Lending (4, 2020). Pollen Street is probably the same company under its earlier
    name; it is left unmatched, which affects at most a week of 2020.

  The unmatched companies are counted as never publicly shorted.

**Returns.** Monthly returns are Day 2's cleaned month-end closes. Daily returns are Yahoo adjusted
closes from June 2012, and a daily move above 50% is treated as a bad tick. Both are for today's
FTSE 350, a survivor sample (ADR 0003).

## 2. Methods

**Who is shorted.** Each month, companies are sorted into deciles of:

- 12-1 momentum;
- long-term reversal (minus the 60-13 return, the value stand-in);
- the 12-month median of daily value traded.

The share of each decile with a public short and its mean short interest are averaged over the 164
month ends from November 2012 to June 2026.

**Portfolios.** At each month end, companies are put into four groups by public short interest:
none, 0.5-2%, 2-5%, and over 5%.

- **Returns.** Each group's equal-weighted return over the next month is computed.
- **Spreads.** A spread is a group's return less the unshorted group's. It has a Newey-West t and
  an alpha on the equal-weighted market of all the companies.
- **Coverage.** The over-5% group has three or more members in 121 of 163 months, and only those
  months count.

**Fama-MacBeth.** Each month, next-month returns are regressed on the cross-sectionally
standardised predictors, and the slopes are averaged with Newey-West t-statistics (Day 3's
implementation).

- **Predictors:** short interest, 12-1 momentum, long-term reversal and log value traded, all known
  at the month end before.
- **Splits:** the full sample and two halves, to 2019 and from 2020.

**Placebo.** Within each month, the shorted flags are shuffled across the companies that have a
return the next month, and the shorted-minus-unshorted spread is recomputed. 500 shuffles give the
distribution under no relation.

**Event studies.**

- **Events.**
  - An *opening* is a disclosure that takes a holder's position in a share from below 0.5% (or
    nothing) to 0.5% or more.
  - A *closing* is one that takes it below.
- **Measure.** For each event, the company's daily return less the equal-weighted return of all
  companies is cumulated from day −10 to day 60. The cumulation is set to zero at day −1, and an
  event with more than a fifth of its days missing is dropped.
- **Splits.** Openings are split by whether another holder's public position in the company was
  already open, and by whether the opening position was 1% or more.

**Momentum's legs.** Each month the bottom and top deciles by 12-1 momentum are split by whether
the company has a public short, and each part's equal-weighted next-month return is computed.

**Checks (4 new, 56 in all, all pass):**

| Check | Result |
|---|---|
| Short interest rebuilt from disclosures against a plain loop over days, on 9,498 simulated disclosures | error 1.8e-15 |
| Cleaning: two exact duplicates and one same-day conflict | counted and resolved as specified |
| Portfolio returns by group against a loop over months, groups and companies | error 6.9e-18 |
| Event study on a planted −0.1% a day for 20 days after 400 events | CAR −1.93% against −1.95% expected |

*Table 2. Validation checks.*

## 3. Who is shorted

![Short interest over time](../images/sh-over-time.png)

| Year | Share with a public short | Mean short interest (% of shares) | Positions open |
|---|---|---|---|
| 2013 | 19% | 0.40 | 96 |
| 2015 | 24% | 0.53 | 137 |
| 2017 | 29% | 0.72 | 188 |
| 2019 | 34% | 0.78 | 205 |
| 2020 | 27% | 0.52 | 144 |
| 2021 | 22% | 0.28 | 92 |
| 2022 | 27% | 0.44 | 135 |
| 2024 | 29% | 0.44 | 136 |
| 2025 | 39% | 0.66 | 214 |
| 2026 (to June) | 49% | 1.18 | 364 |

*Table 3. Public short interest in the FTSE 350 operating companies, yearly averages of month ends.*

**The cycle.**

- **2013-2019.** Public shorting grew steadily.
- **2020-2021.** It fell by half through the pandemic and the 2021 retail rally.
- **2022.** It recovered with the mini-budget year.
- **2025-2026.** It climbed to a record in the last eighteen months of individual disclosure.

**The 2026 surge.** It is in the file: disclosures rose from about 700 a month in 2025 to about
1,500 from March 2026. The data do not say why. A change in holders' behaviour ahead of the new
regime is one possibility; this note does not test it.

![Who is shorted](../images/sh-by-signal.png)

| Decile | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Momentum: share shorted | 54% | 43% | 36% | 32% | 29% | 28% | 25% | 25% | 24% | 25% |
| Momentum: mean SI (%) | 1.43 | 0.99 | 0.75 | 0.59 | 0.50 | 0.50 | 0.39 | 0.43 | 0.40 | 0.42 |
| Reversal: share shorted | 33% | 29% | 28% | 27% | 27% | 28% | 31% | 35% | 41% | 45% |
| Reversal: mean SI (%) | 0.59 | 0.48 | 0.42 | 0.44 | 0.46 | 0.54 | 0.54 | 0.72 | 1.06 | 1.12 |

*Table 4. Short interest by decile. Momentum decile 1 holds past losers; reversal decile 10 holds
the cheapest companies (the largest five-year losers).*

**Momentum.** Short sellers lean heavily on momentum's losers, and the slope is steepest in the
three loser deciles. Past winners are shorted at about the rate of the middle.

**Reversal.** The value picture is the mirror: the cheapest two deciles are where short sellers
crowd, and the dearest are barely shorted more than the middle. Two readings are possible:

- **Informed shorts.** Short sellers know which cheap companies are traps: falling earnings,
  stretched balance sheets, retail and food companies facing structural change.
- **Momentum shorts.** They are simply shorting continued declines.

The momentum and reversal signals overlap, and both readings are probably partly true.

![Size and industry](../images/sh-size-industry.png)

**Size.** By liquidity, public shorts are rare at both ends.

- **The smallest companies.** They are hard to borrow and, for a fund of any size, not worth a 0.5%
  position.
- **The largest.** 0.5% of the shares of a £50 billion company is £250 million. Few funds hold
  short positions that large, and those that do may be under the public threshold in percentage
  terms.

| Company | Mean public short interest (%) | Months with a public short (of 164) |
|---|---|---|
| Ocado Group | 6.18 | 159 |
| Sainsbury's | 5.89 | 164 |
| WHSmith | 3.35 | 127 |
| Weir | 3.33 | 127 |
| Ashmore Group | 3.24 | 151 |
| Pets at Home | 3.12 | 127 |
| ASOS | 3.10 | 134 |
| Marks & Spencer | 3.01 | 134 |
| Domino's Pizza | 2.90 | 141 |
| Mitie | 2.83 | 102 |
| Kingfisher | 2.71 | 120 |
| Metro Bank | 2.52 | 98 |
| Lancashire Holdings | 2.42 | 105 |
| Pearson | 2.35 | 111 |
| Greencore | 2.31 | 122 |

*Table 5. The most shorted FTSE 350 operating companies, November 2012-June 2026.*

The list is a portrait of the bets. It is dominated by:

- **Retail and food** disrupted by online competition and price wars: Ocado, Sainsbury's, WHSmith,
  M&S, ASOS, Pets at Home, Kingfisher, Domino's;
- **a cyclical:** Weir;
- **a fund manager hit by emerging-market outflows:** Ashmore;
- **a challenger bank that nearly failed:** Metro Bank.

## 4. Does short interest predict returns?

![Portfolios](../images/sh-portfolios.png)

| Group | Mean return (a year) | Spread against none | t | Alpha on the market | t |
|---|---|---|---|---|---|
| None | 10.6% | | | | |
| 0.5-2% | 7.5% | −3.1% | −1.8 | −4.6% | −2.7 |
| 2-5% | 3.2% | −7.4% | −2.4 | −9.9% | −3.3 |
| Over 5% | 22.5% | +10.6% | 1.7 | +5.0% | 0.9 |
| Any public short | | −3.1% | −1.7 | −5.0% | −3.0 |

*Table 6. Equal-weighted next-month returns by public short interest, December 2012-July 2026.
Spreads and alphas are annualised; Newey-West t. The over-5% group counts 131 months.*

**Moderate short interest.** Companies with a moderate public short interest earned 3-7 points a
year less than unshorted companies. Their alphas on the market are larger in magnitude than the raw
spreads: shorted companies carry more market risk, so a market-adjusted comparison widens the gap.

**The over-5% group.** It reverses. It holds a median of five companies a month, most often
Sainsbury's (86 months), Ocado (75), WHSmith (46) and ASOS (45). Their returns are dominated by large rallies, and a
heavily shorted company that rallies is the short sellers' worst case.

- **Squeezes.** The +10.6% is not significant, but it is the right sign for squeezes and crowded
  exits.
- **Limits to arbitrage.** It is consistent with evidence that the most crowded shorts are the
  costliest to hold (Engelberg, Reed and Ringgenberg 2018).

![Fama-MacBeth](../images/sh-fama-macbeth.png)

| Predictor | Full sample: slope | t | To 2019: t | From 2020: t |
|---|---|---|---|---|
| Short interest (alone) | −0.02% | −0.3 | 0.8 | −0.9 |
| Short interest | +0.02% | 0.3 | 2.3 | −1.1 |
| Momentum 12-1 | +0.07% | 0.5 | 1.7 | −0.6 |
| Long-term reversal | +0.07% | 0.6 | 0.4 | 0.6 |
| Log value traded | −0.37% | −4.8 | −4.0 | −3.0 |

*Table 7. Fama-MacBeth slopes: monthly return per cross-sectional standard deviation of each
predictor. 163 months (84 to 2019, 79 from 2020).*

Over the full sample the regressions find nothing in short interest. The one significant
slope, beside the other predictors to 2019 (t = 2.3), is positive, the opposite of the portfolio
spread, and it turns negative from 2020.

- **Why the slope is flat.** The relation in the portfolios is non-monotone: down from zero to 2-5%,
  then up beyond 5%. Most companies have zero public short interest, so a single linear slope
  across all of them averages the two arms away.
- **What else the regression shows.** Momentum itself is weak in this survivor sample after 2019, as
  on Days 2 and 9. The one strong predictor is small size (low value traded), the survivor sample's
  signature: small companies that are still listed today did well.

![Placebo and periods](../images/sh-placebo.png)

The placebo puts the portfolio result in context. Shuffled flags give a spread of +0.0% with a
standard deviation of 1.2% a year, and the actual −3.1% is below 99.4% of 500 shuffles. That is a
cleaner test than the t-statistic of −1.7, because it holds fixed each month's number of shorted
companies and the cross-section of returns.

The spread is negative in three of four periods, positive in 2017-2019, and no period's interval
excludes zero. The evidence is real but modest.

## 5. The news in a disclosure

![Events](../images/sh-events.png)

| Day | −10 | −1 | 0 | 1 | 5 | 20 | 60 |
|---|---|---|---|---|---|---|---|
| Openings (7,359) | +1.19% | 0 | −0.38% | −0.45% | −0.71% | −0.86% | −1.15% |
| Closings (6,953) | +0.07% | 0 | +0.25% | +0.22% | +0.08% | −0.01% | −0.39% |
| Openings, first in (2,227) | +0.67% | 0 | −0.42% | −0.45% | −0.61% | −0.63% | −1.05% |
| Openings, joining (5,132) | +1.41% | 0 | −0.37% | −0.45% | −0.76% | −0.97% | −1.20% |
| Openings of 1% or more (107) | +0.67% | 0 | −0.50% | −0.84% | −1.34% | +0.67% | −0.60% |
| Openings below 1% (7,252) | +1.19% | 0 | −0.38% | −0.45% | −0.70% | −0.89% | −1.16% |

*Table 8. Mean cumulative abnormal return against the equal-weighted universe, zero at day −1. A
positive value at day −10 means the company fell over days −9 to −1.*

**Openings.** They come after a fall. Short sellers add to positions in companies already falling:
momentum at the level of the trade.

- **On the day.** Day 0 adds −0.38%.
- **After publication.** From day 1, when the position is published, to day 60 the company loses
  another 0.7%.
- **What this means.** The market does not absorb the news at once. An investor reading the FCA's
  page could have traded on it, though 0.7% over three months is small against the cost of trading
  mid-sized UK shares (Day 9).

**Closings.** They carry a one-day gain of 0.25%, consistent with buying back the shares, and
nothing after.

![Event split](../images/sh-event-split.png)

**First in or joining.** Whether the holder is the first public short seller in the company or
joining others makes little difference after publication: −0.6% and −0.7%. The joiners arrive
after a larger fall (1.4% over the nine days before, against 0.7%). The crowd follows the price.

**Large openings.** The 107 openings of 1% or more fall faster in the first week (−1.3% by day 5)
but have intervals too wide to say more.

## 6. Momentum's short leg

![Momentum legs](../images/sh-momentum-leg.png)

| Group | Mean return (a year) |
|---|---|
| Losers, not shorted | 14.9% |
| Losers, shorted | 9.6% |
| Winners, not shorted | 20.5% |
| Winners, shorted | 13.3% |

*Table 9. Momentum's bottom and top deciles split by public short interest.*

**Within each decile, shorted companies earn less.**

- Shorted losers trail unshorted losers by 4.5% a year (t = −0.7).
- Shorted winners trail unshorted winners by 8.2% (t = −1.3).

Both gaps have the expected sign, and neither is reliable.

**The survivor sample shows itself clearly here.** Every loser group earned 10-15% a year, because
the losers that are still in today's FTSE 350 are the ones that recovered. Momentum's true short
leg, with the failures, would look very different.

**What can be said.** Within the survivors, short sellers' picks among the losers did worse than
the rest. That is the direction that would make the published momentum factor's short leg partly
an informed trade.

## 7. The short sellers

![Concentration](../images/sh-concentration.png)

Short selling in UK equities is an industry of a few large firms.

- **Concentration.** The ten largest holders carry 59% of all public short interest in the matched
  companies on average, and between 47% and 81% month by month.
- **Breadth.** Marshall Wace, GLG, BlackRock, Millennium, Citadel, WorldQuant, Qube and AQR have
  each disclosed positions in 78 to 160 of the 232 companies. Many of these are systematic or
  multi-manager funds, whose shorts are as likely to be factor exposures as views on one company.
- **Over time.** The top-ten share was lowest in January 2017 (47%) and highest in September 2024
  (81%). It rose from 2021 as the number of holders fell, and eased as new holders came in during
  2025-2026.

This matters for the interpretation. A short position by a quantitative fund may be the short leg
of a momentum or value strategy, which is part of why public short interest lines up so closely
with momentum's losers. Short interest is then partly the factor itself, not a separate signal.

## 8. Limits

- **Survivor sample.** Today's FTSE 350 omits companies that failed or left the index. Among them
  are some of short sellers' best trades, and the FCA file shows how heavily they were shorted
  before they collapsed. Peak public short interest was 25% of the shares in Carillion, 14% in
  Cineworld, 10% in Thomas Cook and 6% in NMC Health. The results understate whatever skill short
  sellers have.
- **A lower bound on short interest.** Positions below 0.5% are not published. Funds bunch just
  below the 0.5% threshold to avoid disclosure (Jank, Roling and Smajlbegovic 2021). Short interest from securities
  lending data would be fuller, but it is not free.
- **Names, not identifiers.** The match is by name. An error would wrongly set a shorted company's
  short interest to zero, as it did for WH Smith in the first version. The remaining unmatched
  companies were searched for in full (section 1).
- **The new regime.** Individual disclosures end on 9 July 2026, so the experiment cannot continue
  on this file. The 2026 surge happened just before the change and should be read with that in
  mind.
- **No borrowing costs or recalls.** The returns are the returns of the shares, not of a short
  position. A short seller would also pay the lending fee and could be recalled.
- **The value stand-in.** Long-term reversal is a price-based stand-in for book-to-market. "Cheap"
  here means "fell over five years".

## References

- Asquith, P., Pathak, P. and Ritter, J. (2005). Short interest, institutional ownership, and stock
  returns. *Journal of Financial Economics* 78(2).
- Boehmer, E., Jones, C. and Zhang, X. (2008). Which shorts are informed? *Journal of Finance*
  63(2).
- Dechow, P., Hutton, A., Meulbroek, L. and Sloan, R. (2001). Short-sellers, fundamental analysis,
  and stock returns. *Journal of Financial Economics* 61(1).
- Desai, H., Ramesh, K., Thiagarajan, S. and Balachandran, B. (2002). An investigation of the
  informational role of short interest in the Nasdaq market. *Journal of Finance* 57(5).
- Diamond, D. and Verrecchia, R. (1987). Constraints on short-selling and asset price adjustment to
  private information. *Journal of Financial Economics* 18(2).
- Engelberg, J., Reed, A. and Ringgenberg, M. (2018). Short-selling risk. *Journal of Finance*
  73(2).
- Fama, E. and MacBeth, J. (1973). Risk, return, and equilibrium: empirical tests. *Journal of
  Political Economy* 81(3).
- Jank, S., Roling, C. and Smajlbegovic, E. (2021). Flying under the radar: the real effects of
  short-selling disclosure rules. *Journal of Financial Economics* 139(1).
- Jegadeesh, N. and Titman, S. (1993). Returns to buying winners and selling losers. *Journal of
  Finance* 48(1).
- Jones, C., Reed, A. and Waller, W. (2016). Revealing shorts: an examination of large short
  position disclosures. *Review of Financial Studies* 29(12).
- Miller, E. (1977). Risk, uncertainty, and divergence of opinion. *Journal of Finance* 32(4).
- Newey, W. and West, K. (1987). A simple, positive semi-definite, heteroskedasticity and
  autocorrelation consistent covariance matrix. *Econometrica* 55(3).
