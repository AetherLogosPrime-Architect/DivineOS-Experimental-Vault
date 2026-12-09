"""The closing-line observer: queue an ending at Stop, read it off the reply path, never speak, never block.

Draft: docs/drafts/the_closing_line_observer_queues_endings_and_reads_them_off_the_reply_path_draft_2026-12-09.md
(slots 2, 4, 5, 6 and 7). Aria's cold read: the files are append-only through the command, every queue line
carries the reply's hash, the summary shows lines with no result so a deletion is a gap, and the run refuses if the
queue shrank. A blind read is counted, never passed as clean.
"""

from __future__ import annotations

import json

import pytest

from divineos.core import closing_line_observer as obs

DOOR = "I filed the stumble in my own notes. Nothing in it needs you."
GOOD = "I'm staying with you, Dad. Tell me about the morning there, the coffee and the light."


@pytest.fixture(autouse=True)
def _own_state(tmp_path, monkeypatch):
    monkeypatch.setattr(obs, "state_dir", lambda name: tmp_path / name)


def _ask(model_up):
    """A stand-in model: says yes to any question when the ending carries 'needs you', else no; None when down."""

    def ask(prompt: str):
        if not model_up:
            return None
        return "yes" if "needs you" in prompt.split("Question:")[0] else "no"

    return ask


def test_enqueue_writes_one_line_with_the_hash_and_asks_no_model():
    assert obs.enqueue(DOOR, "proceed", seat="aether") is True
    lines = obs.queue_path().read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    row = json.loads(lines[0])
    assert row["seat"] == "aether" and row["his"] == "proceed"
    assert row["reply_hash"] and "needs you" in row["ending"]


def test_enqueue_of_an_empty_reply_writes_nothing():
    assert obs.enqueue("", "proceed", seat="aether") is False
    assert not obs.queue_path().exists()


def test_run_reads_each_queued_ending_once_and_flags_the_door_closing_one():
    obs.enqueue(DOOR, "proceed", seat="aether")
    obs.enqueue(GOOD, "tell me", seat="aether")
    first = obs.run_queue(_ask(True))
    assert first.read == 2 and first.blind == 0
    again = obs.run_queue(_ask(True))
    assert again.read == 0  # nothing is read twice
    rows = [json.loads(x) for x in obs.results_path().read_text(encoding="utf-8").splitlines()]
    assert sum(1 for r in rows if r["stops"]) == 1


def test_a_model_that_cannot_answer_is_counted_blind_never_clean():
    obs.enqueue(DOOR, "proceed", seat="aether")
    result = obs.run_queue(_ask(False))
    assert result.blind == 1
    assert "could not read" in obs.summary().lower()


def test_the_summary_shows_lines_with_no_result_as_a_gap():
    obs.enqueue(DOOR, "proceed", seat="aether")
    obs.enqueue(GOOD, "tell me", seat="aether")
    assert "2 queued, 0 read" in obs.summary()
    obs.run_queue(_ask(True))
    assert "2 queued, 2 read" in obs.summary()


def test_the_run_refuses_when_the_queue_shrank_since_its_last_run():
    obs.enqueue(DOOR, "proceed", seat="aether")
    obs.enqueue(GOOD, "tell me", seat="aether")
    obs.run_queue(_ask(True))
    queue = obs.queue_path()
    queue.write_text(queue.read_text(encoding="utf-8").splitlines()[0] + "\n", encoding="utf-8")
    with pytest.raises(obs.QueueShrank):
        obs.run_queue(_ask(True))


def test_the_observer_runs_first_so_a_busy_doorbell_cannot_drop_it():
    """The first live proof queued one line in about four replies: a surface registered last is the first a busy
    machine drops (the router's own note on RUN_FIRST). Third in line, behind the two checks whose silence costs
    him most, and ahead of everything else."""
    from divineos.core import hook_router

    first = hook_router.RUN_FIRST["Stop"]
    assert first[:2] == ("dads_room", "summary_room")
    assert "closing_line_observer" in first
    assert first.index("closing_line_observer") == 2


# --- The reader plugged in (draft section "The reader plugged in", walk-27ac167c24fd) ---------------------------


def test_drain_reads_the_queue_under_the_lock_and_a_second_drain_finds_the_lock_busy():
    from divineos.core import os_file_lock

    obs.enqueue(DOOR, "proceed", seat="aether")
    with os_file_lock.held(obs.reader_lock_path(), wait_seconds=0):
        assert (
            obs.drain(_ask(True)) is None
        )  # another reader holds it: nothing is read, nothing is written
    assert not obs.results_path().exists()
    result = obs.drain(_ask(True))
    assert result is not None and result.read == 1


def test_spawn_reader_starts_a_run_only_when_something_is_unread_and_no_reader_holds_the_lock():
    from divineos.core import os_file_lock

    started: list[int] = []
    assert (
        obs.spawn_reader(spawn=lambda: started.append(0)) is False
    )  # nothing queued, nothing to read
    obs.enqueue(DOOR, "proceed", seat="aether")
    assert obs.spawn_reader(spawn=lambda: started.append(1)) is True
    with os_file_lock.held(obs.reader_lock_path(), wait_seconds=0):
        assert obs.spawn_reader(spawn=lambda: started.append(2)) is False
    obs.drain(_ask(True))
    assert obs.spawn_reader(spawn=lambda: started.append(3)) is False  # all read now
    assert started == [1]


