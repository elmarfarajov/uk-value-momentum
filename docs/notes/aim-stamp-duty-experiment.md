# The AIM stamp-duty experiment: what happened when a 0.5% tax went away

*Day 10 of 15 · uk-value-momentum v0.10.0*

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

**Data.** 58 AIM companies quoted throughout 2012-2016 and 184 main-market operating companies of
today's FTSE 350. Both are drawn from Yahoo Finance daily bars, January 2010 to December 2017.

**Methods.**

- two-way fixed-effects difference in differences, with standard errors clustered by company;
- an event study in quarters;
- daily abnormal returns;
- a synthetic control with placebos in space and in time;
- heterogeneity by liquidity;
- momentum within each market.

Findings:

1. **Trading did not rise when the tax went.** Over two years either side of abolition, AIM's value
   traded changed by −6% against the main market (log points −0.064, s.e. 0.127). The 95% interval
   is −27% to +20%: it cannot rule out a modest rise, but it rules out a large one.
2. **Liquidity did not improve on any measure.** The difference-in-differences estimates are:
   - Amihud illiquidity: +0.04 log points (s.e. 0.15);
   - effective spread: +0.06 percentage points (s.e. 0.11);
   - zero-return days: −2.4 points (s.e. 1.8);
   - volatility: −0.05 log points (s.e. 0.05).
   
   None is significant, and the spread and Amihud estimates point the wrong way for a cost cut.
3. **The result holds across specifications.** It survives:
   - matched controls;
   - removing mining and oil companies;
   - an ISA-clean window;
   - one year either side;
   - counting April 2014 as treated.
   
   Of seven specifications of abolition, none shows a significant rise in trading. One shows a
   significant fall: the one that measures abolition as a break from AIM's own 2010-2014 trend.
4. **Prices moved on ISA eligibility, not on the announcement.** AIM beat matched main-market
   companies by 3.3% in the six trading days from 5 August 2013 (t = 2.7). It moved −0.7% in the
   six days from the Budget (t = −0.6). If the abolition of a tax on trading were capitalised into
   prices, it would show at the announcement; it does not.
5. **There was a small move at abolition itself.** On 28 April 2014 and the day after, AIM beat
   matched controls by 1.4% (t = 2.1). Over six days the gain was 1.9% (t = 1.6), and over 21 days
   it was gone.
6. **The synthetic control shows a gap that began before the treatment.** A weighted average of 17
   main-market companies tracks AIM's trading from 2010 to February 2013 (fit error 0.093 log
   points). The two then part:
   - +0.23 log points in the year before abolition;
   - +0.38 in the two years after.
   
   The gap opens a year before the tax went.
7. **The synthetic-control gap is not unusual.** Treat each main-market company in turn as if it
   had been treated: AIM's post/pre fit-error ratio ranks 42nd of 177 (p = 0.24).
8. **Placebo dates show that AIM's survivors outgrow the main market at almost any date.** The
   same one-year difference in differences at 34 fake dates (2011-12 and 2015-16) averages +0.13.
   The estimate at abolition, −0.08, is below every one of them. The abolition window is unusual
   only for being weak.
9. **The cost cut mattered most where trading fell most.** The tax was the largest share of a
   round trip's cost in the most liquid AIM third: pooled 2012 spreads were 1.48% there and 3.26%
   in the least liquid third. Yet that third's trading fell 37% against the main market (s.e. 0.21
   log points), and the least liquid third's rose 27% (s.e. 0.21). This is the opposite of the
   cost prediction, and points to something other than the tax.
10. **Momentum's profits did not change measurably.** In AIM, equal-weighted 12-1 momentum earned
    17% a year before abolition and 16% after. In the main market it earned 13% and 8%. The change
    in AIM against the main market is +1.8% a year (s.e. 9.8%). Fifty-odd months either side
    cannot detect an effect the size of the tax.
11. **The survivor sample is the largest threat, and it is visible.** In early 2010, AIM's
    survivors traded 1.16 log points below their 2012 level relative to the main market. They then
    caught up. A sample of today's companies is a sample of the ones that grew.
    - Every design that leans on long pre-trends inherits this. Examples are the synthetic control
      and the trend-break specification.
    - The two-year window, where the pre-trend is flat, does not.

**The answer.** The data give no evidence that abolishing stamp duty raised AIM's trading or
improved its liquidity, and none that it changed momentum. The one clear price effect belongs to ISA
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

**AIM companies.** No free list of AIM members in 2014 exists, so the treated group was chosen by
hand.

- **Selection.** The list covers companies known to have been quoted on AIM throughout 2012-2016,
  from AIM's largest names of the time (ASOS, Jet2, Hutchmed, YouGov, RWS, Burford, James Halstead)
  down to small resource and technology companies (ADR 0020).
