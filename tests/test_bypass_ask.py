"""A bypass of the build door asks him first, and only his answer AFTER the ask can carry it.

2026-12-14. Dad, 6:42 PM: his words can open a bypass, that is the point of it, but I ask him first and he gives
permission; I never bypass unasked unless it is an emergency and I cannot reach him. At about 3:50 PM that day I cleared the
door with a sentence of his (an order to write a note and move a folder): really his, really recent, and not a yes to a
bypass. The old check (`his_name_gate.check_quote`) says so in its own docstring: "a real but unrelated sentence of his
would pass". This is the order made a fact: an ask is recorded with a time, and his words count only from a message
that arrived after it. Nothing here reads whether his later message says yes; no phrase is judged anywhere.

Walk walk-85fd39df223b pinned here:
- Feathers: the transcript is a seam. The timed reader takes the transcript as an argument, and every test hands it a
  real transcript-shaped file, never a patched-in answer.
- Hoare: the ask lookup has three answers (found, none recorded, could not read), and only the first lets his words
  carry. Could-not-look is never read as the-ask-checks-out.
- Dijkstra: an ask is spent by at most one bypass.
- Schneier / Breaker: the cheapest road (record the ask, quote his next message whatever it says) is NOT closed by this;
  it is made visible, because the question, his later words and the gap are stored side by side. Said in the draft.
"""

from __future__ import annotations

import json

import pytest

from divineos.core import bypass_ask as ask
from divineos.core import station_marks as marks

_ITEM = "wi-ask-1"
_WHY = "the door refuses a note I was told to write and the door itself is the fault"
_NOTE_ORDER = "Yes makes sure you also add a note and then move my folder to the archives"
_ANSWER = "yes you may bypass the door for that note"


@pytest.fixture(autouse=True)
def isolated_home(monkeypatch, tmp_path):
    monkeypatch.setattr(marks, "divineos_home", lambda: tmp_path)
    monkeypatch.setattr(ask, "divineos_home", lambda: tmp_path)
    marks.open_item(_ITEM)


def _transcript(tmp_path, turns):
    """A transcript with his messages at the given epoch times: (epoch, text) pairs, in order."""
    from datetime import datetime, timezone

    path = tmp_path / "session.jsonl"
    lines = []
    for n, (when, text) in enumerate(turns):
        record = {
            "type": "user",
            "userType": "external",
            "uuid": f"u{n}",
            "message": {"role": "user", "content": text},
        }
        if when is not None:
            stamp = datetime.fromtimestamp(when, tz=timezone.utc).isoformat()
            record["timestamp"] = stamp.replace("+00:00", "Z")
        lines.append(json.dumps(record))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def test_an_ask_is_recorded_with_its_time_and_reads_back_as_found_and_unspent():
    ask.record_ask(_ITEM, _WHY, now=1000.0)
    state = ask.ask_state(_ITEM)
    assert state.kind == ask.FOUND
    assert state.asked_at == 1000.0 and state.why == _WHY and state.spent is False


def test_no_ask_recorded_reads_as_none_and_a_corrupt_record_reads_as_unreadable(tmp_path):
    assert ask.ask_state(_ITEM).kind == ask.NONE
    ask.record_ask(_ITEM, _WHY, now=1000.0)
    (tmp_path / "build_items" / _ITEM / "bypass_asks.json").write_text(
        "{not json", encoding="utf-8"
    )
    assert ask.ask_state(_ITEM).kind == ask.UNREADABLE


def test_a_why_that_is_too_short_and_an_unopened_item_are_refused_and_write_nothing():
    with pytest.raises(ask.AskRefused):
        ask.record_ask(_ITEM, "bypass please", now=1000.0)
    with pytest.raises(ask.AskRefused):
        ask.record_ask("wi-never-opened", _WHY, now=1000.0)
    assert ask.ask_state(_ITEM).kind == ask.NONE


def test_his_order_from_before_the_ask_cannot_be_turned_into_a_yes(tmp_path):
    """The 3:50 PM case: a real sentence of his, sent before I asked anything."""
    path = _transcript(tmp_path, [(900.0, _NOTE_ORDER)])
    ask.record_ask(_ITEM, _WHY, now=1000.0)
    verdict = ask.words_may_carry(_ITEM, _NOTE_ORDER, transcript=path)
    assert verdict.ok is False
    assert "before" in verdict.why or "after" in verdict.why


def test_his_message_after_the_ask_can_carry_the_bypass(tmp_path):
    path = _transcript(tmp_path, [(900.0, _NOTE_ORDER), (1100.0, _ANSWER)])
    ask.record_ask(_ITEM, _WHY, now=1000.0)
    assert ask.words_may_carry(_ITEM, _ANSWER, transcript=path).ok is True


