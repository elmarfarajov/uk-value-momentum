# The AIM stamp-duty experiment: what happened when a 0.5% tax went away

*Day 10 of 15 · uk-value-momentum v0.10.0, corrected in v0.12.1*

> **Correction (v0.12.1).** The first version of this note used a treated group written from
> memory and never checked against a source. The London Stock Exchange's own lists of companies
> (section 3) show that 20 of its 63 priced companies do not belong:
>
> - **On the main market throughout:** Next, Greggs, Primary Health Properties, McBride, Porvair
>   and Titon.
> - **Joined AIM during the window:** Plus500, Gamma, Kromek, Bioventix, accesso, Helios, Atalaya
>   and genedrive. Victoria moved from the main market between the 2012 and 2014 lists, and
>   Eurocell listed on the main market in 2015.
> - **Not confirmed:** Synectics is missing from the January 2012 list. NWF and Mercantile Ports
>   are not found under any name.
> - **Classed as a fund:** the Exchange classed Burford as an investment instrument, and funds are
>   excluded from both groups.
>
> The control group was wrong too. JD Sports, Hollywood Bowl and Premier Foods were on the main
> market but had been left out as former AIM members. Seven companies that were on AIM at some point
> in 2012-2016 were eligible as controls: Ceres Power, CVS Group, GlobalData, Johnson Service, Pan
> African, Playtech and Sirius Real Estate.
>
> Every number below is recomputed with both groups taken from the Exchange's lists, and a
> validation check now confirms them. The main answer stands: trading did not rise and liquidity
> did not clearly improve. Four findings changed:
>
> - **Zero-return days.** Their fall is now significant in the baseline, though not in the matched
>   or ISA-clean windows.
> - **Abolition day.** The price move there is no longer significant at 5%.
> - **Synthetic control.** Its gap is half as large and entirely ordinary among placebos.
> - **The most liquid third.** Its fall in trading is larger, but a third of that group are
>   resource companies, and without them the fall is not significant.

## Summary

Day 9 found that the UK's 0.5% stamp duty costs a monthly momentum strategy about 1.8% a year, and
that most of the premium would survive without it. Measuring the tax that way is accounting, not
evidence. The evidence would be a market where the tax was removed while a similar market kept it.
The UK ran exactly that experiment.

- **The announcement.** In the Budget of 20 March 2013 the Chancellor said that shares on "growth
  markets" such as AIM would be freed from stamp duty and stamp duty reserve tax.
- **Abolition.** The exemption took effect on 28 April 2014.
- **The control group.** Main-market shares kept paying 0.5% on every purchase.
- **The confound.** The same Budget let AIM shares be held in ISAs, from 5 August 2013. The gap
  between that date and abolition separates a demand shock (new tax-free buyers) from a cost shock
  (a cheaper round trip).

This note asks what changed in AIM against the main market:

- trading volume, Amihud price impact, effective spreads, stale prices and volatility;
- prices around the three dates;
- the profits of momentum.

**Data.**

- **Treated.** 62 operating companies that the London Stock Exchange's own lists show on AIM in
  every list from January 2012 to October 2016.
- **Control.** 181 main-market operating companies of today's FTSE 350 that were on AIM in none of
  those lists.
- **Prices.** Both come from Yahoo Finance daily bars, January 2010 to December 2017.

**Methods.**

- two-way fixed-effects difference in differences, with standard errors clustered by company;
- an event study in quarters;
- daily abnormal returns;
- a synthetic control with placebos in space and in time;
- heterogeneity by liquidity;
- momentum within each market.

Findings:

1. **Trading did not rise when the tax went.** Over two years either side of abolition, AIM's value
   traded changed by −3% against the main market (log points −0.025, s.e. 0.133). The 95% interval
   is −25% to +27%: it cannot rule out a modest rise, but it rules out a large one.
2. **Liquidity did not clearly improve.** The difference-in-differences estimates are:
   - Amihud illiquidity: +0.06 log points (s.e. 0.15);
   - effective spread: +0.21 percentage points (s.e. 0.12);
   - zero-return days: −4.3 points (s.e. 1.7);
   - volatility: −0.00 log points (s.e. 0.05).

   **Zero-return days.** Their fall is significant (t = −2.6), but it is not a step at abolition.
   AIM's share of stale days drifts down against the main market from 2013. The estimate is +0.5
   points with matched controls and +2.3 in the ISA-clean window.

   **Spreads and Amihud.** Both point the wrong way for a cost cut. The spread widens
   significantly in the matched and ISA-clean columns.
