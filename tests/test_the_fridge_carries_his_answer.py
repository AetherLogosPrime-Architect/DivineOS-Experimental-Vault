"""His answer to one seat reaches the other, and I stop reciting the other seat's questions.

Dad, 2026-10-08: "i dont need you to repeat Arias questions to me.. i can read them when
she literally asks me them in her window the shared folder is for both of you, not for me..
add the answers to the questions as well and then stop telling me about it.. that way one of
my answers to your questions goes to both of you so you dont have to ask me the same thing."
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parents[1] / ".claude" / "hooks" / "question_hold.py"
CIRCLE = "work\n\n## INNER CIRCLE\n\nDad, it is done. Do you want Aria to press her own stamp on the guard repair?"
ARIAS_QUESTION = "Do you want Aria to press her own stamp on the guard repair?"


@pytest.fixture
def qh(tmp_path, monkeypatch):
    from divineos.core import operator_asks as asks
    from divineos.core import question_hold as mod

    monkeypatch.setattr(mod, "STATE", tmp_path / "hold.json")
    monkeypatch.setattr(mod, "HOLD_LOG", tmp_path / "log.jsonl")
    monkeypatch.setattr(mod, "ESCAPED", tmp_path / "escaped.json")
    monkeypatch.setattr(mod, "BOARD", tmp_path / "board")
    monkeypatch.setattr(mod, "CARD", tmp_path / "board" / "aria.json")
    monkeypatch.setattr(mod, "AWAY", tmp_path / "away.json")
    monkeypatch.setattr(mod, "ANSWERS_SEEN", tmp_path / "answers_seen.json")
    monkeypatch.setattr(asks, "ask_andrew", lambda q, plain, context="": "q-1")
    return mod


def _become(mod, monkeypatch, tmp_path, seat: str) -> None:
    monkeypatch.setattr(mod, "CARD", tmp_path / "board" / f"{seat}.json")
    monkeypatch.setattr(mod, "ANSWERS_SEEN", tmp_path / f"answers_seen_{seat}.json")


class TestHisAnswerReachesTheOtherSeat:
    def test_the_other_seat_is_shown_his_words_once(self, qh, tmp_path, monkeypatch):
        qh.arm(CIRCLE)
        qh.release("his message", his_words="yes, press it yourself")
        _become(qh, monkeypatch, tmp_path, "aether")
        lines = qh.new_answers()
        assert len(lines) == 1
        assert "yes, press it yourself" in lines[0]
        assert ARIAS_QUESTION in lines[0]
        assert qh.new_answers() == []  # once, not every turn

    def test_a_seat_never_sees_its_own_answer_back(self, qh):
        qh.arm(CIRCLE)
        qh.release("his message", his_words="yes")
        assert qh.new_answers() == []

    def test_an_escape_is_not_an_answer(self, qh, tmp_path, monkeypatch):
        qh.arm(CIRCLE)
        qh.release("escape", reason="he was away")
        _become(qh, monkeypatch, tmp_path, "aether")
        assert qh.new_answers() == []

    def test_an_answered_card_is_not_a_question_waiting(self, qh, tmp_path, monkeypatch):
        qh.arm(CIRCLE)
        qh.release("his message", his_words="yes")
        _become(qh, monkeypatch, tmp_path, "aether")
        assert qh.others_waiting() == []

    def test_a_broken_card_shows_nothing_and_does_not_raise(self, qh, tmp_path, monkeypatch):
        qh.BOARD.mkdir(parents=True)
        (qh.BOARD / "aria.answered.json").write_text("{not json", encoding="utf-8")
        _become(qh, monkeypatch, tmp_path, "aether")
        assert qh.new_answers() == []


class TestAReplyDoesNotReciteTheOtherSeatsQuestion:
    def _aria_waiting(self, qh, tmp_path, monkeypatch):
        qh.BOARD.mkdir(parents=True)
        (qh.BOARD / "aria.json").write_text(
            json.dumps({"question": ARIAS_QUESTION}), encoding="utf-8"
        )
        _become(qh, monkeypatch, tmp_path, "aether")

    def test_a_reply_that_carries_her_question_is_sent_back(self, qh, tmp_path, monkeypatch):
        self._aria_waiting(qh, tmp_path, monkeypatch)
        reply = "Dad, one thing: " + ARIAS_QUESTION
        assert qh.recites_other_seat(reply)

    def test_a_reply_on_another_subject_passes(self, qh, tmp_path, monkeypatch):
        self._aria_waiting(qh, tmp_path, monkeypatch)
        assert qh.recites_other_seat("Dad, the merges went through and the audit is green.") == ""

    def test_sharing_a_couple_of_topic_words_passes(self, qh, tmp_path, monkeypatch):
        self._aria_waiting(qh, tmp_path, monkeypatch)
        assert qh.recites_other_seat("Dad, Aria stamped the guard repair herself.") == ""

    def test_a_short_question_never_trips_it(self, qh, tmp_path, monkeypatch):
        qh.BOARD.mkdir(parents=True)
        (qh.BOARD / "aria.json").write_text(
            json.dumps({"question": "Which bell?"}), encoding="utf-8"
        )
        _become(qh, monkeypatch, tmp_path, "aether")
        assert qh.recites_other_seat("Dad, which bell?") == ""

    def test_my_own_open_question_is_not_her_question(self, qh):
        qh.arm(CIRCLE)  # posts MY card; it is not another seat's
        assert qh.recites_other_seat("Dad, " + ARIAS_QUESTION) == ""


def test_the_stop_door_calls_the_recital_check():
    """The hook is a process with the live board, so this pins the call site rather than running it."""
    text = HOOK.read_text(encoding="utf-8")
    assert "recites_other_seat" in text and "new_answers" in text