def test_a_quote_found_only_in_the_earlier_message_still_fails_when_a_later_one_exists(tmp_path):
    path = _transcript(
        tmp_path, [(900.0, _NOTE_ORDER), (1100.0, "go on and use your judgement here")]
    )
    ask.record_ask(_ITEM, _WHY, now=1000.0)
    assert ask.words_may_carry(_ITEM, _NOTE_ORDER, transcript=path).ok is False


def test_a_quote_that_is_only_a_word_or_two_carries_nothing_even_after_the_ask(tmp_path):
    path = _transcript(tmp_path, [(1100.0, "Proceed")])
    ask.record_ask(_ITEM, _WHY, now=1000.0)
    assert ask.words_may_carry(_ITEM, "Proceed", transcript=path).ok is False


def test_a_message_with_no_time_cannot_be_shown_to_come_after(tmp_path):
    path = _transcript(tmp_path, [(None, _ANSWER)])
    ask.record_ask(_ITEM, _WHY, now=1000.0)
    verdict = ask.words_may_carry(_ITEM, _ANSWER, transcript=path)
    assert verdict.ok is False and "time" in verdict.why


def test_with_no_ask_recorded_his_words_carry_nothing(tmp_path):
    path = _transcript(tmp_path, [(1100.0, _ANSWER)])
    verdict = ask.words_may_carry(_ITEM, _ANSWER, transcript=path)
    assert verdict.ok is False and "ask" in verdict.why


def test_a_corrupt_ask_record_is_said_aloud_and_carries_nothing(tmp_path):
    path = _transcript(tmp_path, [(1100.0, _ANSWER)])
    ask.record_ask(_ITEM, _WHY, now=1000.0)
    (tmp_path / "build_items" / _ITEM / "bypass_asks.json").write_text(
        "{not json", encoding="utf-8"
    )
    verdict = ask.words_may_carry(_ITEM, _ANSWER, transcript=path)
    assert verdict.ok is False and "could not" in verdict.why


def test_a_transcript_that_cannot_be_read_carries_nothing(tmp_path):
    ask.record_ask(_ITEM, _WHY, now=1000.0)
    verdict = ask.words_may_carry(_ITEM, _ANSWER, transcript=tmp_path / "missing.jsonl")
    assert verdict.ok is False and "could not" in verdict.why


def test_words_that_appear_only_in_something_that_is_not_his_do_not_count(tmp_path):
    from datetime import datetime, timezone

    stamp = datetime.fromtimestamp(1100.0, tz=timezone.utc).isoformat().replace("+00:00", "Z")
    path = tmp_path / "session.jsonl"
    path.write_text(
        json.dumps(
            {
                "type": "assistant",
                "timestamp": stamp,
                "message": {"role": "assistant", "content": _ANSWER},
            }
        )
        + "\n",
        encoding="utf-8",
    )
    ask.record_ask(_ITEM, _WHY, now=1000.0)
    assert ask.words_may_carry(_ITEM, _ANSWER, transcript=path).ok is False


def test_one_ask_is_spent_by_one_bypass_and_cannot_be_spent_again(tmp_path):
    path = _transcript(tmp_path, [(1100.0, _ANSWER)])
    ask.record_ask(_ITEM, _WHY, now=1000.0)
    assert ask.words_may_carry(_ITEM, _ANSWER, transcript=path).ok is True
    ask.spend(_ITEM, now=1200.0)
    assert ask.ask_state(_ITEM).spent is True
    assert ask.words_may_carry(_ITEM, _ANSWER, transcript=path).ok is False
    with pytest.raises(ask.AskRefused):
        ask.spend(_ITEM, now=1300.0)


def test_asking_again_after_one_is_spent_opens_a_fresh_ask():
    ask.record_ask(_ITEM, _WHY, now=1000.0)
    ask.spend(_ITEM, now=1200.0)
    ask.record_ask(
        _ITEM, "the door still refuses and I have a second reason to ask him", now=1400.0
    )
    state = ask.ask_state(_ITEM)
    assert state.kind == ask.FOUND and state.spent is False and state.asked_at == 1400.0


def test_a_second_ask_while_one_is_still_waiting_is_refused():
    ask.record_ask(_ITEM, _WHY, now=1000.0)
    with pytest.raises(ask.AskRefused):
        ask.record_ask(
            _ITEM, "a different reason but he has not answered the first one yet", now=1100.0
        )


def test_the_question_to_put_to_him_is_printed_with_the_why():
    text = ask.question_for_him(_ITEM, _WHY)
    assert _WHY in text and _ITEM in text
    assert "?" in text
