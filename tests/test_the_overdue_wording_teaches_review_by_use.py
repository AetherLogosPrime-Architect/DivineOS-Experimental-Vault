"""The places a reader is taught from say a pre-registration review falls due after a named
number of uses, never that it is set by a date (Dad 2026-10-16, refined 2026-11-09).

#865 fixed the skill pages and CLAUDE.md. The help text of ``prereg overdue`` and the loadout
generator line (and so LOADOUT.md) still said "whose review date has passed". The wording must
also stay true: a row filed without a count is still due by its date (store.py), so the line says
both, uses first. A last test pins that the listing path still runs the same way.
"""

from pathlib import Path

from click.testing import CliRunner

ROOT = Path(__file__).resolve().parents[1]
OLD = "review date has passed"


def _overdue_help() -> str:
    from divineos.cli import cli

    result = CliRunner().invoke(cli, ["prereg", "overdue", "--help"])
    assert result.exit_code == 0, result.output
    return " ".join(result.output.split())


def test_the_overdue_help_text_teaches_uses_first_and_does_not_say_a_review_date_passed():
    text = _overdue_help()
    assert OLD not in text
    assert "named number of uses" in text


def test_the_overdue_help_text_stays_true_for_older_rows_filed_without_a_count():
    assert "older" in _overdue_help()


def test_the_loadout_generator_line_teaches_uses_not_a_date():
    from divineos.cli.loadout_commands import _section_active_state

    line = next(ln for ln in _section_active_state().splitlines() if "prereg overdue" in ln)
    assert OLD not in line
    assert "uses" in line


def test_the_generated_loadout_page_carries_the_same_line_as_the_generator():
    from divineos.cli.loadout_commands import _section_active_state

    generated = next(ln for ln in _section_active_state().splitlines() if "prereg overdue" in ln)
    page = (ROOT / "LOADOUT.md").read_text(encoding="utf-8").splitlines()
    assert generated in page, "LOADOUT.md still has an older wording than its generator"


def test_the_overdue_listing_path_still_runs_with_nothing_overdue(monkeypatch):
    from divineos.cli import cli
    from divineos.core import pre_registrations

    monkeypatch.setattr(pre_registrations, "get_overdue_pre_registrations", lambda: [])
    result = CliRunner().invoke(cli, ["prereg", "overdue"])
    assert result.exit_code == 0, result.output
    assert "No overdue pre-registrations" in result.output
