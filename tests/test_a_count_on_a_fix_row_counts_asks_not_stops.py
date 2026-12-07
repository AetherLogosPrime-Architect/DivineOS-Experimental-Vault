"""A count on a structural-fix row counts how many times it was asked for, never how many stops read it.

2026-12-07: a row reached "asked 23 times and nothing has shipped", and that pressure note was acted on.
The stop hook files every `owed:` line from every reflection note since his last message on every
stop, retries included, and the tracker adds one to a row's count each time the same text arrives. So
one line in one note was counted again on every stop. Measured: 22 rows with a count of 5 or more, all
of the reflection kind, two with identical stamp patterns, stamps 16 and 20 seconds apart.

The pairs are the point. "Two stops over one note leave the count at 1" alone is satisfied by a counter
that never counts, so each is paired with the case where a second, different note really does raise it.
"""

from __future__ import annotations

import json

import pytest

from divineos.core import reflection_room as room
from divineos.core import structural_fix_tracker as sft


@pytest.fixture
def psf_home(tmp_path, monkeypatch):
    monkeypatch.setattr(sft, "marker_path", lambda name: tmp_path / name)
    return tmp_path


def _rows(psf_home):
    return json.loads((psf_home / "pending_structural_fixes.json").read_text(encoding="utf-8"))


def test_the_same_source_read_twice_counts_once(psf_home):
    sft.record_pending_fix("bring the alive-check over", source_id="note-a")
    sft.record_pending_fix("bring the alive-check over", source_id="note-a")
    assert _rows(psf_home)[0]["occurrences"] == 1


def test_a_different_source_naming_the_same_fix_is_another_ask(psf_home):
    sft.record_pending_fix("bring the alive-check over", source_id="note-a")
    sft.record_pending_fix("bring the alive-check over", source_id="note-b")
    sft.record_pending_fix("bring the alive-check over", source_id="note-b")
    assert _rows(psf_home)[0]["occurrences"] == 2


def test_a_caller_that_passes_no_source_still_adds_one_each_time(psf_home):
    # Characterization: every other filing surface keeps the behaviour it had.
    sft.record_pending_fix("a fix from some other surface")
    sft.record_pending_fix("a fix from some other surface")
    assert _rows(psf_home)[0]["occurrences"] == 2


def test_a_row_filed_before_sources_existed_keeps_its_count_and_gains_a_source(psf_home):
    (psf_home / "pending_structural_fixes.json").write_text(
        json.dumps(
            [
                {
                    "id": "psf-old",
                    "created_at": 1.0,
                    "content_excerpt": "an old row",
                    "status": "pending",
                    "occurrences": 7,
                    "stamps": [1.0],
                }
            ]
        ),
        encoding="utf-8",
    )
    sft.record_pending_fix("an old row", source_id="note-a")
    sft.record_pending_fix("an old row", source_id="note-a")
    assert _rows(psf_home)[0]["occurrences"] == 8


def test_two_stops_over_one_note_leave_the_count_at_one(psf_home):
    note = "[goal hook] the gate refused. owed: say the goal command alone"
    for _ in range(2):  # two stops, same note
        room.file_owed(room.owed_by_source("", [note]), [])
    assert _rows(psf_home)[0]["occurrences"] == 1


def test_a_second_different_note_with_the_same_owed_line_is_a_real_second_ask(psf_home):
    first = "[goal hook] the gate refused. owed: say the goal command alone"
    second = "[goal hook] refused again today. owed: say the goal command alone"
    for _ in range(3):  # three stops over both notes
        room.file_owed(room.owed_by_source("", [first, second]), [])
    assert _rows(psf_home)[0]["occurrences"] == 2


def test_the_replys_own_reflection_is_a_source_too_and_is_stable_across_stops(psf_home):
    reply = "work\n\n## REFLECTION\n[x] it broke. owed: add the missing check"
    for _ in range(2):
        room.file_owed(room.owed_by_source(reply, []), [])
    assert _rows(psf_home)[0]["occurrences"] == 1


def test_the_same_owed_line_written_twice_in_one_note_counts_once(psf_home):
    # The walk's boundary case: two pairs, one source.
    note = "[x] broke. owed: fix the door. [y] broke too. owed: fix the door"
    room.file_owed(room.owed_by_source("", [note]), [])
    assert _rows(psf_home)[0]["occurrences"] == 1


def test_a_note_differing_only_in_whitespace_is_the_same_source(psf_home):
    room.file_owed(room.owed_by_source("", ["[x] broke.  owed: fix the door"]), [])
    room.file_owed(room.owed_by_source("", ["[x]  broke. owed: fix the door"]), [])
    assert _rows(psf_home)[0]["occurrences"] == 1


def test_the_real_hook_run_twice_over_one_note_leaves_the_count_at_one(
    psf_home, tmp_path, monkeypatch
):
    """The production path (the walk's Breaker finding): the hook script's own main, run on every stop,
    over a transcript shaped like a real one, with one filed note carrying one owed line."""
    import importlib.util
    import io
    from pathlib import Path

    monkeypatch.setenv("DIVINEOS_HOME", str(tmp_path))
    records = [
        {
            "type": "user",
            "timestamp": "2026-12-07T10:00:00.000Z",
            "message": {"role": "user", "content": "fix the door"},
        },
        {
            "type": "assistant",
            "timestamp": "2026-12-07T10:01:00.000Z",
            "message": {"content": [{"type": "tool_use", "name": "Bash"}]},
        },
        {
            "type": "user",
            "timestamp": "2026-12-07T10:02:00.000Z",
            "message": {
                "content": [
                    {
                        "type": "tool_result",
                        "is_error": True,
                        "content": "PreToolUse:Edit hook error: [bash .claude/hooks/work-item-doorman.sh]: refused",
                    }
                ]
            },
        },
        {
            "type": "assistant",
            "timestamp": "2026-12-07T10:03:00.000Z",
            "message": {"content": [{"type": "text", "text": "Done."}]},
        },
    ]
    transcript = tmp_path / "t.jsonl"
    transcript.write_text("\n".join(json.dumps(r) for r in records), encoding="utf-8")
    room.file_note(
        "work-item-doorman stopped me. owed: the door should say what opens it",
        ts="2026-12-07T10:02:30.000Z",
    )

    hook_path = (
        Path(__file__).resolve().parents[1] / ".claude" / "hooks" / "reflection_room_stop.py"
    )
    spec = importlib.util.spec_from_file_location("reflection_room_stop_under_test", hook_path)
    hook = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hook)

    for _ in range(3):  # three stops
        monkeypatch.setattr(
            "sys.stdin", io.StringIO(json.dumps({"transcript_path": str(transcript)}))
        )
        hook.main()
    rows = _rows(psf_home)
    assert [r["content_excerpt"] for r in rows] == ["the door should say what opens it"]
    assert rows[0]["occurrences"] == 1


def test_an_owed_line_still_reaches_the_tracker_at_all(psf_home):
    # The control that proves the instrument can find a case it should find.
    room.file_owed(room.owed_by_source("", ["[x] it broke. owed: build the thing"]), [])
    assert [r["content_excerpt"] for r in _rows(psf_home)] == ["build the thing"]