- **Coverage.**
  - Of 87 tickers tried, Yahoo has daily bars for 63 in the window.
  - The analysis keeps companies with at least 55 months of data in 2012-2016, which leaves 58.
  - Taken-over or delisted companies (Abcam, EMIS, Clinigen, Smart Metering Systems) have no Yahoo
    history.

**Main-market companies.** Today's FTSE 350 is the source.

- **Exclusions.**
  - investment trusts and other funds, whose trading has little to do with a company's;
  - companies that were on AIM in 2012-2016 and later moved up, such as Boohoo, Fevertree and Jet2.
- **Coverage.** 184 have at least 55 months of data in 2012-2016.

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
| AIM | 36,900 | 0.49 | 1.27% | 1.86% | 44% | 58 |
| Main market, matched | 80,100 | 0.26 | 1.14% | 1.80% | 6.7% | 40 |
| Main market, all | 2,324,000 | 0.005 | 0.55% | 1.61% | 2.4% | 184 |

*Table 3. Balance in 2012. Matched controls are the two nearest main-market companies to each AIM
company in 2012 log value traded and log volatility (40 distinct companies).*

The typical AIM company traded £37,000 a day and had no trade or no price change on 44% of days. The
typical FTSE 350 company traded £2.3 million. Even the matched controls trade twice as much. The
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

- **Early pre-period.** The 2010 coefficients, −1.16 to −0.83, are the survivor catch-up.
- **2011-2012.** The coefficients sit between −0.41 and −0.06. Some are noisy, and 2011 Q3-Q4 dips
  in the euro crisis.
- **After the announcement.** From 2013 Q1 to 2016 Q2 they stay within ±0.25, with no step at
  abolition.

| Outcome | Baseline (all Main) | Matched Main | ISA-clean | Announcement |
|---|---|---|---|---|
| Log value traded | −0.064 (0.127) | −0.177 (0.184) | −0.122 (0.092) | +0.045 (0.104) |
| Log Amihud illiquidity | +0.042 (0.149) | +0.185 (0.228) | +0.148 (0.098) | −0.069 (0.138) |
| High-low spread | +0.001 (0.001) | +0.001 (0.001) | +0.002 (0.001) | −0.001 (0.001) |
| Log daily volatility | −0.049 (0.050) | +0.005 (0.064) | −0.086 (0.057) | +0.057 (0.049) |
| Zero-return share | −0.024 (0.018) | +0.023 (0.026) | +0.029 (0.018) | −0.049 (0.017) |

*Table 4. Difference-in-differences estimates (standard errors clustered by company).*

- **Columns.**
  - Baseline: May 2012-March 2014 against May 2014-April 2016.
  - ISA-clean: August 2013-March 2014 against May-December 2014.
  - Announcement: March 2012-February 2013 against April 2013-March 2014.
- **Sample sizes.** 11,310 company-months in the baseline and 4,542 with matched controls.

Abolition should have raised value traded and lowered Amihud, spreads and zero-return days. Of the
fifteen abolition estimates in the first three columns, one is significant at 5%. It is the wrong
way for a cost cut: in the ISA-clean window the spread widened by 0.2 points (t = 2.0). Most of the
other signs are the wrong way too: trading down, Amihud and spreads up.

The one significant estimate in the table is in the announcement column: zero-return days fell 4.9
points (s.e. 1.7) between the year before the 2013 Budget and the year after. That window holds the
ISA change, which brought new retail buyers to small companies. That is the expected signature of
ISA demand, not of a lower cost per trade.

![Amihud and zero days](../images/aim-amihud.png)

The event studies for Amihud and zero-return days tell the same story.

- **Amihud.** It falls with the survivors' catch-up in 2010, then moves within noise.
- **Zero-return days.** AIM's share drifts down slowly against the main market from 2013 to 2017,
  without a step at either 2013 date or at abolition.

![Spreads](../images/aim-spreads.png)

Pooled effective spreads did not narrow:

| Group | Two years before | Two years after |
|---|---|---|
| AIM | 1.78% | 1.83% |
| Matched main market | 1.42% | 1.26% |

The spread is a market maker's charge, and market makers never paid stamp duty. So no direct
narrowing was expected. An indirect one, from more volume, was, and none appears. The chart starts
in 2011: Yahoo's 2010 AIM bars read implausibly wide (5-7%), the defect noted in ADR 0019.

## 6. Results: prices

![Abnormal returns](../images/aim-announcement.png)

