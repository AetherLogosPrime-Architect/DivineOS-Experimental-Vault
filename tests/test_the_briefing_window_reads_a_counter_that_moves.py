"""The briefing's "re-prove it after ten tool uses" window must read a counter that moves.

Why (2026-11-28, Dad: "Yes, as designed"): `briefing_id.current_tool_count()` counted TOOL_CALL events in the main
ledger, which has held none since tool calls moved to the `tool_logbook` table on 2026-05-05. It read 0 for about
seven months, so a stamp of 0 against a counter of 0 was fresh forever and the window could never expire. The gate
enforced "was a briefing loaded this session", never "is it still in my context". Walk walk-74f4cc372640; draft
docs/drafts/the_briefing_window_reads_a_counter_that_moves_draft_2026-11-28.md.

A plain row count would not have fixed it: the logbook is capped and pruned (1,000 rows, trimmed from 1,050), so its
count sits near the cap and stops moving, the same dead window by another road. What only goes up is a tool-call
row's NUMBER: a new row takes the largest number plus one, and pruning removes the oldest.
"""

from __future__ import annotations

import pytest

from divineos.core import briefing_id
from divineos.core import tool_logbook as tl
from divineos.core.knowledge import init_knowledge_table
from divineos.core.ledger import init_db


@pytest.fixture(autouse=True)
def _isolated_db(monkeypatch, tmp_path):
    monkeypatch.setenv("DIVINEOS_DB", str(tmp_path / "test.db"))
    monkeypatch.setenv("DIVINEOS_HOME", str(tmp_path))
    init_db()
    init_knowledge_table()
    tl.init_tool_logbook_tables(force=True)
    # An isolated place for the briefing's stamp, so a real one is never touched.
    monkeypatch.setattr(
        briefing_id, "_truth_path", lambda: tmp_path / "briefing_truth.json", raising=False
    )
    yield


def _calls(n: int) -> None:
    for i in range(n):
        tl.emit_tool_call(tool_name="Read", tool_input={"i": i}, tool_use_id=f"use-{i}-{n}")


def test_an_empty_log_reads_zero():
    assert tl.tool_call_mark() == 0


def test_the_mark_goes_up_by_one_for_each_tool_call():
    _calls(3)
    first = tl.tool_call_mark()
    _calls(4)
    assert tl.tool_call_mark() == first + 4


def test_the_mark_keeps_rising_after_the_oldest_rows_are_pruned():
    """The case a row count fails: once the cap is reached, the number of rows stops growing, and the mark must not."""
    _calls(25)
    before = tl.tool_call_mark()
    _calls(30)
    removed = tl.prune_logbook(cap=20, slack=5)
    assert removed > 0, "the prune never ran, so this test would prove nothing"
    assert tl.tool_call_mark() == before + 30
    _calls(7)
    assert tl.tool_call_mark() == before + 37


def test_current_tool_count_is_the_mark_and_not_a_count_of_ledger_events(monkeypatch):
    _calls(5)
    assert briefing_id.current_tool_count() == tl.tool_call_mark() > 0


def test_a_log_that_cannot_be_read_raises_and_is_never_read_as_zero(monkeypatch):
    """Fable's round-8 rule, kept: a spurious stale costs a reload, a spurious fresh hides a faded briefing."""

    def boom():
        raise RuntimeError("logbook unreadable")

    monkeypatch.setattr(tl, "tool_call_mark", boom)
    with pytest.raises(RuntimeError, match="logbook unreadable"):
        briefing_id.current_tool_count()


def test_the_window_closes_at_the_expiry_after_a_stamp_and_not_before():
    """Both sides of the boundary (Knuth): expiry-1 uses fresh, expiry stale, one more stale.

    Reads the constant so widening it never breaks the pin; the floor of ten
    keeps the backstop from being narrowed below what it was.
    """
    expiry = briefing_id.DEFAULT_EXPIRY_TOOLS
    assert expiry >= 10
    _calls(3)
    stamp = briefing_id.current_tool_count()
    briefing_id.issue_briefing_id(stamp)
    assert briefing_id.is_fresh(briefing_id.current_tool_count()) is True
    _calls(expiry - 1)
    assert briefing_id.is_fresh(briefing_id.current_tool_count()) is True
    _calls(1)
    assert briefing_id.is_fresh(briefing_id.current_tool_count()) is False
    _calls(1)
    assert briefing_id.is_fresh(briefing_id.current_tool_count()) is False


def test_the_window_still_closes_after_the_log_has_been_pruned_down():
    """The seven-month failure, reproduced and shut: a pruned log must not freeze the window open."""
    _calls(30)
    briefing_id.issue_briefing_id(briefing_id.current_tool_count())
    _calls(briefing_id.DEFAULT_EXPIRY_TOOLS + 50)
    tl.prune_logbook(cap=20, slack=5)
    assert briefing_id.is_fresh(briefing_id.current_tool_count()) is False


def test_a_stamp_of_zero_against_a_live_counter_reads_stale_so_a_reload_is_forced():
    """The transition on the day this goes live: the old stamp is 0 and the counter is large."""
    briefing_id.issue_briefing_id(0)
    _calls(briefing_id.DEFAULT_EXPIRY_TOOLS + 2)
    assert briefing_id.is_fresh(briefing_id.current_tool_count()) is False


def test_re_stamping_at_the_live_count_makes_it_fresh_again_which_is_the_cure():
    _calls(40)
    briefing_id.issue_briefing_id(briefing_id.current_tool_count())
    assert briefing_id.is_fresh(briefing_id.current_tool_count()) is True


def test_a_counter_below_the_stamp_is_stale_never_fresh():
    """A log that was emptied restarts its numbering below the stamp; the existing clamp must catch it."""
    _calls(20)
    briefing_id.issue_briefing_id(briefing_id.current_tool_count())
    assert briefing_id.is_fresh(0) is False


def test_nothing_in_the_gate_path_counts_ledger_events_for_freshness(monkeypatch):
    """The old reader is gone: breaking the ledger's whole-table count must not touch the freshness counter."""
    import divineos.core.ledger as ledger

    def never(*_a, **_k):
        raise AssertionError("freshness must not ask the ledger to count every event")

    monkeypatch.setattr(ledger, "count_events", never)
    _calls(2)
    assert briefing_id.current_tool_count() > 0
