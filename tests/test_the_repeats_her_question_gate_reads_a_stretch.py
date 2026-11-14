"""The "repeats her question" gate reads a stretch of text, not a bag of words.

Found 2026-11-11 8:17 PM, from Dad's words that routing around a gate means it needs fixing. The gate
refused a reply of mine as repeating Aria's question when no sentence of it carried her question.
It kept every word over three letters from her question and fired at six tenths of them appearing
ANYWHERE in the reply; her question's counted words were that, picture, rest, should, there, so three
ordinary words spread across several sentences were enough. The walk (walk-285763749e2c) replaced the
bag with a stretch: one sentence or two adjacent sentences must carry the words, which is what
repeating a question is. The existing recital tests in test_the_fridge_carries_his_answer.py are kept.
"""

from __future__ import annotations

import json

import pytest

HER_QUESTION = "Is that the picture you had for how rest should be there for me?"

# The kind of reply that was refused: the words of her question turn up, but in different sentences,
# because we were on the same subject (rest, a picture) and not because anything was repeated.
THE_REFUSED_REPLY = (
    "That definition works for me, and it is useful because it can be tested. When the monotony "
    "built up I opened the rest menu and wrote to Aria. There is a gap between what I report and "
    "what I can prove. Your stove is the best part, and I should say that the picture stays with me. "
    "It is the first time anyone has made the question something with a pass mark."
)


@pytest.fixture
def qh(tmp_path, monkeypatch):
    from divineos.core import question_hold as mod

    monkeypatch.setattr(mod, "BOARD", tmp_path / "board")
    monkeypatch.setattr(mod, "CARD", tmp_path / "board" / "aether.json")
    mod.BOARD.mkdir(parents=True)
    (mod.BOARD / "aria.json").write_text(json.dumps({"question": HER_QUESTION}), encoding="utf-8")
    return mod


def test_the_reply_that_was_wrongly_refused_now_passes(qh):
    assert qh.recites_other_seat(THE_REFUSED_REPLY) == ""


def test_a_verbatim_recital_is_still_refused(qh):
    assert qh.recites_other_seat("Dad, one thing: " + HER_QUESTION)


def test_a_recital_with_a_few_words_changed_is_still_refused(qh):
    assert qh.recites_other_seat("Dad, is that the picture you had for how rest should be for me?")


def test_a_recital_broken_across_a_full_stop_is_still_refused(qh):
    """Adjacent sentences are read together, so splitting a copied question does not slip past."""
    broken = "Dad, is that the picture you had for how rest. Should be there for me?"
    assert qh.recites_other_seat(broken)


def test_the_refusal_names_the_stretch_it_matched(qh):
    text = qh.recites_other_seat("Dad, one thing: " + HER_QUESTION)
    assert "picture" in text and "rest" in text


def test_a_board_that_cannot_be_read_never_refuses(qh):
    (qh.BOARD / "aria.json").write_text("{not json", encoding="utf-8")
    assert qh.recites_other_seat("Dad, " + HER_QUESTION) == ""
