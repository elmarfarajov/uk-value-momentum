# ADR 0020: The AIM experiment on hand-picked survivor samples, judged on short windows

**Status:** accepted (Day 10)

## Context

The 2014 abolition of stamp duty on AIM shares is a natural experiment: AIM is treated, the main
market is not. A clean study needs every company on AIM and on the main market in 2012-2016,
including those that later failed, were taken over or moved market. No free source has that.

- **The constituent lists are today's.** Wikipedia lists only today's FTSE 350, and there is no
  free list of AIM members in 2014.
- **Yahoo's histories are survivors.** Yahoo prices only companies still listed, and drops the
  history of many that were taken over.

## Decision

- **Treated group.** A hand-picked list of 87 companies known to have been on AIM throughout
  2012-2016 (`yahoo.AIM_TICKERS`). The 58 with at least 55 months of Yahoo data in 2012-2016 are
  kept.
- **Control group.** Today's FTSE 350 operating companies, without:
  - investment trusts and other funds;
  - companies that were on AIM in 2012-2016 (`yahoo.AIM_ALUMNI`).
  
  This leaves 184. A matched subset of 40, nearest in 2012 value traded and volatility, is
  reported alongside.
- **Main estimates.** They use short windows (two years, and one year, either side), where the
  event study shows flat pre-trends.
- **Long-window designs.** The synthetic control fitted on 2010-2013 and a trend-break
  specification are reported, but judged by placebos and not taken as estimates of the effect.
- **What is stored.** The data, monthly measures and daily returns around the dates, are stored
  locally only (`yahoo_aim_event.csv`, `yahoo_aim_daily.csv`).

## Consequences

- **The survivor effect is visible.** AIM's survivors trade 1.16 log points below the main market
  in early 2010 relative to 2012, then catch up. Any design that extrapolates 2010-2012 reads that
  catch-up as an effect: the synthetic control shows a large positive gap, and the trend
  specification a large negative one.
- **Placebos over many dates and many donors** are the check that both are artefacts.
- **The treated group leans towards AIM's larger, longer-lived names.** The result says little
  about the smallest AIM companies, where the tax was a small part of a very wide spread.
- **Turnover is value traded, not a share of market value.** Without shares outstanding the
  measure moves with price as well as with trading.
