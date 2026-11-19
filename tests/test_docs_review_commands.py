"""The docs-review tracker has a caller: a command to mark a review, and a briefing row that shows when it is stale.

WHY THIS EXISTS. `core/docs_review_tracker.py` (2026-06-10) records that the docs were reviewed and measures how
far the code has moved since, and its own header says the briefing row and the pre-commit advisory "land
separately". Neither did, so nothing ever called `mark_reviewed` or `review_status`. 2026-11-19: `divineos
docs-review mark|status` and `_row_docs_review` in the briefing are those callers.

WHAT IS PINNED, through the real CLI and the real row builder:
  * never reviewed shows a row (a never-reviewed house is not current);
  * a mark with notes is recorded, and the row then goes quiet (a CONTROL: the row can disappear);
  * a mark with no words of substance is refused and records nothing, so the mark cannot be a clock reset.
"""

from __future__ import annotations

from click.testing import CliRunner

from divineos.cli import cli
from divineos.core import briefing_dashboard as bd
from divineos.core import docs_review_tracker as tracker


def test_never_reviewed_shows_a_row() -> None:
    assert tracker.last_review() is None
    row = bd._row_docs_review()
    assert row is not None
    assert row.stale_count == 1
    assert "docs-review mark" in row.drill_down


def test_a_mark_is_recorded_and_the_row_goes_quiet() -> None:
    result = CliRunner().invoke(
        cli,
        ["docs-review", "mark", "--notes", "read CLAUDE.md and ARCHITECTURE against the hooks"],
    )
    assert result.exit_code == 0, result.output
    last = tracker.last_review()
    assert last is not None and "ARCHITECTURE" in last["notes"]
    assert bd._row_docs_review() is None


def test_a_mark_with_no_words_of_substance_is_refused_and_records_nothing() -> None:
    result = CliRunner().invoke(cli, ["docs-review", "mark", "--notes", "ok"])
    assert result.exit_code != 0
    assert tracker.last_review() is None


def test_status_says_stale_when_never_reviewed() -> None:
    result = CliRunner().invoke(cli, ["docs-review", "status"])
    assert result.exit_code == 0, result.output
    assert "STALE" in result.output
