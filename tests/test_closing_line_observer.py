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


def test_the_stop_surface_queues_the_reply_and_says_nothing(monkeypatch):
    from divineos.core import hook_surfaces as hs

    monkeypatch.setattr(hs, "_recent_assistant_texts", lambda payload, count=2: [DOOR])
    monkeypatch.setattr(hs, "_last_user_text", lambda payload: "proceed")
    outcome = hs.closing_line_observer_surface({"transcript_path": "unused"})
    assert outcome is not None and not getattr(outcome, "output", None)
    assert obs.queue_path().read_text(encoding="utf-8").count("\n") == 1
