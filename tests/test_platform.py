from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from ukfactors import cli, explore, paper, reproduce, stats
from ukfactors.data import store


@pytest.fixture
def returns() -> pd.DataFrame:
    rng = np.random.default_rng(3)
    idx = pd.period_range("2000-01", periods=120, freq="M").to_timestamp(how="end").normalize()
    frame = pd.DataFrame(rng.normal(0.005, 0.04, size=(120, 3)), index=idx, columns=["HML", "UMD", "QMJ"])
    frame.iloc[:24, 2] = np.nan  # QMJ starts two years later
    return frame


# --- explore -------------------------------------------------------------------------------


def test_cumulative_starts_where_the_data_start(returns: pd.DataFrame) -> None:
    growth = explore.cumulative(returns)
    assert growth["QMJ"].iloc[:24].isna().all()
    assert growth["QMJ"].iloc[24] == pytest.approx(1 + returns["QMJ"].iloc[24])
    assert growth["HML"].iloc[-1] == pytest.approx(np.prod(1 + returns["HML"]))


def test_summary_matches_the_stats_module(returns: pd.DataFrame) -> None:
    table = explore.summary(returns)
    r = returns["UMD"]
    assert table.loc["UMD", "months"] == 120
    assert table.loc["UMD", "sharpe"] == pytest.approx(np.sqrt(12) * r.mean() / r.std())
    assert table.loc["UMD", "t_nw"] == pytest.approx(stats.nw_tstat(r.to_numpy()))
    assert table.loc["QMJ", "months"] == 96
    assert table.loc["QMJ", "start"] == returns.index[24].strftime("%Y-%m")


def test_rolling_sharpe_is_missing_until_the_window_fills(returns: pd.DataFrame) -> None:
    roll = explore.rolling_sharpe(returns, 36)
    assert roll["HML"].iloc[:35].isna().all()
    window = returns["HML"].iloc[:36]
    assert roll["HML"].iloc[35] == pytest.approx(np.sqrt(12) * window.mean() / window.std())


def test_mix_uses_common_months_and_given_weights(returns: pd.DataFrame) -> None:
    combo = explore.mix(returns, {"HML": 0.5, "QMJ": 0.5, "UMD": 0.0})
    assert len(combo) == 96
    expected = 0.5 * returns["HML"].iloc[24:] + 0.5 * returns["QMJ"].iloc[24:]
    assert np.allclose(combo.to_numpy(), expected.to_numpy())
    with pytest.raises(ValueError):
        explore.mix(returns, {"HML": 0.0})


def test_drawdowns_calendar_window_and_factor_order(returns: pd.DataFrame) -> None:
    dd = explore.drawdowns(returns)
    assert (dd.max() <= 1e-12).all()
    assert dd["UMD"].min() == pytest.approx(-stats.max_drawdown(returns["UMD"].to_numpy()), abs=1e-9)
    cal = explore.calendar(returns["HML"])
    assert list(cal.index) == list(range(2000, 2010))
    assert cal.loc[2003, "return"] == pytest.approx(np.prod(1 + returns["HML"].loc["2003"]) - 1)
    assert len(explore.window(returns, "2005-01-01", "2005-12-31")) == 12
    panel = returns.assign(MKT=0.0, RF_UK=0.0)
    assert list(explore.factors(panel)) == ["MKT", "HML", "UMD", "QMJ"]


# --- reproduce -----------------------------------------------------------------------------


def test_raw_data_flags_changed_and_missing_files(tmp_path: Path) -> None:
    (tmp_path / "a.csv").write_text("1,2\n", encoding="utf-8")
    (tmp_path / "b.csv").write_text("3,4\n", encoding="utf-8")
    store.record("a.csv", "https://example.com/a", tmp_path)
    store.record("b.csv", "https://example.com/b", tmp_path)
    (tmp_path / "b.csv").write_text("changed\n", encoding="utf-8")
    raw = reproduce.raw_data(tmp_path)
    assert raw["a.csv"]["matches_record"] and raw["a.csv"]["present"]
    assert not raw["b.csv"]["matches_record"]
    (tmp_path / "a.csv").unlink()
    assert not reproduce.raw_data(tmp_path)["a.csv"]["present"]


def test_compare_reports_what_differs() -> None:
    old = {
        "raw_data": {"a": {"sha256": "1"}, "b": {"sha256": "2"}},
        "outputs": {"x.png": "9", "y.png": "8"},
        "environment": {"ukfactors": "0.14.0"},
    }
    new = {
        "raw_data": {"a": {"sha256": "1", "matches_record": True}, "c": {"sha256": "3"}},
        "outputs": {"x.png": "7"},
        "environment": {"ukfactors": "1.0.0"},
    }
    notes = reproduce.compare(old, new)
    assert "raw file b is missing" in notes and "raw file c is new" in notes
    assert "output x.png differs" in notes and "output y.png not produced" in notes
    assert "package version 0.14.0 -> 1.0.0" in notes
    assert reproduce.compare(old, old) == []


def test_environment_and_hashes(tmp_path: Path) -> None:
    env = reproduce.environment()
    assert env["ukfactors"] and env["python"].count(".") == 2
    assert "pandas" in env["libraries"] and env["libraries"]["pandas"]
    (tmp_path / "f.txt").write_text("x", encoding="utf-8")
    hashes = reproduce.hash_files([tmp_path / "f.txt", tmp_path / "missing.txt"], tmp_path)
    assert hashes == {"f.txt": store.sha256(tmp_path / "f.txt")}


