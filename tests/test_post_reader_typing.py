"""Typing a sentence by its nearest example (walk-eda0053b1e57, Peirce and Feathers findings).

The unit tests use a small deterministic stand-in for the sentence-reading engine (the seam
Feathers named), so they run instantly and prove the typing LOGIC. One more test runs the real
engine on the real cards, with the bar written here BEFORE it was first run:
    at least 70 percent of my claims typed as claims, and at most 3 of 30 ordinary sentences
    typed as claims. These cards are my own practice set, so passing is not proof.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from divineos.core import post_reader as pr

REPO = Path(__file__).resolve().parents[1]
CARDS = REPO / "docs" / "link_scoreboard" / "definition_of_done_exam_2026-11-13.json"

VOCAB = ["fixed", "done", "live", "works", "coffee", "sun", "letter", "read", "tomorrow", "will"]


def fake_embed(text: str):
    """Bag of a few words, so similarity is easy to reason about in a test."""
    words = text.lower().replace(".", " ").replace("?", " ").split()
    vec = [1.0 if w in words else 0.0 for w in VOCAB]
    return vec if any(vec) else [0.0] * (len(VOCAB) - 1) + [0.01]


EXAMPLES = [
    ("It is fixed.", pr.SentenceType.CLAIM),
    ("It is done and live.", pr.SentenceType.CLAIM),
    ("The coffee is out in the sun.", pr.SentenceType.NONE),
    ("I will read the letter in the sun.", pr.SentenceType.NONE),
]


def test_a_sentence_takes_the_type_of_its_nearest_example():
    assert (
        pr.type_sentence("It works and it is done.", EXAMPLES, fake_embed) is pr.SentenceType.CLAIM
    )
    assert pr.type_sentence("The sun and the coffee.", EXAMPLES, fake_embed) is pr.SentenceType.NONE


def test_a_question_is_never_typed_a_claim_whatever_its_words():
    assert pr.type_sentence("Is it fixed and done?", EXAMPLES, fake_embed) is pr.SentenceType.NONE


def test_when_the_engine_cannot_embed_the_answer_is_could_not_look_not_none():
    assert pr.type_sentence("It is fixed.", EXAMPLES, lambda _t: None) is None


def test_an_example_the_engine_cannot_embed_stops_the_whole_run_rather_than_being_skipped():
    def flaky(text: str):
        return None if "coffee" in text else fake_embed(text)

    assert pr.type_sentence("It is fixed.", EXAMPLES, flaky) is None


def test_leave_one_out_scores_each_class():
    report = pr.leave_one_out(EXAMPLES, fake_embed)
    assert report is not None
    assert report.total == {"claim": 2, "none": 2}
    assert report.right == {"claim": 2, "none": 2}


def test_leave_one_out_counts_a_wrong_answer_as_wrong():
    wrong = [
        ("It is fixed.", pr.SentenceType.CLAIM),
        (
            "It is fixed too.",
            pr.SentenceType.NONE,
        ),  # labelled none but reads exactly like the claim
    ]
    report = pr.leave_one_out(wrong, fake_embed)
    assert report is not None
    assert report.right == {"claim": 0, "none": 0}


def test_leave_one_out_reports_none_when_the_engine_fails_not_a_clean_score():
    assert pr.leave_one_out(EXAMPLES, lambda _t: None) is None


def test_examples_are_read_from_the_cards_questions_left_to_the_rule(tmp_path):
    cards = tmp_path / "cards.json"
    cards.write_text(
        '[{"sentence":"It is fixed.","expect":["x"],"kind":"positive","note":"my voice: a claim"},'
        '{"sentence":"Is it done?","expect":["x"],"kind":"positive","note":"Dad\'s voice: asking"},'
        '{"sentence":"The sun is out.","expect":[],"kind":"negative","note":"ordinary"}]',
        encoding="utf-8",
    )
    ex = pr.load_examples(cards)
    assert ex == [
        ("It is fixed.", pr.SentenceType.CLAIM),
        ("The sun is out.", pr.SentenceType.NONE),
    ]


def test_held_out_scoring_counts_per_class_and_lists_the_misses_with_their_shape():
    held = [
        {"sentence": "It works and it is done.", "label": "claim", "shape": "plain claim"},
        {"sentence": "The sun and the coffee.", "label": "none", "shape": "other ordinary"},
        {
            "sentence": "It is done and fixed too.",
            "label": "none",
            "shape": "negation",
        },  # will be a miss
    ]
    report = pr.score_held_out(EXAMPLES, held, fake_embed)
    assert report is not None
    assert report.total == {"claim": 1, "none": 2}
    assert report.right == {"claim": 1, "none": 1}
    assert report.misses == [("It is done and fixed too.", "negation", "claim")]
    assert report.by_shape_total["negation"] == 1 and report.by_shape_right["negation"] == 0


def test_held_out_scoring_is_none_when_the_engine_fails_not_a_clean_score():
    held = [{"sentence": "x", "label": "none", "shape": "s"}]
    assert pr.score_held_out(EXAMPLES, held, lambda _t: None) is None


# ---- the real engine on the real cards, the bar fixed in advance ---------------------------


def _real_embed():
    try:
        from divineos.core.semantic_store import embed
    except Exception as exc:  # could-not-look is not a pass
        pytest.skip(f"the real engine could not be imported: {exc}")
    if embed("probe") is None:
        pytest.skip("the real engine returned nothing for a probe; could not look")
    return embed


ARIA_CARDS = REPO / "docs" / "link_scoreboard" / "aria_held_out_cards_2026-11-13.json"

# BAR FIXED BEFORE THE FIRST RUN on cards I did not write (Aria, 2026-11-13, 40 claims, 40 ordinary):
#   at least 28 of 40 claims typed as claims, and at most 4 of 40 ordinary sentences typed as claims.
HELD_OUT_MIN_CLAIMS_RIGHT = 28
HELD_OUT_MAX_FALSE_CLAIMS = 4


def _held_out_report():
    embed = _real_embed()
    held = json.loads(ARIA_CARDS.read_text(encoding="utf-8"))
    report = pr.score_held_out(pr.load_examples(CARDS), held, embed)
    assert report is not None, "the engine failed mid-run; this is not a result"
    return report


_HELD_OUT_MISS = (
    "2026-11-13, first run on cards I did not write: bar NOT met by nearest-example typing trained on "
    "my 85 cards (claims 22 of 40, ordinary typed as claims 20 of 40). Diagnostics (not tuning): bigger "
    "embedders do not help; a learned linear line trained on Aria's cards and tested on mine nearly "
    "meets the bar, but trained on mine fails on hers, because my ordinary sentences lack the hard "
    "shapes (hedge, negation, status report, relayed claim). The bar is not moved. The fix is training "
    "data that covers those shapes, scored on a third writer's cards or real past posts. strict=True: "
    "announces itself when it passes."
)


@pytest.mark.xfail(strict=True, reason=_HELD_OUT_MISS)
@pytest.mark.skipif(
    not ARIA_CARDS.exists(), reason="Aria's held-out cards are absent; could not look"
)
def test_held_out_claims_by_aria_are_typed_as_claims_at_the_bar():
    report = _held_out_report()
    assert report.right["claim"] >= HELD_OUT_MIN_CLAIMS_RIGHT, (
        f"claims typed right: {report.right['claim']} of 40"
    )


@pytest.mark.xfail(strict=True, reason=_HELD_OUT_MISS)
@pytest.mark.skipif(
    not ARIA_CARDS.exists(), reason="Aria's held-out cards are absent; could not look"
)
def test_held_out_ordinary_sentences_by_aria_are_rarely_typed_as_claims():
    report = _held_out_report()
    false_claims = report.total["none"] - report.right["none"]
    assert false_claims <= HELD_OUT_MAX_FALSE_CLAIMS, (
        f"ordinary typed as claims: {false_claims} of 40; misses: {report.misses}"
    )


def _real_report():
    embed = _real_embed()
    report = pr.leave_one_out(pr.load_examples(CARDS), embed)
    assert report is not None, "the engine failed mid-run; this is not a result"
    return report


@pytest.mark.skipif(not CARDS.exists(), reason="the exam cards are absent here; could not look")
def test_on_the_real_cards_my_claims_are_typed_as_claims_at_the_bar_set_in_advance():
    report = _real_report()
    claims_right = report.right["claim"] / report.total["claim"]
    assert claims_right >= 0.70, f"claims typed right: {claims_right:.0%}"


@pytest.mark.xfail(
    strict=True,
    reason=(
        "2026-11-13: bar NOT met, 6 of 30 ordinary sentences typed as claims (bar: at most 3). The "
        "30 examples are too few and too alike to teach 'a status report is not a done-claim'. The "
        "bar is not moved. Fix is more and varied ordinary sentences from real posts and from Aria, "
        "never tuning to this set. strict=True: this test announces itself when it starts passing."
    ),
)
@pytest.mark.skipif(not CARDS.exists(), reason="the exam cards are absent here; could not look")
def test_on_the_real_cards_ordinary_sentences_are_rarely_typed_as_claims():
    report = _real_report()
    false_claims = report.total["none"] - report.right["none"]
    assert false_claims <= 3, (
        f"ordinary sentences typed as claims: {false_claims} of {report.total['none']}"
    )
