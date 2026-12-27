"""Command-line interface.

ukf data fetch                       download AQR, Exeter, FRED and Yahoo data into data/raw
ukf data list                        what is stored, with each file's SHA-256
ukf stats                            summary statistics of every UK factor, in sterling
ukf validate --out docs/VALIDATION.md
ukf gallery                          every chart in the documentation
ukf analyze                          the factor summary table, as CSV and Markdown
ukf reproduce [--check OLD.json]     all of the above in order, with a manifest of inputs and outputs
ukf paper                            typeset the working paper (needs the `paper` extra)
ukf dashboard                        the interactive dashboard (needs the `dashboard` extra)
"""

from __future__ import annotations

import argparse
import sys
import warnings
from pathlib import Path


def cmd_data(args: argparse.Namespace) -> None:
    from .data import aqr, exeter, fca, fred, store, yahoo

    if args.action == "fetch":
        aqr.fetch()
        exeter.fetch()
        fred.fetch()
        yahoo.fetch_constituents()
        yahoo.fetch_prices()
        yahoo.fetch_liquidity()
        yahoo.fetch_event()
        yahoo.fetch_daily()
        yahoo.fetch_indices()
        fca.fetch()
    entries = store.manifest()
    if not entries:
        print(f"nothing stored under {store.data_root()}; run `ukf data fetch`")
    for name, entry in sorted(entries.items()):
        print(f"{name:<32} {entry['fetched']}  sha256 {entry['sha256'][:16]}")


def cmd_stats(args: argparse.Namespace) -> None:
    from . import panel, stats

    warnings.filterwarnings("ignore")
    p = panel.build()
    cols = ["VAL", "MOM", "MKT", "SMB", "HML", "HML_DEVIL", "UMD", "QMJ", "EX_RMRF", "EX_SMB", "EX_HML", "EX_UMD"]
    table = stats.table(p[cols], reps=args.reps)
    shown = table[["start", "end", "months", "mean", "vol", "sharpe", "t_nw", "sharpe_lo", "sharpe_hi", "skew", "max_drawdown"]]
    print(shown.round(3).to_string())


def cmd_validate(args: argparse.Namespace) -> None:
    from .validation import report, run_validation, to_markdown

    warnings.filterwarnings("ignore")
    results = run_validation(fast=args.fast)
    print(to_markdown(results))
    if args.out:
        Path(args.out).write_text(report(results), encoding="utf-8")
    if (results["status"] == "FAIL").any():
        sys.exit(1)


def cmd_analyze(args: argparse.Namespace) -> None:
    from . import reproduce

    warnings.filterwarnings("ignore")
    for path in reproduce.analyze(Path(args.out), reps=args.reps):
        print(f"wrote {path}")


def cmd_reproduce(args: argparse.Namespace) -> None:
    import json

    from . import reproduce

    manifest = reproduce.run(Path(args.docs), fast=args.fast, gallery=not args.no_gallery, reps=args.reps)
    for step in manifest["steps"]:
        extra = f" ({step['detail']})" if step["detail"] else ""
        print(f"{step['name']:<10} {step['status']:<8} {step['seconds']:>8.1f}s  {len(step['outputs'])} files{extra}")
    raw = manifest["raw_data"]
    stale = [n for n, e in raw.items() if not e["matches_record"]]
    print(f"raw data: {len(raw)} recorded files, {len(stale)} not matching their download record")
    print(f"manifest: {Path(args.docs) / 'results' / 'manifest.json'}")
    if args.check:
        notes = reproduce.compare(json.loads(Path(args.check).read_text(encoding="utf-8")), manifest)
        print("identical to " + args.check if not notes else "\n".join(f"  {n}" for n in notes))
    if any(s["status"] == "failed" for s in manifest["steps"]):
        sys.exit(1)


def cmd_paper(args: argparse.Namespace) -> None:
    from . import paper

    out = paper.render(Path(args.source), Path(args.out))
    print(f"wrote {out} ({paper.page_count(out)} pages)")


def cmd_dashboard(args: argparse.Namespace) -> None:  # pragma: no cover - starts a server
    import subprocess

    app = Path(__file__).resolve().parent / "dashboard.py"
    subprocess.run([sys.executable, "-m", "streamlit", "run", str(app)], check=False)


def cmd_gallery(args: argparse.Namespace) -> None:
    from . import gallery

    warnings.filterwarnings("ignore")
    written = gallery.build(args.out, only=args.only)
    if args.only is None:
        Path("docs").mkdir(exist_ok=True)
        Path("docs/GALLERY.md").write_text(gallery.markdown() + "\n", encoding="utf-8")
    print(f"{len(written)} charts written to {args.out}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ukf", description="Value and momentum in the UK stock market, 1972-2026.")
    sub = parser.add_subparsers(dest="command", required=True)
    data = sub.add_parser("data", help="download the raw data, or list what is stored")
    data.add_argument("action", choices=["fetch", "list"])
    data.set_defaults(func=cmd_data)
    st = sub.add_parser("stats", help="summary statistics of every UK factor")
    st.add_argument("--reps", type=int, default=1000, help="bootstrap replications for the Sharpe intervals")
    st.set_defaults(func=cmd_stats)
    validate = sub.add_parser("validate", help="run the validation suite")
    validate.add_argument("--out", default=None)
    validate.add_argument("--fast", action="store_true")
    validate.set_defaults(func=cmd_validate)
    charts = sub.add_parser("gallery", help="redraw the documentation's charts")
    charts.add_argument("--out", default="docs/images")
    charts.add_argument("--only", default=None)
    charts.set_defaults(func=cmd_gallery)
    an = sub.add_parser("analyze", help="write the factor summary table to docs/results")
    an.add_argument("--out", default="docs/results")
    an.add_argument("--reps", type=int, default=1000)
    an.set_defaults(func=cmd_analyze)
    rep = sub.add_parser("reproduce", help="analyze, validate and redraw everything, then write a manifest")
    rep.add_argument("--docs", default="docs")
    rep.add_argument("--fast", action="store_true", help="the quick validation suite")
    rep.add_argument("--no-gallery", action="store_true", help="skip redrawing the charts")
    rep.add_argument("--reps", type=int, default=1000)
    rep.add_argument("--check", default=None, help="an earlier manifest.json to compare with")
    rep.set_defaults(func=cmd_reproduce)
    pp = sub.add_parser("paper", help="typeset the working paper as a PDF (needs reportlab)")
    pp.add_argument("--source", default="paper/working-paper.md")
    pp.add_argument("--out", default="paper/uk-value-momentum-working-paper.pdf")
    pp.set_defaults(func=cmd_paper)
    db = sub.add_parser("dashboard", help="open the interactive dashboard (needs streamlit)")
    db.set_defaults(func=cmd_dashboard)
    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
