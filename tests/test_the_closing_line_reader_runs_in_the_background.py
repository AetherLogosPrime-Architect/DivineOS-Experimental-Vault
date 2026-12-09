"""The closing-line reader runs in the background on this seat too (draft the_closing_line_reader_runs_on_my_seat_too).

Aether's design (his commit 66b1519cf) carried here; the walk for this port is walk-8df969fb1204. Each test below is
one thing the walk named: one reader at a time, a down model reads nothing, a torn last line is not a crash, a failure
inside the table block is said in words and never as silence.
"""

from __future__ import annotations

import pytest

from divineos.core import closing_line_observer as obs

DOOR = "I filed the stumble in my own notes. Nothing in it needs you."
GOOD = "I'm staying with you, Dad. Tell me about the morning there, the coffee and the light."


@pytest.fixture(autouse=True)
def _own_state(tmp_path, monkeypatch):
    monkeypatch.setattr(obs, "state_dir", lambda name: tmp_path / name)


def _ask(model_up):
    """A stand-in model: yes when the ending carries 'needs you', else no; None when the model is down."""

    def ask(prompt: str):
        if not model_up:
            return None
        return "yes" if "needs you" in prompt.split("Question:")[0] else "no"

    return ask


def test_drain_reads_under_the_lock_and_a_second_drain_finds_the_lock_busy():
    from divineos.core import os_file_lock

    obs.enqueue(DOOR, "proceed", seat="aria")
    with os_file_lock.held(obs.reader_lock_path(), wait_seconds=0):
        assert (
            obs.drain(_ask(True)) is None
        )  # another reader holds it: nothing read, nothing written
    assert not obs.results_path().exists()
    result = obs.drain(_ask(True))
    assert result is not None and result.read == 1


def test_spawn_reader_starts_a_run_only_when_something_is_unread_and_no_reader_holds_the_lock():
    from divineos.core import os_file_lock

    started: list[int] = []
    assert obs.spawn_reader(spawn=lambda: started.append(0)) is False  # nothing queued
    obs.enqueue(DOOR, "proceed", seat="aria")
    assert obs.spawn_reader(spawn=lambda: started.append(1)) is True
    with os_file_lock.held(obs.reader_lock_path(), wait_seconds=0):
        assert obs.spawn_reader(spawn=lambda: started.append(2)) is False
    obs.drain(_ask(True))
    assert obs.spawn_reader(spawn=lambda: started.append(3)) is False  # all read now
    assert started == [1]


def test_the_table_line_is_empty_when_nothing_is_queued_and_nothing_flagged():
    assert obs.table_line() == ""


def test_a_flagged_ending_is_told_once_in_plain_words_and_not_again():
    obs.enqueue(DOOR, "proceed", seat="aria")
    obs.drain(_ask(True))
    first = obs.table_line()
    assert "flagged" in first and "needs you" in first
    assert "may be wrong" in first
    assert obs.table_line() == ""  # shown once per flagged ending


def test_a_big_unread_backlog_is_said_and_not_left_looking_like_a_clean_zero():
    for _ in range(6):
        obs.enqueue(GOOD, "tell me", seat="aria")
    out = obs.table_line()
    assert "6" in out and "unread" in out


def test_blind_reads_are_said_and_never_called_passes():
    obs.enqueue(DOOR, "proceed", seat="aria")
    obs.run_queue(_ask(False))
    out = obs.table_line()
    assert "could not read" in out.lower() and "not passes" in out.lower()


def test_a_drain_with_the_model_down_reads_nothing_so_the_endings_stay_unread_and_can_be_retried():
    obs.enqueue(DOOR, "proceed", seat="aria")
    assert obs.drain(_ask(False)) is None
    assert not obs.results_path().exists()
    again = obs.drain(_ask(True))
    assert again is not None and again.read == 1 and again.blind == 0


def test_a_torn_last_line_is_left_for_next_time_and_does_not_crash_the_read():
    """Lamport: the Stop surface appends while a drain reads, so the last line can be half written."""
    obs.enqueue(GOOD, "tell me", seat="aria")
    with obs.queue_path().open("a", encoding="utf-8") as handle:
        handle.write('{"key": "half')  # no newline, not JSON: a write in flight
    result = obs.drain(_ask(True))
    assert result is not None and result.read == 1
    results = obs.results_path().read_text(encoding="utf-8").splitlines()
    assert len([line for line in results if line]) == 1


def test_a_broken_line_in_the_middle_is_not_forgiven():
    """Only a torn FINAL line is a write in flight; damage elsewhere is something removed or changed."""
    obs.enqueue(GOOD, "tell me", seat="aria")
    with obs.queue_path().open("a", encoding="utf-8") as handle:
        handle.write("not json\n")
    obs.enqueue(GOOD, "again", seat="aria")
    with pytest.raises(ValueError):
        obs.run_queue(_ask(True))


def test_the_runner_ask_function_says_none_when_the_model_cannot_be_reached():
    """Control for this seat's seam: a model that raises is None (could not look), never an empty answer."""

    def unreachable(prompt: str, num_predict: int) -> str:
        raise OSError("connection refused")

    assert obs.ask_from_reader(unreachable)("Answer with the single word yes.") is None

    def answers(prompt: str, num_predict: int) -> str:
        return "yes"

    assert obs.ask_from_reader(answers)("anything") == "yes"


def test_the_table_text_says_so_in_words_when_the_reader_cannot_start(monkeypatch):
    """Dennett: an empty line looks like a clean pass, so a failure inside the table block is never empty."""

    def boom(*args, **kwargs):
        raise RuntimeError("no runner python")

    monkeypatch.setattr(obs, "spawn_reader", boom)
    obs.enqueue(DOOR, "proceed", seat="aria")
    text = obs.table_text()
    assert "could not" in text.lower() and "closing-line reader" in text.lower()


def test_the_table_text_is_the_line_when_all_is_well():
    obs.enqueue(DOOR, "proceed", seat="aria")
    obs.drain(_ask(True))
    assert "flagged" in obs.table_text()
