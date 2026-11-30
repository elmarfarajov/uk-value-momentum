# ADR 0021: FCA short disclosures, matched by name, read as a lower bound

**Status:** accepted (Day 11)

## Context

The FCA publishes every net short position of 0.5% of a UK company's shares or more, by holder,
in one spreadsheet (`short-positions-daily-update.xlsx`). The version downloaded on 30 November
2026 has one sheet, "Historic Disclosures 10.07.2026". It holds 108,850 disclosures from 31
October 2012 to 9 July 2026, when the new UK regime replaced individual disclosures with figures by
company.

Four problems had to be settled:

- **Matching.** The file identifies issuers by ISIN and legal name. The project's company list
  (today's FTSE 350, from Wikipedia) has common names and tickers, and no free ISIN-to-ticker map
  exists.
- **Zeros.** A company the FCA never lists has no public short, which looks the same as a company
  that failed to match.
- **Duplicates.** The press reported duplicates in the FCA's data.
- **Stale positions.** A holder that winds down may never file the disclosure that ends its
  positions.

## Decision

- **Matching.**
  - Names are normalised: upper case, "&" as AND, punctuation and legal forms (PLC, P.L.C., "public
    limited company", Group, Holdings and so on) removed.
  - A short list of aliases covers the rest (`fca.ALIASES`).
  - Each unmatched operating company was searched for in the FCA's names by hand. The 29 left
    (among them BP, Rank Group, WHSmith) are not there under any spelling, and count as never
    publicly shorted.
- **Cleaning.**
  - Exact duplicate rows are dropped.
  - Where one holder reports two values for one share on one day, the larger is kept.
  - In this file that is 1 and 4 rows.
- **Short interest.**
  - A company's short interest is the sum of the public positions open at a date.
  - A disclosure below 0.5% closes the holder's public position.
  - Short interest is described as a lower bound throughout, because positions of 0.1-0.5% are
    reported to the FCA but not published.
- **Stale positions.** A position never closed by a holder that made no disclosure in any share in
  the file's last year is ended the day after that holder's last disclosure. This affects 46
  positions.
- **Storage.** The file is downloaded by `ukf data fetch` and kept locally only. Reuse is governed by
  the FCA's website terms.

## Consequences

- **The sample is today's FTSE 350.** It misses failed companies that were among the most
  shorted: Carillion reached 25% public short interest.
- **Matching risk.** A matching error would set a shorted company's short interest to zero. The hand
  check makes this unlikely for operating companies, but renamed companies (Lion Finance, formerly
  Bank of Georgia) may be missed.
- **The study cannot be extended on this file.** Individual disclosures end in July 2026. The new
  regime's figures by company would need a new loader.
