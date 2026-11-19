"""The docs-review state reaches the DEFAULT briefing (the multiplex panels), not only the retired legacy dashboard.

WHY THIS EXISTS. 2026-11-19: my part 4 put `_row_docs_review` in `core/briefing_dashboard.py` and I called it plugged in.
That dashboard renders only under `divineos briefing --legacy`; the briefing I read each session is the multiplex panels,
so the row was dark where it matters. I had checked the row builder and the row list and never the real default
command. The house met this twice before (`_owed_fixes_panel_content`, `_waiting_on_aletheia_panel_content`) and fixed it
the same way: a panel that reuses the row and changes only the voice.

WHAT IS PINNED, through the real panel builder and the real voice gate:
  * a stale review makes a panel that PASSES the voice gate (the first owed-fixes panel was suppressed by it) and points at
    the way out (`divineos docs-review mark`);
  * a CONTROL: a current review makes no panel, so the quiet state stays quiet and the panel never becomes wallpaper;
  * a tracker that cannot be read speaks, and says that is not the same as a current review;
  * the panel is in the real `build_panels` output for the default context when stale, and absent when current.
"""

from __future__ import annotations

from divineos.core import docs_review_tracker as tracker
from divineos.core import multiplex_panels as mp
from divineos.core.multiplex_voice import check_voice


def _status(stale: bool) -> dict:
    return {
        "stale": stale,
        "age_days": 9.0 if stale else 0.5,
        "churn_count": 30 if stale else 0,
        "churn_files": ["src/divineos/core/a.py", "src/divineos/core/b.py"] if stale else [],
        "last_actor": "aria",
        "last_commit": "abc1234def",
        "reason": "9.0 days since the last review, over the 7 day limit" if stale else "current",
    }


def test_a_stale_review_makes_a_panel_that_passes_the_voice_gate(monkeypatch) -> None:
    monkeypatch.setattr(tracker, "review_status", lambda: _status(stale=True))
    text = mp._docs_review_panel_content()
    assert text is not None
    assert check_voice(text).passed, check_voice(text).summary()
    assert 80 <= len(text) <= 480
    assert "divineos docs-review mark" in text


def test_a_current_review_makes_no_panel(monkeypatch) -> None:
    monkeypatch.setattr(tracker, "review_status", lambda: _status(stale=False))
    assert mp._docs_review_panel_content() is None


def test_an_unreadable_tracker_speaks_and_is_not_called_current(monkeypatch) -> None:
    def boom() -> dict:
        raise OSError("ledger locked")

    monkeypatch.setattr(tracker, "review_status", boom)
    text = mp._docs_review_panel_content()
    assert text is not None
    assert check_voice(text).passed, check_voice(text).summary()
    assert "not the same as" in text


def test_the_panel_is_in_the_real_default_panels_only_when_stale(monkeypatch) -> None:
    monkeypatch.setattr(tracker, "review_status", lambda: _status(stale=True))
    assert "docs_review" in [p.name for p in mp.build_panels("chatting")]
    monkeypatch.setattr(tracker, "review_status", lambda: _status(stale=False))
    assert "docs_review" not in [p.name for p in mp.build_panels("chatting")]
