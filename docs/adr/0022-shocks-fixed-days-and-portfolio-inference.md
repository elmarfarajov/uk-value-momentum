# ADR 0022: Shock studies with fixed event days, pre-event exposures and portfolio inference

**Status:** accepted (Day 12)

## Context

The Brexit vote, the pandemic and the 2022 gilt crisis are the largest UK shocks in the daily data.
Studying them invites four errors:

- choosing event days or windows after seeing the results;
- describing exposures with data from after the event;
- treating companies that share one event day as independent observations;
- letting one extreme day set a rolling beta for a year.

## Decision

- **Event days** are fixed in `shocks.EVENTS`: the first London session that could trade on the news.
  Six window lengths are always reported together.
- **Exposures** (betas, portfolio weights, market models) use data up to the month end or the
  estimation window before the event. The one exception, betas from the year after the Brexit
  vote, is labelled hindsight and used for comparison only.
- **Inference** uses a portfolio's own time series and the empirical distribution of same-length
  windows more than 60 days from every event. Cross-sectional t-tests are not used: on real UK
  data they reject a true null 18-25% of the time at the 5% level.
- **Rolling betas** leave out each event day and the day after.
- **Sterling** is the Federal Reserve's noon New York rate, half an hour after London's close. All
  series are put on the days common to both markets.
- **Foreign revenue** is not freely available, so a company's sterling beta stands in for it.

## Consequences

- The sample is today's FTSE 350 operating companies. Companies that failed after a shock are
  missing, so rebounds of losers are likely to be overstated.
- The smallest possible empirical p-value is 0.002 (about 500 placebo windows).
- Placebo windows exclude the most volatile months, so p-values compare events with calmer days.
