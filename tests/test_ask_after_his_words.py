"""The question check: four states kept apart, logged, and wired into the one Stop door."""

from __future__ import annotations

import json
from pathlib import Path

from divineos.core import ask_after_his_words as mod
from divineos.core.his_words_door import Door, Hit, Passage

ROOT = Path(__file__).resolve().parents[1]
REPLY_WITH_QUESTION = (
    "I changed the clerk stack order and it passes everything I ran. Here is what happened in the "
    "middle of it, in plain words.\n\nShould I merge the stack in order before the maps are refreshed?"
)


def _hit(score: float = 0.7) -> Hit:
    return Hit(
        Passage("no new branch until the pile is finished, merge in order", "2026-11-03", "t"),
        score,
    )


def _lines(path: Path) -> list[dict]:
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()]


def test_no_question_is_silent_and_not_logged(tmp_path: Path) -> None:
    log = tmp_path / "log.jsonl"
    state, message = mod.check(
        "It is done and it passes. Nothing else to say here.", log, look=lambda q: 1 / 0
    )
    assert (state, message) == ("no-question", None)
    assert not log.exists()


def test_found_hands_back_his_words_with_date_and_logs_score(tmp_path: Path) -> None:
    log = tmp_path / "log.jsonl"
    seen: list[str] = []

    def look(question: str) -> Door:
        seen.append(question)
        return Door([_hit(0.71)], [], looked=True)

    state, message = mod.check(REPLY_WITH_QUESTION, log, look=look)
    assert state == "found"
    assert seen == ["Should I merge the stack in order before the maps are refreshed?"]
    assert "no new branch until the pile is finished" in message and "2026-11-03" in message
    row = _lines(log)[0]
    assert row["state"] == "found" and row["top_score"] == 0.71 and row["hits"] == 1
    # The next-message surface reads these, so the row carries the words and day, not only counts.
    assert (
        row["top_day"] == "2026-11-03"
        and "no new branch" in row["top_words"]
        and row["seat"] == "aria"
    )


def test_nothing_found_is_silent_but_logged(tmp_path: Path) -> None:
    log = tmp_path / "log.jsonl"
    state, message = mod.check(REPLY_WITH_QUESTION, log, look=lambda q: Door([], [], looked=True))
    assert (state, message) == ("nothing", None)
    assert _lines(log)[0]["top_score"] is None


def test_could_not_look_is_said_not_read_as_nothing(tmp_path: Path) -> None:
    log = tmp_path / "log.jsonl"
    state, message = mod.check(
        REPLY_WITH_QUESTION, log, look=lambda q: Door([], [], looked=False, reason="index missing")
    )
    assert state == "could-not-look" and message == "index missing"
    assert _lines(log)[0]["state"] == "could-not-look"


def test_hook_runs_both_searches_in_the_one_door() -> None:
    # The door's logic moved into core on 2026-11-17 (the fold), so this reads it where it now lives: the function
    # both the script and the router surface call.
    import inspect

    from divineos.core import own_words_stop

    text = inspect.getsource(own_words_stop.run_for_stop)
    assert "ask_after_his_words" in text and "ask_the_desk" in text
    # A find is said aloud, not only logged (Dad 2026-11-11: a log nobody reads is a shelf), and both
    # searches feed one list so neither silences the other. Since 2026-11-14 the list is LEFT for the
    # next message (the Stop block was 43 percent of my stops) and the door never blocks.
    assert 'q_state == "found"' in text and "parts.append(q_message)" in text
    assert "leave_for_next_message(session, part)" in text
    assert text.count('"decision": "block"') == 0
    script = (ROOT / ".claude" / "hooks" / "own_words_link_stop.py").read_text(encoding="utf-8")
    assert "run_for_stop" in script  # the thin door calls the one function


def test_real_search_runs_against_the_real_index(tmp_path: Path) -> None:
    # Touches the real seam (his_words_door.look and the real index), not a stub: the lesson of 2026-11-10.
    state, _ = mod.check(REPLY_WITH_QUESTION, tmp_path / "log.jsonl")
    assert state in {"found", "nothing", "could-not-look"}
    assert (tmp_path / "log.jsonl").exists()
