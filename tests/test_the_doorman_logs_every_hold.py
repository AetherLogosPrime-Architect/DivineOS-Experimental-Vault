"""The doorman records every hold it makes, so the house can say how often it refuses, on what, and how large.

2026-12-09. The door could say how often it was BYPASSED and never how often it REFUSED. The only count of
refusals was scraped from one session transcript (283 holds, 4 of them comment-only), one instrument over one
session. Aether's cold read of the proportion draft: a gate that cannot say how often it fires cannot be tuned.
Walk walk-de7b96ab8e69 (the first walk opened with the Breaker already seated by the new rule).

What it must not do: slow or stop the door. Writing the row is fail-soft and a failed write is counted where it
can be seen, because a recorder that silently never writes reads as a quiet door. The count is a FLOOR, never an
exact number (Godel): a crash before the write leaves no row.
"""

from __future__ import annotations

import time

import pytest
from click.testing import CliRunner

from divineos.cli import cli
from divineos.core import work_item_doorman as door

HELD = door.Decision(door.State.HELD, "held", item_id="wi-test-1", missing=("rough draft",))


def _edit(path="src/divineos/core/x.py", old="a\n", new="a\nb\nc\n"):
    return {"file_path": path, "old_string": old, "new_string": new}


def test_a_hold_is_recorded_with_what_the_door_already_knows():
    assert door.record_hold("Edit", _edit(), HELD) is True
    s = door.hold_summary()
    assert s is not None and s.total == 1
    assert s.by_decision == {"HELD": 1}
    assert s.by_place == {"src": 1}


def test_an_open_decision_is_not_a_hold_and_writes_nothing():
    assert door.record_hold("Edit", _edit(), door.Decision(door.State.OPEN, "ok")) is False
    assert door.hold_summary().total == 0


@pytest.mark.parametrize(
    "path,place",
    [
        ("tests/test_x.py", "tests"),
        ("src/divineos/core/x.py", "src"),
        (".claude/hooks/h.sh", ".claude"),
        ("docs/drafts/d.md", "docs"),
        ("scripts/s.py", "scripts"),
        ("elsewhere/z.txt", "other"),
    ],
)
def test_the_place_is_read_from_the_path(path, place):
    door.record_hold("Edit", _edit(path=path), HELD)
    assert door.hold_summary().by_place == {place: 1}


def test_size_is_the_lines_of_the_larger_side_and_a_write_counts_its_content():
    door.record_hold("Edit", _edit(old="a\n", new="1\n2\n3\n4\n"), HELD)
    door.record_hold("Write", {"file_path": "docs/x.md", "content": "l1\nl2\n"}, HELD)
    s = door.hold_summary()
    assert s.by_size == {"<=3": 1, "<=10": 1} or s.by_size == {"<=10": 1, "<=3": 1}


def test_a_shell_write_with_no_line_counts_stores_unknown_not_zero():
    door.record_hold("Bash", {"command": "echo hi > docs/x.md"}, HELD)
    assert door.hold_summary().by_size == {"unknown": 1}


def test_the_same_edit_held_twice_is_two_holds_but_one_distinct_pair():
    door.record_hold("Edit", _edit(), HELD)
    door.record_hold("Edit", _edit(), HELD)
    s = door.hold_summary()
    assert s.total == 2 and s.distinct == 1


def test_a_failed_write_never_stops_the_door_and_is_counted_where_it_can_be_seen(monkeypatch):
    def boom():
        raise OSError("store is read-only")

    monkeypatch.setattr(door, "_connect", boom)
    assert door.record_hold("Edit", _edit(), HELD) is False
    monkeypatch.undo()
    s = door.hold_summary()
    assert s is not None and s.failed_writes == 1, "the miss is visible, not a quiet zero"


def test_an_unreadable_store_makes_the_summary_say_so_not_print_zero(monkeypatch):
    def boom():
        raise OSError("cannot read")

    monkeypatch.setattr(door, "_connect", boom)
    assert door.hold_summary() is None


def test_the_hook_entry_records_a_real_hold_without_changing_its_decision(monkeypatch):
    monkeypatch.setattr(door, "decide", lambda *a, **k: HELD)
    import json

    decision = door.gate_from_stdin(
        json.dumps({"tool_name": "Edit", "tool_input": _edit(), "session_id": "s"})
    )
    assert decision is HELD or decision.state == door.State.HELD
    assert door.hold_summary().total == 1


def test_one_write_costs_the_edit_almost_nothing():
    """Carmack, same walk: the claim that logging is cheap is a number."""
    door.record_hold("Edit", _edit(), HELD)  # warm the connection and the schema
    start = time.perf_counter()
    door.record_hold("Edit", _edit(), HELD)
    assert time.perf_counter() - start < 0.25


def test_the_command_prints_plain_counts_and_the_date_of_the_newest_hold():
    door.record_hold("Edit", _edit(), HELD)
    result = CliRunner().invoke(cli, ["work-item", "holds"])
    assert result.exit_code == 0, result.output
    assert "1 hold" in result.output and "at least" in result.output.lower()
    assert "newest" in result.output.lower()


def test_the_command_says_when_it_cannot_read_instead_of_printing_zero(monkeypatch):
    monkeypatch.setattr(door, "hold_summary", lambda: None)
    result = CliRunner().invoke(cli, ["work-item", "holds"])
    assert "could not be read" in result.output