| Event | Control | Days 0-1 | Days 0-5 | Days 0-20 |
|---|---|---|---|---|
| Budget announcement, 20 Mar 2013 | matched | −0.6% (t −0.8) | −0.7% (t −0.6) | −0.0% (t −0.0) |
| ISA eligibility, 5 Aug 2013 | matched | +1.6% (t 2.2) | +3.3% (t 2.7) | +2.1% (t 0.9) |
| Abolition, 28 Apr 2014 | matched | +1.4% (t 2.1) | +1.9% (t 1.6) | +0.4% (t 0.2) |
| Budget announcement, 20 Mar 2013 | all Main | +0.3% (t 0.4) | −0.0% (t −0.0) | +0.7% (t 0.3) |
| ISA eligibility, 5 Aug 2013 | all Main | +1.6% (t 1.8) | +3.8% (t 2.4) | +4.5% (t 1.5) |
| Abolition, 28 Apr 2014 | all Main | +0.9% (t 1.1) | +1.3% (t 0.9) | +1.0% (t 0.4) |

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

The ISA date is different. AIM beat matched controls by 3.3% in six days (t = 2.7) and all main
companies by 3.8% (t = 2.4). This was the day ISA managers and platforms could first buy AIM
shares for tax-free accounts. The demand shock was in prices; the tax change was not.

Abolition day itself shows +1.4% over two days against matched controls (t = 2.1), fading to zero
over a month. A known tax change should not move prices on its effective date. A temporary price
pressure from buyers who had waited for the cheaper trade is the simplest reading; it reverses, as
price pressure does.

## 7. Synthetic control and placebos

![Synthetic control](../images/aim-synthetic.png)

| Donor | Weight |
|---|---|
| PAF | 20.9% |
| XPP | 11.0% |
| HIK | 10.8% |
| BMY | 8.4% |
| OXIG | 8.3% |
| AEP | 6.3% |
| IPO | 5.0% |
| VLX | 4.4% |
| 9 other donors above 1% | 23.6% |
| donors below 1% | 1.4% |

*Table 6. Synthetic control weights.*

The synthetic AIM is mostly smaller, faster-growing main-market companies. It fits January
2010-February 2013 with a root mean squared error of 0.093 log points. The gap then opens:

| Year | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 |
|---|---|---|---|---|---|---|---|---|
| AIM − synthetic | −0.02 | +0.01 | +0.02 | +0.16 | +0.26 | +0.41 | +0.44 | +0.69 |

*Table 7. Mean gap by year (log value traded).*

On its face this is a large positive effect, and it is the opposite of the difference in
differences. Two things say it is not the tax.

- **Timing.** The gap opens in 2013, a year before abolition, and keeps growing to 2017. It has no
  step in 2014.
- **Inference.** AIM's post/pre fit-error ratio, 4.8, ranks 42nd of 177 when every main-market
  company is tried as the treated unit (p = 0.24). One company in four shows a larger divergence
  from its own synthetic match with no treatment at all.

![Placebos](../images/aim-placebo.png)

The placebo dates explain why the two designs disagree. At 34 fake dates, the one-year difference
in differences averages +0.13 log points (standard deviation 0.12): AIM's survivors gain on the main
market at almost any date. A synthetic control fitted to 2010-2013 learns to follow AIM's level
but cannot know that its survivors will keep outgrowing their donors. The gap that follows is
survivorship, not treatment. The estimate at abolition, −0.08, sits below all 34 placebos: against
AIM's usual drift, the abolition year was a weak one for AIM trading.

That year was weak for a reason that has nothing to do with the tax.

- **Commodity prices.** The oil price halved from mid-2014, and AIM's resource companies lost both
  value and trading.
- **Small caps.** The 2013-14 small-cap boom ended in March 2014.

Removing mining and oil companies from both groups moves the baseline estimate from −0.064 to
+0.026 (s.e. 0.126). That is still nowhere near a rise of a third.

## 8. Who responded?

![By liquidity](../images/aim-by-liquidity.png)

| AIM tercile (2012 value traded) | Log value traded | Log Amihud | Log volatility | Zero-return share |
|---|---|---|---|---|
| Least liquid | +0.237 (0.213) | −0.290 (0.283) | −0.018 (0.084) | −0.060 (0.033) |
| Middle | +0.032 (0.173) | −0.004 (0.200) | −0.053 (0.096) | −0.020 (0.036) |
| Most liquid | −0.459 (0.210) | +0.405 (0.228) | −0.075 (0.068) | +0.015 (0.014) |

*Table 8. Difference in differences by liquidity tercile within AIM, against all main-market
companies.*

The cost argument predicts the largest response where the tax was the largest share of the cost of
trading, in the most liquid AIM third. A round trip there cost about 1.5% in spread plus 0.5% duty,
so the duty was a quarter of it. In the least liquid third, the duty was about an eighth of 3.8%.

The data say the opposite: the most liquid third's trading fell 37% against the main market, and
the least liquid third's rose 27%. Neither estimate is precise.

