# Value and momentum in the United Kingdom, 1972-2026: executive summary

**Question.** What have the two best-known equity factors, value and momentum, earned in the UK?
Can an investor who pays UK trading costs keep it? And which results survive once every strategy
tried is counted?

**Data.** Survivorship-free UK factor returns from AQR (converted from dollars to sterling) and
Exeter's Xfi Centre, from January 1972. Today's FTSE 350 from Yahoo Finance, used only to compare
against those factors. Public short positions from the FCA, the London Stock Exchange's AIM lists,
and FRED. Everything is free and rebuilt by one command.

## Findings

1. **Momentum is the UK's strongest premium.** AQR's momentum earned 7.2% a year from 1972
   (Sharpe 0.49, Newey-West t = 3.3). The Fama-French-style UMD earned 12.8% from 1987
   (Sharpe 0.83, t = 4.5).
2. **Value is weak on its own and useful in a mix.** Value earned 3.0% a year (Sharpe 0.21) and
   lost money from January 2007 to September 2020. Value and momentum correlate −0.61, and a 50/50
   mix had a Sharpe ratio of 0.86.
3. **Momentum crashes when a falling market rebounds.** Its worst month, April 2009, lost 33%.
   Holding it at constant volatility raised UMD's Sharpe ratio from 0.83 to 1.28.
4. **Costs decide it.** After spreads, 0.5% stamp duty and borrowing, momentum's 6.7% gross
   premium on today's FTSE 350 becomes −0.4%. Without stamp duty it would be +1.3%.
5. **Removing the tax did not raise trading.** When stamp duty on AIM shares was abolished in
   2014, AIM value traded did not rise relative to the main market.
6. **Machine learning adds little.** No model beats a three-signal linear model in out-of-sample
   R-squared. After costs only a random forest keeps an edge (net Sharpe 0.88).
7. **Few results survive the search.** Of 104 strategies tested, 33 have |t| above 1.96 and 15
   survive a Holm correction. Simple equal-weight or risk-parity mixes beat optimised ones out of
   sample.

## Limits

- Stock-level results use survivors, and the bias is measured each time.
- There are no free UK book values.
- Spreads are estimated, not quoted.
- Each macro shock is a single observation.

## Where to look

- Working paper: [paper/uk-value-momentum-working-paper.pdf](../paper/uk-value-momentum-working-paper.pdf)
  (30 pages, 20 figures, 9 tables).
- The twelve key charts: [KEY-FIGURES.md](KEY-FIGURES.md).
- Run it: `ukf reproduce`, then `ukf dashboard`.
- Checks: 77 validation checks in [VALIDATION.md](VALIDATION.md).
