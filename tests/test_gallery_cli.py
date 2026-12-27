from __future__ import annotations

from pathlib import Path

import pytest

from ukfactors import cli, gallery, ml
from ukfactors.validation import run_validation, to_markdown


def test_gallery_registry_is_complete_and_unique() -> None:
    items = gallery.items()
    assert len(items) == 184
    assert len({i.filename for i in items}) == len(items)
    assert all(i.day in gallery.DAYS for i in items)
    assert all(i.filename.endswith(".png") and i.title and i.description for i in items)


def test_gallery_markdown_links_every_image() -> None:
    md = gallery.markdown()
    assert md.startswith("# Gallery")
    for item in gallery.items():
        assert f"(images/{item.filename})" in md


def test_gallery_skips_without_data(no_data: Path, capsys: pytest.CaptureFixture[str]) -> None:
    offline = {i.filename for i in gallery.items() if not i.requires}  # simulations need no data
    assert {p.name for p in gallery.build(no_data / "out")} == offline
    assert "skipped long-history.png" in capsys.readouterr().out


def test_every_chart_draws_from_synthetic_data(use_data: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from ukfactors.gallery import (
        aimduty,
        costs,
        crashes,
        deepdive,
        foundation,
        learning,
        pricing,
        quality,
        rigour,
        shockwaves,
        shortsellers,
        trend,
        valuedecade,
    )

    monkeypatch.setattr(trend, "DRAWS", 20)
    monkeypatch.setattr(valuedecade, "DRAWS", 20)
    monkeypatch.setattr(quality, "DRAWS", 20)
    monkeypatch.setattr(costs, "SIM_DAYS", 400)
    monkeypatch.setattr(shortsellers, "DRAWS", 10)
    monkeypatch.setattr(shockwaves, "DRAWS", 20)
    monkeypatch.setattr(shockwaves, "STEP", 100)
    monkeypatch.setattr(rigour, "REPS", 50)
    monkeypatch.setattr(learning, "SETTINGS", ml.Settings(trees=20, rounds=(30,), nn_seeds=1, folds=3, first_test=2004))
    caches = [foundation._panel, deepdive._ports] + [
        getattr(trend, n) for n in dir(trend) if hasattr(getattr(trend, n), "cache_clear")
    ]
    caches += [getattr(valuedecade, n) for n in dir(valuedecade) if hasattr(getattr(valuedecade, n), "cache_clear")]
    caches += [getattr(quality, n) for n in dir(quality) if hasattr(getattr(quality, n), "cache_clear")]
    caches += [getattr(crashes, n) for n in dir(crashes) if hasattr(getattr(crashes, n), "cache_clear")]
    caches += [getattr(pricing, n) for n in dir(pricing) if hasattr(getattr(pricing, n), "cache_clear")]
    caches += [getattr(costs, n) for n in dir(costs) if hasattr(getattr(costs, n), "cache_clear")]
    caches += [getattr(aimduty, n) for n in dir(aimduty) if hasattr(getattr(aimduty, n), "cache_clear")]
    caches += [getattr(shortsellers, n) for n in dir(shortsellers) if hasattr(getattr(shortsellers, n), "cache_clear")]
    caches += [getattr(shockwaves, n) for n in dir(shockwaves) if hasattr(getattr(shockwaves, n), "cache_clear")]
    caches += [getattr(learning, n) for n in dir(learning) if hasattr(getattr(learning, n), "cache_clear")]
    caches += [getattr(rigour, n) for n in dir(rigour) if hasattr(getattr(rigour, n), "cache_clear")]
    for cached in caches:
        cached.cache_clear()
    written = gallery.build(tmp_path)
    for cached in caches:
        cached.cache_clear()
    assert len(written) == 184
    assert all(p.stat().st_size > 20_000 for p in written)


def test_validation_without_data_skips_rather_than_fails(no_data: Path) -> None:
    results = run_validation(fast=True)
    assert set(results["status"]) <= {"PASS", "SKIP"}
    assert (results["status"] == "SKIP").sum() == 11  # nine data checks, plus raw records and paper numbers
    assert (results["status"] == "PASS").sum() == 66
    md = to_markdown(results)
    assert md.count("\n") == len(results) + 1


def test_validation_with_synthetic_data_runs_the_data_checks(use_data: Path) -> None:
    results = run_validation(fast=True).set_index("check")
    assert results.loc["AQR converted to sterling", "status"] == "PASS"
    assert results.loc["Two sources agree on momentum", "status"] == "PASS"
    assert results.loc["Exeter's factors are their portfolios", "status"] == "PASS"
    assert results.loc["Exeter market reproduces the published table", "status"] in {"PASS", "FAIL"}  # synthetic numbers


def test_cli_parser() -> None:
    args = cli.build_parser().parse_args(["validate", "--fast", "--out", "x.md"])
    assert args.fast and args.out == "x.md" and args.func is cli.cmd_validate
    with pytest.raises(SystemExit):
        cli.build_parser().parse_args(["data", "delete"])


def test_cli_data_list_without_data(no_data: Path, capsys: pytest.CaptureFixture[str]) -> None:
    cli.main(["data", "list"])
    assert "nothing stored" in capsys.readouterr().out


def test_cli_validate_writes_the_report(no_data: Path, tmp_path: Path) -> None:
    out = tmp_path / "VALIDATION.md"
    cli.main(["validate", "--fast", "--out", str(out)])
    text = out.read_text(encoding="utf-8")
    assert text.startswith("# Validation report") and "SKIP" in text and "FAIL" not in text


def test_cli_stats(use_data: Path, capsys: pytest.CaptureFixture[str]) -> None:
    cli.main(["stats", "--reps", "50"])
    out = capsys.readouterr().out
    assert "VAL" in out and "EX_UMD" in out and "sharpe" in out