- **The fall in the liquid third.** It is significant at 5% only narrowly (t = −2.2), and it is
  one of twelve estimates in the table.
- **The direction.** It fits the other explanation: the larger AIM names of 2012 include the
  resource companies and the 2013 favourites whose trading fell in 2014.

## 9. Momentum

![Momentum](../images/aim-momentum.png)

| Market | Period | Mean (a year) | Newey-West t | Months |
|---|---|---|---|---|
| AIM | Jan 2010-Apr 2014 | 16.7% | 2.1 | 52 |
| AIM | May 2014-Dec 2018 | 15.7% | 1.9 | 56 |
| Main market | Jan 2010-Apr 2014 | 12.8% | 3.1 | 52 |
| Main market | May 2014-Dec 2018 | 8.1% | 2.0 | 56 |
| AIM − main | before | 3.9% | 0.6 | 52 |
| AIM − main | after | 7.6% | 1.0 | 56 |

*Table 9. Equal-weighted 12-1 momentum within each market (top minus bottom third).*

Momentum was profitable in both markets throughout, and larger in AIM, as in most studies of small
companies. Its change after abolition, AIM against the main market, is +1.8% a year with a standard
error of 9.8%.

- **What the test cannot show.** It cannot tell a premium that shrank as arbitrage got cheaper from
  one that grew because it became cheaper to earn. An effect the size of the tax, around 1-2% a
  year for a monthly strategy, is a fifth of one standard error.
- **What it would take.** Four and a half years either side, in a market of 58-63 surviving
  companies, is far too short. A study with the full AIM membership and a longer window would be
  needed.

## 10. Robustness

![Robustness](../images/aim-robustness.png)

| Specification | Log value traded | Log Amihud | Spread | Log volatility | N |
|---|---|---|---|---|---|
| Baseline | −0.064 (0.127) | +0.042 (0.149) | +0.001 (0.001) | −0.049 (0.050) | 11,310 |
| Matched main-market controls | −0.177 (0.184) | +0.185 (0.228) | +0.001 (0.001) | +0.005 (0.064) | 4,542 |
| Without mining and oil | +0.026 (0.126) | −0.042 (0.150) | +0.000 (0.001) | −0.034 (0.055) | 10,507 |
| ISA-clean window | −0.122 (0.092) | +0.148 (0.098) | +0.002 (0.001) | −0.086 (0.057) | 3,847 |
| One year each side | −0.077 (0.093) | +0.135 (0.107) | +0.002 (0.001) | +0.007 (0.052) | 5,771 |
| April 2014 counted as treated | −0.056 (0.124) | +0.040 (0.146) | +0.001 (0.001) | −0.044 (0.049) | 11,550 |
| AIM-specific trend, 2010-2017 | −0.464 (0.123) | +0.413 (0.154) | +0.003 (0.002) | −0.110 (0.063) | 22,796 |
| Announcement instead | +0.045 (0.104) | −0.069 (0.138) | −0.001 (0.001) | +0.057 (0.049) | 5,765 |

*Table 10. Robustness of the difference in differences.*

The estimates for trading lie between −0.18 and +0.03 in six of the seven abolition
specifications, and none is significant.

The seventh adds an AIM-specific linear trend over 2010-2017 and finds a significant fall of 0.46
log points. That specification should not be believed.

- **What the trend fits.** It is fitted mostly to the 2010-2012 survivor catch-up, and the "effect"
  is the failure of that catch-up to continue forever.
- **The general lesson.** It is the same lesson as the synthetic control: designs that extrapolate
  a long pre-period are the most exposed to a survivor sample.

## 11. Checks and limits

**Validation (5 new checks, 52 in all, all pass):**

- **Two-way fixed effects against statsmodels.** Dummy-variable OLS, clustered by company, on an
  unbalanced panel: coefficient and standard error agree to 1.4e-15.
- **Clustered intervals cover.** 1,000 simulated panels with 80 companies, 24 months and AR(1)
  errors (ρ = 0.8): coverage 95.4%, bias +0.003.
- **The event study equals differences of group means** in a balanced panel, to 2.3e-15.
- **The synthetic control finds an exact donor mix** (0.6 and 0.4 on two of twelve donors) to
  2.7e-15.
- **The synthetic control recovers a planted effect** of +0.5 in a three-factor model: +0.509.

**Limits:**

- **Survivor samples on both sides.** Both groups are today's companies, so failures are missing
  from both. The survivor effect is larger in AIM, where failure is common, and it is visible as the
  2010-2012 catch-up. The two-year window avoids it; longer designs do not.
- **A hand-picked treated group.** The 58 AIM companies are those the author could name as AIM
  members throughout 2012-2016, with Yahoo history today. They lean towards AIM's larger and more
  successful names. The full AIM had about 1,100 companies.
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