3. **No specification shows a rise in trading.** The result survives:
   - matched controls;
   - removing mining and oil companies;
   - an ISA-clean window;
   - one year either side;
   - counting April 2014 as treated.

   Of seven specifications of abolition, none shows a significant rise in trading. One shows a
   significant fall: the one that measures abolition as a break from AIM's own 2010-2014 trend.
4. **Prices moved on ISA eligibility, not on the announcement.** AIM beat matched main-market
   companies by 3.4% in the six trading days from 5 August 2013 (t = 2.5). It moved −0.1% in the
   six days from the Budget (t = −0.0). If the abolition of a tax on trading were capitalised into
   prices, it would show at the announcement; it does not.
5. **The move at abolition itself is small and not significant.** On 28 April 2014 and the day
   after, AIM beat matched controls by 1.5% (t = 1.9). Over six days the gain was 0.9% (t = 0.6),
   and over 21 days 1.7% (t = 0.7).
6. **The synthetic control shows a gap that began before the treatment.** A weighted average of 17
   main-market companies tracks AIM's trading from 2010 to February 2013 (fit error 0.121 log
   points). The two then part:
   - +0.11 log points in the year before abolition;
   - +0.10 in the two years after.

   The gap opens a year before the tax went, and does not grow when it goes.
7. **The synthetic-control gap is ordinary.** Treat each main-market company in turn as if it had
   been treated: AIM's post/pre fit-error ratio ranks 160th of 174 (p = 0.92).
8. **Placebo dates show that AIM's survivors outgrow the main market at almost any date.** The
   same one-year difference in differences at 34 fake dates (2011-12 and 2015-16) averages +0.10.
   The estimate at abolition, −0.05, is below 33 of them. The abolition window is unusual only for
   being weak.
9. **The cost cut mattered most where trading fell most.**
   - **Where the tax weighed most.** It was the largest share of a round trip's cost in the most
     liquid AIM third. Pooled 2012 spreads were 1.29% there and 2.73% in the least liquid third.
   - **What happened.** That third's trading fell 51% against the main market (s.e. 0.22 log
     points), and the least liquid third's rose 46% (s.e. 0.19).
   - **Why.** This is the opposite of the cost prediction. Seven of the twenty most liquid companies
     are mining or oil companies. Without them the fall is 33% (s.e. 0.23), no longer
     significant. The commodity collapse of 2014, not the tax, is the likelier cause.
10. **Momentum's profits did not change measurably.** In AIM, equal-weighted 12-1 momentum earned
    19% a year before abolition and 18% after. In the main market it earned 12% and 8%. The change
    in AIM against the main market is +2.6% a year (s.e. 10.0%). Fifty-odd months either side
    cannot detect an effect the size of the tax.
11. **The survivor sample is the largest threat, and it is visible.** In early 2010, AIM's
    survivors traded 1.17 log points below their 2012 level relative to the main market. They then
    caught up. A sample of today's companies is a sample of the ones that grew.
    - Every design that leans on long pre-trends inherits this. Examples are the synthetic control
      and the trend-break specification.
    - The two-year window, where the pre-trend is flat, does not.

**The answer.** The data give no evidence that abolishing stamp duty raised AIM's trading, no
robust evidence that it improved its liquidity, and none that it changed momentum. The one clear price effect belongs to ISA
eligibility. This is not proof that the tax does nothing.

- **The confidence intervals are wide.** A 20% rise in trading is inside them.
- **AIM in 2014 was not a calm control.** A commodity collapse hit its resource companies, and a
  small-cap boom-and-bust ran through 2014.

What the experiment rules out is a large, fast response.

## 1. The question

Stamp duty on UK shares dates from 1694, and is 0.5% of the consideration on purchases.

- **Who pays.** Purchases of shares in UK-incorporated companies pay it, whether as stamp duty on
  paper transfers or as stamp duty reserve tax on electronic ones.
- **Exemptions.** Market makers and intermediaries are exempt.
- **What it costs.** On Day 9's estimates, it is a third of the trading cost of a monthly momentum
  strategy on today's FTSE 350.

Theory gives three predictions for what removing such a tax does.

1. **Volume.** Trading should rise. The elasticity of volume with respect to transaction costs is
   typically estimated between −0.5 and −1.5 in the studies Matheson (2011) reviews. A cut from, say, a 1.5% round trip to
   1.0% is a third off the cost. At an elasticity of −1 it should raise volume by a third.
2. **Liquidity.**
   - The effect on spreads is ambiguous: more volume means more competition between market makers,
     but the tax was never charged to them.
   - Amihud price impact should fall if volume rises.
   - Stale prices (days with no trade) should become rarer.