def test_analyze_writes_the_summary(use_data: Path, tmp_path: Path) -> None:
    written = reproduce.analyze(tmp_path / "results", reps=50)
    assert [p.name for p in written] == ["factor-summary.csv", "factor-summary.md"]
    table = pd.read_csv(written[0], index_col=0)
    assert {"UMD", "HML", "QMJ"} <= set(table.index)
    assert written[1].read_text(encoding="utf-8").startswith("# UK factor summary")


def test_reproduce_without_data_skips_and_records(no_data: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    manifest = reproduce.run(Path("docs"), fast=True, gallery=False, reps=20)
    status = {s["name"]: s["status"] for s in manifest["steps"]}
    assert status == {"analyze": "skipped", "validate": "ok", "gallery": "skipped"}
    assert manifest["validation"].get("FAIL", 0) == 0
    saved = json.loads((tmp_path / "docs" / "results" / "manifest.json").read_text(encoding="utf-8"))
    assert saved["outputs"] == {"docs/VALIDATION.md": store.sha256(tmp_path / "docs" / "VALIDATION.md")}
    assert (tmp_path / "docs" / "VALIDATION.md").read_text(encoding="utf-8").startswith("# Validation report")


def test_cli_knows_the_platform_commands() -> None:
    parser = cli.build_parser()
    args = parser.parse_args(["reproduce", "--fast", "--no-gallery", "--check", "old.json"])
    assert args.func is cli.cmd_reproduce and args.fast and args.no_gallery and args.check == "old.json"
    assert parser.parse_args(["analyze"]).out == "docs/results"
    assert parser.parse_args(["paper"]).source == "paper/working-paper.md"
    assert parser.parse_args(["dashboard"]).func is cli.cmd_dashboard


# --- paper ---------------------------------------------------------------------------------


def test_front_matter_and_inline_markup() -> None:
    front, body = paper.parse_front(["---", "title: A title", "abstract: one", "  two", "jel: G12", "---", "text"])
    assert front.title == "A title" and front.abstract == "one two" and front.jel == "G12"
    assert body == ["text"]
    html = paper.inline("**b** *i* `c` [t](https://x.org) a < b & c")
    assert "<b>b</b>" in html and "<i>i</i>" in html and "&lt;" in html and "&amp;" in html
    assert 'href="https://x.org"' in html
    assert "<i>" not in paper.inline("2*3*4")  # arithmetic is not emphasis


def test_story_numbers_sections_tables_figures_and_equations(tmp_path: Path) -> None:
    pytest.importorskip("reportlab")
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(4, 2))
    ax.plot([0, 1], [0, 1])
    fig.savefig(tmp_path / "f.png")
    plt.close(fig)
    md = "\n".join(
        [
            "## One",
            "### Sub",
            "Table: t",
            "| a | b |",
            "|---|---|",
            "| 1 | 2 |",
            "![cap](f.png){width=0.5}",
            "$$ x = 1 $$",
            "## Two",
            "## References {-}",
            "Ref one.",
        ]
    )
    paper._fonts()
    _, story, n = paper.build_story(md, tmp_path, 400.0)
    assert (n.section, n.table, n.figure, n.equation) == (2, 1, 1, 1)
    assert len(story) >= 8


def test_render_writes_a_pdf(tmp_path: Path) -> None:
    pytest.importorskip("reportlab")
    src = tmp_path / "p.md"
    body = "---\ntitle: T\nabstract: A\n---\n\n## Intro\n\nText with β and −1.\n\n## References {-}\n\nX (2000).\n"
    src.write_text(body, encoding="utf-8")
    out = paper.render(src, tmp_path / "out" / "p.pdf")
    assert out.read_bytes()[:5] == b"%PDF-"
    assert paper.page_count(out) == 3  # title, contents, body


def test_figure_paths_allow_parentheses_in_captions() -> None:
    md = "![Brexit (-7.2% FTSE 250) and gilts](../docs/images/a.png){width=0.8}\ntext ![not](b.png)\n"
    assert paper.figure_paths(md) == ["../docs/images/a.png"]


def test_the_working_paper_builds() -> None:
    pytest.importorskip("reportlab")
    source = Path(__file__).resolve().parents[1] / "paper" / "working-paper.md"
    if not source.exists():
        pytest.skip("no paper source")
    _, story, n = paper.build_story(source.read_text(encoding="utf-8"), source.parent, 450.0)
    assert n.figure >= 12 and n.table >= 8 and n.section >= 8
    targets = paper.figure_paths(source.read_text(encoding="utf-8"))
    assert len(targets) == n.figure
    for target in targets:
        assert (source.parent / target).exists(), target


# --- dashboard -----------------------------------------------------------------------------


def test_dashboard_runs_on_synthetic_data(use_data: Path) -> None:
    pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file(str(Path(explore.__file__).with_name("dashboard.py")), default_timeout=120)
    app.run()
    assert not app.exception, app.exception
    assert app.title[0].value.startswith("Value and momentum in the UK")
    assert len(app.dataframe) >= 2  # summary and correlations
    app.sidebar.multiselect[0].set_value(["UMD"]).run()
    assert not app.exception


def test_dashboard_without_data_still_shows_the_gallery(no_data: Path) -> None:
    pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file(str(Path(explore.__file__).with_name("dashboard.py")), default_timeout=120)
    app.run()
    assert not app.exception, app.exception
    assert "No raw data" in app.error[0].value
    assert app.selectbox[0].value == 1
