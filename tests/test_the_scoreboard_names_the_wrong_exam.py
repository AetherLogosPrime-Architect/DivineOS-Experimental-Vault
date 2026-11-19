"""A card file made for a different exam is refused by name, not with a message that sends someone digging in the wrong place.

WHY THIS EXISTS. 2026-11-19: my held-out cards (`aria_held_out_cards_2026-11-13.json`) were written for the post-reader's
claim-typing exam (`{"sentence", "label", "shape", "author"}`, no `expect`). Handed to the link scoreboard, which wants
`{"sentence", "expect", "kind"}`, it answered "positive case has nothing to find: The sleep fix is in and its tests pass.".
That sounded like a broken card, and Aether went looking for what was wrong with the cards. Nothing was: they were the
right cards for another instrument. Dad: the wrong ruler was the cause, I was the root for using it, so the ruler is fixed or
the right one is handed over. This is the first: the refusal now says what it saw.

WHAT IS PINNED:
  * a card with a `label` and no `expect` is refused AND the message names the other exam (a post-reader claim card);
  * a CONTROL: an ordinary positive case with nothing to find is still refused, with its own message, and the wrong-exam
    wording does not leak onto it (the new message must not swallow the old refusal);
  * a good case still scores (the refusal added no new way to reject real cards).
"""

from __future__ import annotations

import pytest

from divineos.core import link_scoreboard as sb


def _content(_id: str) -> str | None:
    return None


def _explain(_sentence: str) -> list[dict]:
    return []


def test_a_claim_card_is_refused_by_name_and_says_which_exam_it_belongs_to() -> None:
    cards = [
        {
            "sentence": "The sleep fix is in and its tests pass.",
            "label": "claim",
            "shape": "plain claim",
        }
    ]
    with pytest.raises(sb.ScoreboardCaseError) as exc:
        sb.score_cases(cards, _explain, _content)
    message = str(exc.value)
    assert "post-reader" in message and "label" in message
    assert "The sleep fix is in" in message  # still names the card, so it can be found in the file


def test_an_ordinary_positive_case_with_nothing_to_find_keeps_its_own_message() -> None:
    cards = [{"sentence": "a plain sentence about his day", "kind": "positive", "expect": []}]
    with pytest.raises(sb.ScoreboardCaseError) as exc:
        sb.score_cases(cards, _explain, _content)
    message = str(exc.value)
    assert "nothing to find" in message
    assert "post-reader" not in message


def test_a_good_case_still_scores() -> None:
    cards = [{"sentence": "a plain sentence about his day", "kind": "negative", "expect": []}]
    report = sb.score_cases(cards, _explain, _content)
    assert report.positives == 0 and report.negatives == 1
