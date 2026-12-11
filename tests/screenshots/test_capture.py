"""Regenerate the documentation screenshots from real TUI and CLI runs.

Run them with ``make screenshots`` (or
``pytest tests/screenshots -m screenshots --no-cov``). The SVGs are committed
under ``docs/assets/screenshots/`` so the docs site and both READMEs show them
without a build step, and the CI job regenerates them and fails when they
change — a screenshot can never drift from what the code renders.
"""

from __future__ import annotations

from pathlib import Path

import pytest

pytestmark = pytest.mark.screenshots

ASSETS = Path(__file__).resolve().parents[2] / "docs" / "assets" / "screenshots"
TESTS = Path(__file__).resolve().parents[1]


def _write(name: str, svg: str) -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    path = ASSETS / name
    path.write_text(svg, encoding="utf-8")
    assert path.stat().st_size > 500, f"{name} looks empty"


def _render_cli(args: list[str], title: str) -> str:
    """Run a CLI command through a recording Rich console and export the SVG."""
    from rich.console import Console
    from typer.testing import CliRunner

    from distill_align.cli import main as cli

    console = Console(record=True, width=100, force_terminal=True, color_system="truecolor")
    original = cli.console
    cli.console = console
    try:
        result = CliRunner().invoke(cli.app, args)
        assert result.exit_code == 0, result.output
    finally:
        cli.console = original
    return console.export_svg(title=title)


def _test_function_count(path: Path) -> int:
    """Count test functions in a module (parametrisation adds cases, not rows)."""
    count = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.lstrip()
        if stripped.startswith(("def test_", "async def test_")):
            count += 1
    return count


def test_capture_cli_help():
    _write("cli-help.svg", _render_cli(["--help"], "distill-align --help"))


def test_capture_cli_version():
    _write("cli-version.svg", _render_cli(["version"], "distill-align version"))


def test_capture_cli_jobs():
    _write("cli-jobs.svg", _render_cli(["jobs", "list"], "distill-align jobs list"))


def test_capture_suite_inventory():
    """Render the test inventory (real file counts, not hand-written numbers)."""
    from rich.console import Console

    rows = []
    for area in sorted(p for p in TESTS.iterdir() if p.is_dir() and p.name != "__pycache__"):
        files = sorted(area.glob("test_*.py"))
        if not files:
            continue
        rows.append(
            (
                area.name,
                str(len(files)),
                str(sum(_test_function_count(f) for f in files)),
                ", ".join(f.stem.removeprefix("test_") for f in files),
            )
        )

    console = Console(record=True, width=110, force_terminal=True, color_system="truecolor")
    table = _suite_table(rows)
    console.print(table)
    _write("tests-inventory.svg", console.export_svg(title="Distill-Align test suite"))


def _suite_table(rows: list[tuple[str, str, str, str]]):
    from rich.table import Table

    table = Table(title="Test suite inventory", title_style="bold cyan")
    table.add_column("Area", style="cyan", no_wrap=True)
    table.add_column("Files", justify="right")
    table.add_column("Tests", justify="right", style="green")
    table.add_column("Modules", style="dim")
    for area, files, tests, modules in rows:
        table.add_row(area, files, tests, modules)
    return table


async def test_capture_tui_dashboard():
    from distill_align.tui.app import DistillAlignApp

    app = DistillAlignApp()
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        _write("tui-dashboard.svg", app.export_screenshot())


async def test_capture_tui_wizard():
    from distill_align.tui.app import DistillAlignApp
    from distill_align.tui.widgets.wizard import QuickStartWizard

    app = DistillAlignApp()
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        app.push_screen(QuickStartWizard())
        await pilot.pause()
        _write("tui-wizard.svg", app.export_screenshot())


async def test_capture_tui_help_overlay():
    from distill_align.tui.app import DistillAlignApp
    from distill_align.tui.widgets.help_overlay import HelpOverlay

    app = DistillAlignApp()
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        app.push_screen(HelpOverlay())
        await pilot.pause()
        _write("tui-help.svg", app.export_screenshot())
