# ADR 0020: The AIM experiment on survivor samples, judged on short windows

**Status:** accepted (Day 10); amended in v0.12.1 (groups from the Exchange's lists)

## Context

The 2014 abolition of stamp duty on AIM shares is a natural experiment: AIM is treated, the main
market is not. A clean study needs every company on AIM and on the main market in 2012-2016,
including those that later failed, were taken over or moved market. No free source has that.

- **The constituent lists are today's.** Wikipedia lists only today's FTSE 350. The London Stock
  Exchange's monthly list of all companies survives for 2012-2016 only as Wayback Machine copies,
  with names but no tickers.
- **Yahoo's histories are survivors.** Yahoo prices only companies still listed, and drops the
  history of many that were taken over.

## Decision

- **Treated group.** Operating companies on AIM in all five of the Exchange's lists (January 2012,
  December 2012, February 2014, February 2015, October 2016; `ukfactors.data.lse`).
  - Each ticker in `yahoo.AIM_COMPANIES` carries the names printed in the lists, and a validation
    check confirms each one.
  - 63 tickers pass; Yahoo prices 62 of them in the window.
- **Amendment (v0.12.1).** Day 10 first used a list of 87 tickers written from memory. Checked
  against the lists, only 44 of them passed. Six were main-market companies (among them Next and
  Greggs), and others joined AIM during the window. Every result was recomputed (see the note's
  correction).
- **Control group.** Today's FTSE 350 operating companies, without:
  - investment trusts and other funds;
  - companies whose names appear on AIM in any of the five lists (`yahoo.AIM_ALUMNI`, checked
    by `lse.ever_on_aim`).

  This leaves 181. A matched subset of 35, nearest in 2012 value traded and volatility, is
  reported alongside.
- **Main estimates.** They use short windows (two years, and one year, either side), where the
  event study shows flat pre-trends.
- **Long-window designs.** The synthetic control fitted on 2010-2013 and a trend-break
  specification are reported, but judged by placebos and not taken as estimates of the effect.
- **What is stored.** The data, monthly measures and daily returns around the dates, are stored
  locally only (`yahoo_aim_event.csv`, `yahoo_aim_daily.csv`).

## Consequences

- **The survivor effect is visible.** AIM's survivors trade 1.17 log points below the main market
  in early 2010 relative to 2012, then catch up. Any design that extrapolates 2010-2012 reads that
  catch-up as an effect: the synthetic control shows a positive gap, and the trend specification a large
  negative one.
- **Placebos over many dates and many donors** are the check that both are artefacts.
- **The treated group leans towards AIM's larger, longer-lived names.** The result says little
  about the smallest AIM companies, where the tax was a small part of a very wide spread.
- **Turnover is value traded, not a share of market value.** Without shares outstanding the
  measure moves with price as well as with trading.
