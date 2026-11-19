"""The docs-review briefing row says so when it could not read its source, instead of going quiet like a healthy house.

WHY THIS EXISTS. `_row_docs_review()` (core/briefing_dashboard.py) returned None both when the review was current (the
row should be quiet) and when the tracker raised. `scripts/check_failure_shares_empty.py` flagged it on my own part-4 code
the same day (2026-11-19). A broken tracker would have made a never-reviewed house look fine. The same file already shows
the shape to follow: `_row_reply_audit_dark` ("could not check") and the open-PR row ("that is not an empty pile").

WHAT IS PINNED, through the real row builder and the real tracker module:
  * when the tracker raises, a row is returned and its area says it could not check;
  * a CONTROL: a current review is still quiet (the new branch must not have made the quiet state noisy);
  * the stale case still returns the stale row, unchanged.
"""

from __future__ import annotations

from divineos.core import briefing_dashboard as bd
from divineos.core import docs_review_tracker as tracker


def _status(stale: bool) -> dict:
    return {
        "stale": stale,
        "age_days": 9.0 if stale else 0.5,
        "churn_count": 30 if stale else 0,
        "churn_files": ["src/divineos/core/a.py", "src/divineos/core/b.py"] if stale else [],
        "last_actor": "aria",
        "last_commit": "abc1234def",
        "reason": "9.0d since last review (> 7.0d)" if stale else "current",
    }


def test_a_tracker_that_raises_gives_a_could_not_check_row(monkeypatch) -> None:
    def boom() -> dict:
        raise OSError("ledger locked")

    monkeypatch.setattr(tracker, "review_status", boom)
    row = bd._row_docs_review()
    assert row is not None
    assert "could not check" in row.area
    assert row.stale_count == 1
    assert (
        "OSError" in row.detail and "not" in row.detail
    )  # names the exception, says it is not a clean bill


def test_a_current_review_is_still_quiet(monkeypatch) -> None:
    monkeypatch.setattr(tracker, "review_status", lambda: _status(stale=False))
    assert bd._row_docs_review() is None


def test_a_stale_review_still_returns_the_stale_row(monkeypatch) -> None:
    monkeypatch.setattr(tracker, "review_status", lambda: _status(stale=True))
    row = bd._row_docs_review()
    assert row is not None and row.area == "Docs review"
    assert "could not check" not in row.area
