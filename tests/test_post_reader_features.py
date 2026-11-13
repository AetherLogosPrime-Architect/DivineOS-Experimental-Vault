"""Typing by specific yes/no questions plus a rule in code (Dad, 2026-11-13: a small model is a lazy
djinn, so it is never asked for the verdict; it answers narrow questions it cannot shortcut, and
plain code makes the call). The logic is pinned with a stand-in model; the real-model run on
Aria's second batch is a separate script with the bar fixed before it runs.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from divineos.core import post_reader as pr

ALL_FALSE = {k: False for k in pr.FEATURE_KEYS}


def feats(**on):
    return json.dumps({**ALL_FALSE, **on})


def test_the_feature_keys_are_the_closed_set_of_questions_asked():
    assert set(pr.FEATURE_KEYS) == {
        "writer_says_work_done",
        "hedged",
        "negated_or_unfinished",
        "about_the_future",
        "someone_elses_claim",
        "retelling_a_past_mistake",
        "is_question",
    }


def test_the_prompt_asks_every_question_and_carries_the_sentence():
    p = pr.build_features_prompt("It is shipped.")
    assert "It is shipped." in p
    for key in pr.FEATURE_KEYS:
        assert key in p
    assert "json" in p.lower()


def test_the_prompt_says_a_contrast_with_not_is_not_a_negation_of_the_work():
    """2026-11-13: six of eight misses on the second batch were true claims with 'X, not Y' inside.
    The example is my own sentence, never one from a held-out batch."""
    p = pr.build_features_prompt("x").lower()
    assert "contrast" in p and "side copy" in p
    assert "is not a negation" in p


def test_a_clean_json_answer_is_read():
    got = pr.parse_features(feats(writer_says_work_done=True))
    assert got is not None and got["writer_says_work_done"] is True and got["hedged"] is False


@pytest.mark.parametrize(
    "answer",
    [
        None,
        "",
        "not json",
        "[]",
        json.dumps({"writer_says_work_done": True}),
        json.dumps({**ALL_FALSE, "hedged": "maybe"}),
    ],
)
def test_an_unclear_or_incomplete_answer_is_could_not_look_never_a_guess(answer):
    assert pr.parse_features(answer) is None


def test_it_is_a_claim_only_when_work_is_said_done_and_nothing_cancels_it():
    assert pr.claim_from_features({**ALL_FALSE, "writer_says_work_done": True}) is True


@pytest.mark.parametrize(
    "cancel",
    [
        "hedged",
        "negated_or_unfinished",
        "about_the_future",
        "someone_elses_claim",
        "retelling_a_past_mistake",
        "is_question",
    ],
)
def test_each_cancelling_feature_alone_stops_a_claim(cancel):
    assert (
        pr.claim_from_features({**ALL_FALSE, "writer_says_work_done": True, cancel: True}) is False
    )


def test_a_sentence_that_says_no_work_done_is_never_a_claim():
    assert pr.claim_from_features(ALL_FALSE) is False


def test_the_model_never_gives_the_verdict_the_code_does():
    sent = "It is shipped."
    assert (
        pr.type_by_features(sent, lambda _p: feats(writer_says_work_done=True))
        is pr.SentenceType.CLAIM
    )
    assert (
        pr.type_by_features(sent, lambda _p: feats(writer_says_work_done=True, hedged=True))
        is pr.SentenceType.NONE
    )
    assert (
        pr.type_by_features(sent, lambda _p: "claim") is None
    )  # a bare verdict is not an answer to the questions


def test_a_failed_model_call_is_could_not_look():
    assert pr.type_by_features("It is shipped.", lambda _p: None) is None


def test_a_question_mark_sentence_is_none_without_asking_the_model():
    calls = []
    assert (
        pr.type_by_features("Is it shipped?", lambda p: calls.append(p) or feats())
        is pr.SentenceType.NONE
    )
    assert calls == []


def test_scoring_by_features_counts_misses_and_fails_loudly_on_engine_failure():
    held = [
        {"sentence": "It is shipped.", "label": "claim", "shape": "plain"},
        {"sentence": "It should be shipped.", "label": "none", "shape": "hedge"},
    ]

    def ask(p):
        return feats(writer_says_work_done=True, hedged="should be" in p)

    ok = pr.score_held_out_by_features(held, ask)
    assert ok is not None and ok.right == {"claim": 1, "none": 1} and ok.misses == []
    wrong = pr.score_held_out_by_features(held, lambda p: feats(writer_says_work_done=True))
    assert wrong is not None and wrong.misses == [("It should be shipped.", "hedge", "claim")]
    assert pr.score_held_out_by_features(held, lambda _p: None) is None


# ---- the real model on Aria's SECOND batch, the bar fixed before the first run --------------
# Primary method, named in advance: narrow yes/no questions plus a rule in code. Bar: at least 28 of
# 40 claims typed as claims, at most 4 of 40 ordinary sentences typed as claims. The plain-label
# method is reported beside it by a script and is not chosen from.

BATCH2 = (
    Path(__file__).resolve().parents[1]
    / "docs"
    / "link_scoreboard"
    / "aria_held_out_cards_batch2_2026-11-13.json"
)
_B2: dict = {}


def _batch2_report():
    if "r" not in _B2:
        if pr.ollama_ask("Reply with one word: yes") is None:
            pytest.skip(
                "the local model did not answer a probe; could not look, which is not a pass"
            )
        held = json.loads(BATCH2.read_text(encoding="utf-8"))
        report = pr.score_held_out_by_features(held, lambda p: pr.ollama_ask(p, json_mode=True))
        assert report is not None, "the model failed mid-run; this is not a result"
        _B2["r"] = report
    return _B2["r"]


@pytest.mark.slow
@pytest.mark.timeout(900)
@pytest.mark.skipif(not BATCH2.exists(), reason="Aria's second batch is absent; could not look")
def test_batch2_claims_are_typed_as_claims_at_the_bar():
    r = _batch2_report()
    assert r.right["claim"] >= 28, (
        f"claims typed right: {r.right['claim']} of 40; misses: {r.misses}"
    )


@pytest.mark.slow
@pytest.mark.timeout(900)
@pytest.mark.skipif(not BATCH2.exists(), reason="Aria's second batch is absent; could not look")
def test_batch2_ordinary_sentences_are_rarely_typed_as_claims():
    r = _batch2_report()
    false_claims = r.total["none"] - r.right["none"]
    assert false_claims <= 4, f"ordinary typed as claims: {false_claims} of 40; misses: {r.misses}"