3. **Prices.** A tax on transactions is a stream of future payments the shareholder bears.
   - **Size of the effect.** Its present value is roughly τ × turnover ÷ discount rate (Amihud and
     Mendelson 1986). For illustration only: at 50% annual turnover and an 8% discount rate,
     removing a 0.5% tax is worth about 3% of the share price.
   - **Timing.** The value is capitalised when the change becomes known, in March 2013, not when it
     takes effect.
4. **Momentum.** Cheaper trading lets arbitrageurs trade momentum harder. That could shrink its
   profits, as in arbitrage-limits accounts (Lesmond, Schill and Zhou 2004). Or the profits could
   become easier to earn net of costs.

The experiment has one feature in its favour and one against.

- **In favour.** The treatment is sharp and known in advance: a fixed date set thirteen months
  ahead, so the cost change cannot have been a response to AIM's trading.
- **Against.** It came bundled with ISA eligibility, which brought a new class of buyer. The dates
  make the separation possible:

| Date | What changed | Expected effect |
|---|---|---|
| 20 March 2013 | Budget: both policies announced | prices (capitalised tax, ISA demand) |
| 5 August 2013 | AIM shares allowed in ISAs | prices and volume from new demand; no change in cost |
| 28 April 2014 | Stamp duty abolished on AIM | volume and liquidity from cheaper trades |

*Table 1. The three dates. Sources: HM Treasury, Budget 2013 (HC 1033); Finance Act 2014.*

The cleanest window for the cost shock alone runs from August 2013, when the ISA change was in
place, to the end of 2014. It is called the *ISA-clean* window below.

## 2. Related work

- **Transaction taxes and trading.**
  - Umlauf (1993) found that Sweden's 1984-86 transaction tax moved trading to London.
  - Bond, Hawkins and Klemm (2005) studied UK stamp-duty cuts in 1984 and 1986. They found price
    rises at announcement, larger for companies with high turnover.
  - Colliard and Hoffmann (2017) and Capelle-Blancard and Havrylchyk (2016) studied France's 2012
    financial transaction tax. A treated group of large French companies saw volume fall against
    untaxed controls, with little effect on spreads.
  - Matheson (2011) reviews the elasticities.
- **Methods.**
  - Difference in differences with serially correlated outcomes needs standard errors clustered at
    the unit (Bertrand, Duflo and Mullainathan 2004). With few treated clusters the clustered
    intervals can under-cover (MacKinnon and Webb 2017).
  - Roth, Sant'Anna, Bilinski and Poe (2023) survey the parallel-trends assumption and pre-trend
    testing.
  - The synthetic control is Abadie, Diamond and Hainmueller (2010), with inference by placebos
    (Abadie 2021).
- **Liquidity measures.**
  - Amihud (2002) price impact;
  - the zero-return share of Lesmond, Ogden and Trzcinka (1999);
  - the Abdi and Ranaldo (2017) spread, pooled as on Day 9 (ADR 0019).

## 3. Data

**AIM companies.** The London Stock Exchange published a monthly spreadsheet of all its
companies, with each one's market (Main Market or AIM), sector and value. The Internet Archive's
Wayback Machine kept copies. Five of them, dated 31 January 2012, 31 December 2012, 28 February
2014, 28 February 2015 and 31 October 2016, define the groups (module `ukfactors.data.lse`).

- **Rule.** A treated company is an operating company (not a fund) on AIM in all five lists.
  1,129 companies were on AIM in January 2012; 577 names appear on AIM in all five.
- **Tickers.** The lists give names, not tickers, so tickers came from two lookups:
  - a first list of 87 tickers, of which 44 passed;
  - a Yahoo Finance search of the 120 largest operating companies on AIM throughout (February 2014
    value), which found 19 more.

  Each ticker carries the name printed in the lists; four companies were renamed (Breedon, Sound
  Energy, Berkeley, CEPS). A validation check confirms that every one is on AIM in every list.
- **Coverage.**
  - Of 63 tickers, Yahoo has daily bars for 62 in the window (not Gooch & Housego).
  - All 62 have at least 55 months of data in 2012-2016.
  - Taken-over or delisted companies (Abcam, EMIS, Clinigen, Smart Metering Systems) have no Yahoo
    history.
- **Survivors.** The treated group is therefore a survivor sample of AIM's larger names, as the
  control group is of the main market's.

**Main-market companies.** Today's FTSE 350 is the source.

