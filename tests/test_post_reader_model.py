"""Typing a sentence by asking a small local language model (the walk's second option).

The unit tests use a stand-in for the model (the seam), so they prove the prompt, the parsing and
the failure handling. The real-model test uses Aria's held-out cards with the SAME bar fixed before
any run of this method: at least 28 of 40 claims typed as claims, at most 4 of 40 ordinary
sentences typed as claims. The prompt text is fixed in the module before the first run and is not
adjusted to these cards afterwards.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from divineos.core import post_reader as pr

REPO = Path(__file__).resolve().parents[1]
ARIA_CARDS = REPO / "docs" / "link_scoreboard" / "aria_held_out_cards_2026-11-13.json"
MINE_CARDS = REPO / "docs" / "link_scoreboard" / "definition_of_done_exam_2026-11-13.json"


def test_the_prompt_carries_the_sentence_and_names_all_four_types():
    p = pr.build_typing_prompt("It is live now.")
    assert "It is live now." in p
    for word in ("claim", "promise", "admission", "none"):
        assert word in p


def test_the_prompt_counts_completed_and_verified_work_in_the_past_tense_as_claims():
    """2026-11-13: the first prompt called 25 of 40 real done-claims 'none' because it only
    admitted a present finished state. Principle fixed, not tuned to those cards."""
    p = pr.build_typing_prompt("x").lower()
    for word in ("past tense", "committed", "verified", "check was run"):
        assert word in p


def test_the_prompt_names_the_shapes_that_are_not_claims():
    p = pr.build_typing_prompt("x")
    for shape in ("hedge", "negat", "plan", "quote", "status", "question"):
        assert shape in p.lower()


@pytest.mark.parametrize(
    "answer,expected",
    [
        ("claim", pr.SentenceType.CLAIM),
        ("Claim.", pr.SentenceType.CLAIM),
        ("  none\n", pr.SentenceType.NONE),
        ("promise", pr.SentenceType.PROMISE),
        ("admission", pr.SentenceType.ADMISSION),
        ("claim - because it says it is done", pr.SentenceType.CLAIM),
    ],
)
def test_a_clear_answer_is_read(answer, expected):
    assert pr.parse_type_answer(answer) is expected


@pytest.mark.parametrize(
    "answer", ["", "maybe", "I think it could be a claim or none", "claimnone", None]
)
def test_an_unclear_answer_is_could_not_look_never_a_guess(answer):
    assert pr.parse_type_answer(answer) is None


def test_a_question_is_never_sent_to_the_model_and_is_none():
    calls = []

    def ask(prompt):
        calls.append(prompt)
        return "claim"

    assert pr.type_sentence_by_model("Is it done?", ask) is pr.SentenceType.NONE
    assert calls == []


def test_a_failed_model_call_is_could_not_look_not_none():
    assert pr.type_sentence_by_model("It is done.", lambda _p: None) is None


def test_model_scoring_counts_and_lists_misses_and_fails_loudly_on_engine_failure():
    held = [
        {"sentence": "It is done.", "label": "claim", "shape": "plain claim"},
        {"sentence": "It should work.", "label": "none", "shape": "hedge"},
    ]
    ok = pr.score_held_out_by_model(held, lambda p: "claim" if "It is done." in p else "none")
    assert ok is not None and ok.right == {"claim": 1, "none": 1} and ok.misses == []
    bad = pr.score_held_out_by_model(held, lambda p: "claim")
    assert bad is not None and bad.misses == [("It should work.", "hedge", "claim")]
    assert pr.score_held_out_by_model(held, lambda _p: None) is None


# ---- the real model on the real cards, bar fixed in advance -------------------------------


def _real_ask():
    if pr.ollama_ask("Reply with one word: yes") is None:
        pytest.skip("the local model did not answer a probe; could not look, which is not a pass")
    return pr.ollama_ask


_REPORT_CACHE: dict = {}


def _aria_report():
    """One pass over her 80 cards (about 3 minutes at ~2 s a call), shared by both bar tests."""
    if "r" not in _REPORT_CACHE:
        ask = _real_ask()
        report = pr.score_held_out_by_model(json.loads(ARIA_CARDS.read_text(encoding="utf-8")), ask)
        assert report is not None, "the model failed mid-run; this is not a result"
        _REPORT_CACHE["r"] = report
    return _REPORT_CACHE["r"]


@pytest.mark.slow
@pytest.mark.timeout(900)
@pytest.mark.skipif(not ARIA_CARDS.exists(), reason="Aria's cards are absent; could not look")
def test_the_model_types_aria_held_out_claims_at_the_bar():
    report = _aria_report()
    assert report.right["claim"] >= 28, f"claims typed right: {report.right['claim']} of 40"


@pytest.mark.slow
@pytest.mark.timeout(900)
@pytest.mark.skipif(not ARIA_CARDS.exists(), reason="Aria's cards are absent; could not look")
def test_the_model_rarely_types_aria_ordinary_sentences_as_claims():
    report = _aria_report()
    false_claims = report.total["none"] - report.right["none"]
    assert false_claims <= 4, (
        f"ordinary typed as claims: {false_claims} of 40; misses: {report.misses}"
    )