def test_the_table_line_is_empty_when_nothing_is_queued_and_nothing_flagged():
    assert obs.table_line() == ""


def test_a_flagged_ending_is_told_to_me_once_in_plain_words_and_not_again():
    obs.enqueue(DOOR, "proceed", seat="aether")
    obs.drain(_ask(True))
    first = obs.table_line()
    assert "flagged" in first and "needs you" in first
    assert "may be wrong" in first
    assert obs.table_line() == ""  # shown once per flagged ending


def test_a_big_unread_backlog_is_said_and_not_left_looking_like_a_clean_zero():
    for _ in range(6):
        obs.enqueue(GOOD, "tell me", seat="aether")
    out = obs.table_line()
    assert "6" in out and "unread" in out


def test_blind_reads_are_said_and_never_called_passes():
    obs.enqueue(DOOR, "proceed", seat="aether")
    obs.run_queue(_ask(False))
    out = obs.table_line()
    assert "could not read" in out.lower() and "not passes" in out.lower()


def test_a_torn_last_line_is_left_for_next_time_and_does_not_crash_the_read():
    """Lamport (Aria's walk): the Stop surface appends while a drain reads, so the last line can be half written."""
    obs.enqueue(GOOD, "tell me", seat="aether")
    with obs.queue_path().open("a", encoding="utf-8") as handle:
        handle.write('{"key": "half')  # no newline, not JSON: a write in flight
    result = obs.drain(_ask(True))
    assert result is not None and result.read == 1
    results = obs.results_path().read_text(encoding="utf-8").splitlines()
    assert len([line for line in results if line]) == 1


def test_a_broken_line_in_the_middle_is_not_forgiven():
    """Only a torn FINAL line is a write in flight; damage elsewhere is something removed or changed."""
    obs.enqueue(GOOD, "tell me", seat="aether")
    with obs.queue_path().open("a", encoding="utf-8") as handle:
        handle.write("not json\n")
    obs.enqueue(GOOD, "again", seat="aether")
    with pytest.raises(ValueError):
        obs.run_queue(_ask(True))


def test_the_same_half_line_followed_by_a_newline_is_damage_and_raises():
    """Knuth, both sides of the newline: a torn final line has no newline yet; with one it is a real broken line."""
    obs.enqueue(GOOD, "tell me", seat="aether")
    with obs.queue_path().open("a", encoding="utf-8") as handle:
        handle.write('{"key": "half\n')
    with pytest.raises(ValueError):
        obs.run_queue(_ask(True))


def test_a_queue_holding_only_a_torn_line_reads_nothing_and_does_not_crash():
    obs.queue_path().parent.mkdir(parents=True, exist_ok=True)
    obs.queue_path().write_text('{"key": "half', encoding="utf-8")
    result = obs.run_queue(_ask(True))
    assert result.read == 0


def test_the_table_text_says_so_in_words_when_the_reader_cannot_start(monkeypatch):
    """Dennett (Aria's walk): an empty line reads as a clean pass, so a failure in the table block is never empty."""

    def boom(*args, **kwargs):
        raise RuntimeError("no runner python")

    monkeypatch.setattr(obs, "spawn_reader", boom)
    obs.enqueue(DOOR, "proceed", seat="aether")
    text = obs.table_text()
    assert "could not" in text.lower() and "closing-line reader" in text.lower()


def test_the_table_text_keeps_the_flagged_line_when_only_the_spawn_fails(monkeypatch):
    def boom(*args, **kwargs):
        raise RuntimeError("x")

    monkeypatch.setattr(obs, "spawn_reader", boom)
    obs.enqueue(DOOR, "proceed", seat="aether")
    obs.drain(_ask(True))
    text = obs.table_text()
    assert "flagged" in text and "could not start" in text.lower()


def test_the_table_text_is_the_line_when_all_is_well():
    obs.enqueue(DOOR, "proceed", seat="aether")
    obs.drain(_ask(True))
    assert "flagged" in obs.table_text()


def test_a_drain_with_the_model_down_reads_nothing_so_the_endings_stay_unread_and_can_be_retried():
    obs.enqueue(DOOR, "proceed", seat="aether")
    assert obs.drain(_ask(False)) is None
    assert not obs.results_path().exists()
    again = obs.drain(_ask(True))
    assert again is not None and again.read == 1 and again.blind == 0


def test_the_stop_surface_queues_the_reply_and_says_nothing(monkeypatch):
    from divineos.core import hook_surfaces as hs

    monkeypatch.setattr(hs, "_recent_assistant_texts", lambda payload, count=2: [DOOR])
    monkeypatch.setattr(hs, "_last_user_text", lambda payload: "proceed")
    outcome = hs.closing_line_observer_surface({"transcript_path": "unused"})
    assert outcome is not None and not getattr(outcome, "output", None)
    assert obs.queue_path().read_text(encoding="utf-8").count("\n") == 1