- **Exclusions.**
  - investment trusts and other funds, whose trading has little to do with a company's;
  - companies that appear on AIM in any of the five lists (15 of today's FTSE 350, among them
    ASOS, Breedon, Johnson Service, Playtech and Young's), matched by name and confirmed by a
    validation check.
- **Coverage.** 181 have at least 55 months of data in 2012-2016.

**Measures.** Monthly, from daily bars (unadjusted for prices and volume, adjusted closes for
returns):

| Measure | Definition |
|---|---|
| Value traded | median daily close × volume, in pounds |
| Amihud illiquidity | mean over the month's days of \|return\| ÷ £ million traded |
| Effective spread | Abdi-Ranaldo, its square pooled over a group's companies before the root (ADR 0019); clipped monthly value in regressions |
| Volatility | standard deviation of daily returns |
| Zero-return share | share of days with no volume or no price change |
| Return | month-end adjusted close to month-end adjusted close |

*Table 2. Outcome measures. Daily returns above 50% in absolute value are treated as bad ticks.*

The two groups are very different before the treatment:

| 2012 medians | Value traded (£) | Amihud | Spread | Daily volatility | Zero-return days | Companies |
|---|---|---|---|---|---|---|
| AIM | 32,600 | 0.47 | 1.24% | 1.93% | 48% | 62 |
| Main market, matched | 87,400 | 0.21 | 1.12% | 2.05% | 7.4% | 35 |
| Main market, all | 2,375,000 | 0.005 | 0.53% | 1.61% | 2.4% | 181 |

*Table 3. Balance in 2012. Matched controls are the two nearest main-market companies to each AIM
company in 2012 log value traded and log volatility (35 distinct companies).*

The typical AIM company traded £33,000 a day and had no trade or no price change on 48% of days. The
typical FTSE 350 company traded £2.4 million. Even the matched controls trade more than twice as much. The
design does not need equal levels, only parallel paths. The size of the gap is a warning, though:
the two groups may respond to the same shock differently. That is why both the full and the
matched controls are reported.

## 4. Methods

**Difference in differences.** For company *i* in month *t*:

    y_it = a_i + d_t + β · AIM_i · Post_t + e_it

- **Effects.** a_i are company effects and d_t month effects.
- **Treatment.** Post is 1 from May 2014. April 2014, the month of abolition, is dropped.
- **Window.** The baseline runs May 2012 to March 2014 against May 2014 to April 2016: 23 months
  before, 24 after.
- **Estimation.** The fixed effects are swept out by alternating projections. The panel is
  unbalanced, so one pass is not enough; the iteration runs to a change below 1e-13.
- **Standard errors.** Clustered by company, with statsmodels' small-sample factor
  G/(G−1) × (N−1)/(N−K).
- **Checks.**
  - The estimator matches statsmodels' dummy-variable regression to 1e-15.
  - On panels with AR(1) errors (ρ = 0.8) and 24 treated companies of 80, its 95% intervals cover a
    planted effect 95.4% of the time in 1,000 simulations.

**Event study.** The single post dummy is replaced by AIM × quarter dummies for every quarter
except 2012 Q4. Each coefficient is AIM's gap to the main market in that quarter, relative to the
gap in 2012 Q4. In a balanced panel this equals the difference of group means, which a validation
check confirms to 1e-15.

**Abnormal returns.** For each date, the equal-weighted daily return of AIM companies less that of
the controls is cumulated from day 0, the first trading day on or after the date. The standard
error of a k-day sum is the daily standard deviation over the 120 days before the window, times √k.

**Synthetic control.**
- **Construction.** Each company's monthly log value traded is taken less its own mean over
  January 2010-February 2013. AIM is the mean across AIM companies. The synthetic AIM is a weighted
  average of main-market companies, with non-negative weights summing to one, chosen to minimise the
  squared gap over the fit window.
- **Solver.** Non-negative least squares with the sum constraint added as a heavily weighted row.
  A check recovers an exact mix of two of twelve donors to 1e-15, and a planted effect of +0.5 in a
  factor model to within 0.01.
- **Inference.** Each main-market company in turn is treated as if it were the treated unit, with
  the rest as donors. AIM's ratio of post-period (May 2014-April 2016) to pre-period fit error is
  ranked among them.

**Placebo dates.** The one-year-each-side difference in differences is run at 34 fake abolition
dates whose windows avoid March 2013-April 2014: January 2011-February 2012 and May 2015-December
2016.

**Momentum.**
- **Construction.** In each market separately, every month, companies are ranked on their return
  from month t−12 to t−2. The top third is bought and the bottom third sold, equally weighted. At
  least 15 ranked names are required.
- **Effect.** It is the change in AIM-minus-main momentum from before (January 2010-April 2014) to
  after (May 2014-December 2018).
- **Standard error.** Newey-West.

## 5. Results: trading and liquidity

![Value traded](../images/aim-paths.png)

The first chart shows each group's log value traded relative to its own 2012 average.

- **2010-2012.** AIM's survivors start far below and catch up. That is the survivor sample at work:
  today's AIM companies are the ones that grew.
- **From 2012.** The paths run together.
- **At abolition.** Nothing visible changes in April 2014. AIM's trading rises through 2013, the
  year of the ISA change and a small-cap boom, then falls back through 2014 with the main market.

![Event study](../images/aim-event-study.png)

The event study puts numbers on the picture.

- **Early pre-period.** The 2010 coefficients, −1.18 to −0.19, are the survivor catch-up.
- **2011-2012.** The coefficients sit between −0.51 and −0.10. Some are noisy, and 2011 Q3-Q4 dips
  in the euro crisis.
- **After the announcement.** From 2013 Q1 to 2016 Q2 they stay within ±0.32, with no step at
  abolition.

| Outcome | Baseline (all Main) | Matched Main | ISA-clean | Announcement |
|---|---|---|---|---|
| Log value traded | −0.025 (0.133) | −0.147 (0.198) | −0.149 (0.090) | +0.143 (0.101) |
| Log Amihud illiquidity | +0.061 (0.150) | +0.235 (0.243) | +0.162 (0.102) | −0.156 (0.132) |
| High-low spread | +0.002 (0.001) | +0.003 (0.001) | +0.003 (0.001) | −0.000 (0.001) |
| Log daily volatility | −0.002 (0.046) | +0.076 (0.061) | −0.061 (0.051) | +0.069 (0.049) |
| Zero-return share | −0.043 (0.017) | +0.005 (0.027) | +0.023 (0.016) | −0.059 (0.017) |

*Table 4. Difference-in-differences estimates (standard errors clustered by company).*

- **Columns.**
  - Baseline: May 2012-March 2014 against May 2014-April 2016.
  - ISA-clean: August 2013-March 2014 against May-December 2014.
  - Announcement: March 2012-February 2013 against April 2013-March 2014.
- **Sample sizes.** 11,333 company-months in the baseline and 4,471 with matched controls.

Abolition should have raised value traded and lowered Amihud, spreads and zero-return days. Of the
fifteen abolition estimates in the first three columns, three are significant at 5%.

- **Spreads, twice.** In the matched column the spread widened by 0.34 points (t = 2.5), and in
  the ISA-clean window by 0.28 points (t = 2.6). That is the wrong way for a cost cut.
- **Zero-return days, once.** In the baseline they fell 4.3 points (t = −2.6). That is the right
  way, but the matched and ISA-clean estimates are positive, and the event study below shows a
  drift that starts in 2013 rather than a step in 2014.

The largest estimate in the table is in the announcement column. Zero-return days fell 5.9 points
(s.e. 1.7) between the year before the 2013 Budget and the year after. That window holds the ISA
change, which brought new retail buyers to small companies. That is the expected signature of ISA
demand, not of a lower cost per trade.

![Amihud and zero days](../images/aim-amihud.png)

The event studies for Amihud and zero-return days tell the same story.

- **Amihud.** It falls with the survivors' catch-up in 2010, then moves within noise.
- **Zero-return days.** AIM's share drifts down slowly against the main market from 2013 to 2017,
  without a step at either 2013 date or at abolition.

![Spreads](../images/aim-spreads.png)

Pooled effective spreads did not narrow:

| Group | Two years before | Two years after |
|---|---|---|
| AIM | 1.63% | 1.89% |
| Matched main market | 1.31% | 1.12% |

The spread is a market maker's charge, and market makers never paid stamp duty. So no direct
narrowing was expected. An indirect one, from more volume, was, and none appears. The chart starts
in 2011: Yahoo's 2010 AIM bars read implausibly wide (5-7%), the defect noted in ADR 0019.

## 6. Results: prices

![Abnormal returns](../images/aim-announcement.png)

| Event | Control | Days 0-1 | Days 0-5 | Days 0-20 |
|---|---|---|---|---|
| Budget announcement, 20 Mar 2013 | matched | −0.3% (t −0.4) | −0.1% (t −0.0) | −0.1% (t −0.0) |
| ISA eligibility, 5 Aug 2013 | matched | +1.5% (t 1.9) | +3.4% (t 2.5) | +1.4% (t 0.6) |
| Abolition, 28 Apr 2014 | matched | +1.5% (t 1.9) | +0.9% (t 0.6) | +1.7% (t 0.7) |
| Budget announcement, 20 Mar 2013 | all Main | +0.7% (t 0.9) | +0.8% (t 0.6) | +1.2% (t 0.5) |
| ISA eligibility, 5 Aug 2013 | all Main | +1.9% (t 2.0) | +4.7% (t 3.0) | +5.3% (t 1.8) |
| Abolition, 28 Apr 2014 | all Main | +0.6% (t 0.8) | +0.3% (t 0.2) | +1.3% (t 0.5) |

*Table 5. Cumulative AIM-minus-control returns, equal-weighted.*

The capitalisation argument says that the value of a tax-free future should be priced on the day
it becomes known, 20 March 2013. AIM did not move against either control that day or in the month
after. Three readings are possible.

1. **The value was small.** It is small for a typical AIM company with low turnover. τ × turnover ÷
   discount rate is a fraction of a percent at 10-20% turnover.
2. **It was expected.** Markets may have anticipated the change before the Budget; this note does
   not test that.
3. **It was swamped.** A daily standard deviation of the AIM-minus-main difference of about 0.5%
   makes a 1% effect hard to see in any one window.

The ISA date is different. AIM beat matched controls by 3.4% in six days (t = 2.5) and all main
companies by 4.7% (t = 3.0). This was the day ISA managers and platforms could first buy AIM
shares for tax-free accounts. The demand shock was in prices; the tax change was not.

Abolition day itself shows +1.5% over two days against matched controls (t = 1.9), and +0.6%
against all main-market companies (t = 0.8). Neither is significant at 5%. A known tax change
should not move prices on its effective date, and the data do not show that it did.

## 7. Synthetic control and placebos

![Synthetic control](../images/aim-synthetic.png)

| Donor | Weight |
|---|---|
| ELM | 14.2% |
| ZIG | 13.5% |
| JD | 11.9% |
| VOF | 8.2% |
| IPO | 8.0% |
| OXIG | 6.3% |
| COST | 5.6% |
| AEP | 5.0% |
| 9 other donors above 1% | 27.2% |
| donors below 1% | 0.0% |

*Table 6. Synthetic control weights.*

The synthetic AIM is mostly smaller, faster-growing main-market companies. It fits January
2010-February 2013 with a root mean squared error of 0.121 log points. The gap then opens:

| Year | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 |
|---|---|---|---|---|---|---|---|---|
| AIM − synthetic | −0.03 | +0.01 | +0.02 | +0.11 | +0.13 | +0.04 | +0.09 | +0.18 |

*Table 7. Mean gap by year (log value traded).*

On its face this is a positive effect, the opposite sign of the difference in differences. Two
things say it is not the tax.

- **Timing.** The gap opens in 2013, a year before abolition, and is no larger after it. It has
  no step in 2014.
- **Inference.** AIM's post/pre fit-error ratio, 1.5, ranks 160th of 174 when every main-market
  company is tried as the treated unit (p = 0.92). Most companies diverge more from their own
  synthetic match with no treatment at all.

![Placebos](../images/aim-placebo.png)

The placebo dates explain why the two designs disagree. At 34 fake dates, the one-year difference
in differences averages +0.10 log points (standard deviation 0.13): AIM's survivors gain on the main
market at almost any date. A synthetic control fitted to 2010-2013 learns to follow AIM's level
but cannot know that its survivors will keep outgrowing their donors. The gap that follows is
survivorship, not treatment. The estimate at abolition, −0.05, sits below 33 of the 34 placebos:
against AIM's usual drift, the abolition year was a weak one for AIM trading.

That year was weak for a reason that has nothing to do with the tax.

- **Commodity prices.** The oil price halved from mid-2014, and AIM's resource companies lost both
  value and trading.
- **Small caps.** The 2013-14 small-cap boom ended in March 2014.

Removing mining and oil companies from both groups moves the baseline estimate from −0.025 to
+0.148 (s.e. 0.129), +16% and not significant. That is still well short of a rise of a third.

## 8. Who responded?

![By liquidity](../images/aim-by-liquidity.png)

| AIM tercile (2012 value traded) | Log value traded | Log Amihud | Log volatility | Zero-return share |
|---|---|---|---|---|
| Least liquid | +0.381 (0.186) | −0.502 (0.223) | −0.080 (0.062) | −0.040 (0.028) |
| Middle | +0.253 (0.170) | −0.027 (0.191) | +0.090 (0.078) | −0.095 (0.030) |
| Most liquid | −0.707 (0.221) | +0.695 (0.252) | −0.053 (0.076) | +0.021 (0.017) |

*Table 8. Difference in differences by liquidity tercile within AIM, against all main-market
companies.*

The cost argument predicts the largest response where the tax was the largest share of the cost of
trading, in the most liquid AIM third. A round trip there cost about 1.3% in spread plus 0.5% duty,
so the duty was more than a quarter of it. In the least liquid third, it was about a sixth of 3.2%.

The data say the opposite: the most liquid third's trading fell 51% against the main market
(t = −3.2), and the least liquid third's rose 46% (t = 2.0). Amihud moves the same way in each.

- **Many estimates.** There are twelve estimates in the table, and five are significant at 5%.
- **The direction.** It fits the other explanation. Seven of the twenty most liquid companies are
  mining or oil companies, against two of the least liquid twenty and one of the middle twenty.
  Their trading fell with commodity prices in 2014.
- **Without resources.** Dropping mining and oil companies from both groups shrinks the most
  liquid third's estimate to −0.398 log points (s.e. 0.230), −33% and not significant. The least
  liquid third's is +0.430 (s.e. 0.195).

## 9. Momentum

![Momentum](../images/aim-momentum.png)

| Market | Period | Mean (a year) | Newey-West t | Months |
|---|---|---|---|---|
| AIM | Jan 2010-Apr 2014 | 19.0% | 2.1 | 52 |
| AIM | May 2014-Dec 2018 | 18.5% | 2.9 | 56 |
| Main market | Jan 2010-Apr 2014 | 12.1% | 2.6 | 52 |
| Main market | May 2014-Dec 2018 | 8.0% | 1.9 | 56 |
| AIM − main | before | 6.9% | 0.9 | 52 |
| AIM − main | after | 10.5% | 1.8 | 56 |

*Table 9. Equal-weighted 12-1 momentum within each market (top minus bottom third).*

Momentum was profitable in both markets throughout, and larger in AIM, as in most studies of small
companies. Its change after abolition, AIM against the main market, is +2.6% a year with a standard
error of 10.0%.

- **What the test cannot show.** It cannot tell a premium that shrank as arbitrage got cheaper from
  one that grew because it became cheaper to earn. An effect the size of the tax, around 1-2% a
  year for a monthly strategy, is a fifth of one standard error.
- **What it would take.** Four and a half years either side, in a market of 62 surviving
  companies, is far too short. A study with the full AIM membership and a longer window would be
  needed.

## 10. Robustness

![Robustness](../images/aim-robustness.png)

| Specification | Log value traded | Log Amihud | Spread | Log volatility | N |
|---|---|---|---|---|---|
| Baseline | −0.025 (0.133) | +0.061 (0.150) | +0.002 (0.001) | −0.002 (0.046) | 11,333 |
| Matched main-market controls | −0.147 (0.198) | +0.235 (0.243) | +0.003 (0.001) | +0.076 (0.061) | 4,471 |
| Without mining and oil | +0.148 (0.129) | −0.122 (0.143) | +0.001 (0.001) | +0.009 (0.053) | 10,436 |
| ISA-clean window | −0.149 (0.090) | +0.162 (0.102) | +0.003 (0.001) | −0.061 (0.051) | 3,858 |
| One year each side | −0.055 (0.091) | +0.136 (0.105) | +0.002 (0.001) | +0.043 (0.046) | 5,784 |
| April 2014 counted as treated | −0.018 (0.129) | +0.055 (0.147) | +0.002 (0.001) | −0.001 (0.045) | 11,574 |
| AIM-specific trend, 2010-2017 | −0.422 (0.127) | +0.449 (0.154) | +0.005 (0.002) | −0.041 (0.062) | 22,808 |
| Announcement instead | +0.143 (0.101) | −0.156 (0.132) | −0.000 (0.001) | +0.069 (0.049) | 5,764 |

*Table 10. Robustness of the difference in differences.*

The estimates for trading lie between −0.15 and +0.15 in six of the seven abolition
specifications, and none is significant.

The seventh adds an AIM-specific linear trend over 2010-2017 and finds a significant fall of 0.42
log points. That specification should not be believed.

- **What the trend fits.** It is fitted mostly to the 2010-2012 survivor catch-up, and the "effect"
  is the failure of that catch-up to continue forever.
- **The general lesson.** It is the same lesson as the synthetic control: designs that extrapolate
  a long pre-period are the most exposed to a survivor sample.

## 11. Checks and limits

**Validation (6 checks; the sixth, added in v0.12.1, confirms the groups):**

- **Two-way fixed effects against statsmodels.** Dummy-variable OLS, clustered by company, on an
  unbalanced panel: coefficient and standard error agree to 1.4e-15.
- **Clustered intervals cover.** 1,000 simulated panels with 80 companies, 24 months and AR(1)
  errors (ρ = 0.8): coverage 95.4%, bias +0.003.
- **The event study equals differences of group means** in a balanced panel, to 2.3e-15.
- **The synthetic control finds an exact donor mix** (0.6 and 0.4 on two of twelve donors) to
  2.7e-15.
- **The synthetic control recovers a planted effect** of +0.5 in a three-factor model: +0.509.
- **The groups match the Exchange's lists.** All 63 treated tickers are on AIM in all five lists
  under their printed names, and the 15 FTSE 350 members excluded from the controls are exactly
  those whose names appear on AIM in any list.

**Limits:**

- **Survivor samples on both sides.** Both groups are today's companies, so failures are missing
  from both. The survivor effect is larger in AIM, where failure is common, and it is visible as the
  2010-2012 catch-up. The two-year window avoids it; longer designs do not.
- **A narrow treated group.** The 62 AIM companies are confirmed AIM members throughout, but they
  were found from a first list and AIM's 120 largest names, and they must have Yahoo history
  today. They lean towards AIM's larger and more successful names; 577 companies were on AIM
  throughout.
- **Matching by name.** The Exchange's lists carry no tickers. A company renamed between lists is
  kept only if each name is given; one that changed name without being recognised would be
  missed, which can only shrink the treated group.
- **No market values or shares outstanding.** Turnover is measured as value traded, not as a share
  of market value. A company whose price doubles trades twice the value at the same turnover. The
  company and month effects absorb levels, not differential price moves.
- **Spreads are estimated, not quoted.** Estimated spreads cannot resolve changes of a tenth of a
  point, which is the size an indirect effect could have had.
- **One tax change, one confound.** The ISA change and the 2014 commodity collapse both fall in the
  window. The ISA-clean window and the resource exclusion address them one at a time, with less
  data.
- **The 2024-25 changes are not studied.** The plan proposed a second experiment around the later
  changes to listing rules and stamp duty on new listings. Too little time has passed, and too few
  companies are affected, for a usable sample.

## References

- Abadie, A. (2021). Using synthetic controls: feasibility, data requirements, and methodological
  aspects. *Journal of Economic Literature* 59(2).
- Abadie, A., Diamond, A. and Hainmueller, J. (2010). Synthetic control methods for comparative
  case studies. *Journal of the American Statistical Association* 105(490).
- Abdi, F. and Ranaldo, A. (2017). A simple estimation of bid-ask spreads from daily close, high,
  and low prices. *Review of Financial Studies* 30(12).
- Amihud, Y. (2002). Illiquidity and stock returns: cross-section and time-series effects. *Journal
  of Financial Markets* 5(1).
- Amihud, Y. and Mendelson, H. (1986). Asset pricing and the bid-ask spread. *Journal of Financial
  Economics* 17(2).
- Bertrand, M., Duflo, E. and Mullainathan, S. (2004). How much should we trust
  differences-in-differences estimates? *Quarterly Journal of Economics* 119(1).
- Bond, S., Hawkins, M. and Klemm, A. (2005). Stamp duty on shares and its effect on share prices.
  *FinanzArchiv* 61(3).
- Capelle-Blancard, G. and Havrylchyk, O. (2016). The impact of the French securities transaction
  tax on market liquidity and volatility. *International Review of Financial Analysis* 47.
- Colliard, J.-E. and Hoffmann, P. (2017). Financial transaction taxes, market composition, and
  liquidity. *Journal of Finance* 72(6).
- Jegadeesh, N. and Titman, S. (1993). Returns to buying winners and selling losers. *Journal of
  Finance* 48(1).
- Lesmond, D., Ogden, J. and Trzcinka, C. (1999). A new estimate of transaction costs. *Review of
  Financial Studies* 12(5).
- Lesmond, D., Schill, M. and Zhou, C. (2004). The illusory nature of momentum profits. *Journal
  of Financial Economics* 71(2).
- MacKinnon, J. and Webb, M. (2017). Wild bootstrap inference for wildly different cluster sizes.
  *Journal of Applied Econometrics* 32(2).
- Matheson, T. (2011). Taxing financial transactions: issues and evidence. IMF Working Paper 11/54.
- Roth, J., Sant'Anna, P., Bilinski, A. and Poe, J. (2023). What's trending in
  difference-in-differences? *Journal of Econometrics* 235(2).
- Umlauf, S. (1993). Transaction taxes and the behavior of the Swedish stock market. *Journal of
  Financial Economics* 33(2).
