# ADR 0025: One command to rerun everything, a dashboard on the same functions, and a paper typeset from Markdown

**Status:** accepted (Day 15, v1.0.0)

## Context

Fourteen days left 14 notes, 184 charts and 72 validation checks, each made by its own command. A
reader who wants to check a number has to know which command made it and whether the data under
it changed. The project also needs one document that a reader outside it can cite: a working paper.

## Decision

1. **`ukf reproduce` writes a manifest.** It runs `analyze`, `validate` and `gallery` in order and
   writes `docs/results/manifest.json`. The manifest holds:
   - the SHA-256 of every raw file, and whether it matches the hash recorded at download;
   - the SHA-256 of every output;
   - the package, Python and library versions, and the git commit.

   `ukf reproduce --check OLD.json` compares two manifests and names every raw file or output that
   differs. A step whose data is missing is marked skipped, not failed, so the command also runs in
   CI without the licensed files.
2. **The dashboard computes nothing of its own.** `ukfactors.explore` holds the dashboard's
   statistics as plain functions. A validation check holds them to `stats.table` on the same
   returns (difference below 1e-10). The Streamlit app only lays them out. Its cache is keyed by
   the data directory, so changing `UKF_DATA` cannot show stale data.
3. **The paper is Markdown, typeset by reportlab.** Pandoc and LaTeX are not Python dependencies
   and are not on the CI runners. `ukfactors.paper` reads a small Markdown dialect: numbered
   headings, captions, pipe tables, figures, equations and page breaks. It typesets the result
   with booktabs-style tables and a contents page. Every figure is a gallery chart, which a check
   enforces. Eleven of the paper's headline numbers are recomputed from the data by another check.
4. **Optional extras.** `reportlab` and `streamlit` are the `paper` and `dashboard` extras, so the
   core install stays small.

## Consequences

- Any number in the paper traces to a function, a chart and a check. A changed download shows up
  as a hash mismatch, not as a silently different table.
- The typesetter supports only the Markdown the paper uses. A richer document would need Pandoc.
- The paper's prose numbers outside the eleven checked claims are kept in step by hand. Each was
  checked against the daily notes on Day 15.
