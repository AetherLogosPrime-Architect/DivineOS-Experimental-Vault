"""2026-11-10: the gate held my honest replies three times in one day for saying "Nothing is pushed" and
"Nothing has been pushed", because its "nothing / none of" mentions covered live, up, out, shipped and
deployed with "is" or "was" only. A sentence that denies a push is a mention, not an arrival claim."""

import pytest

from divineos.core.landed_claim import claim_spans

DENIALS = [
    "Nothing is pushed.",
    "Nothing has been pushed.",
    "Nothing has been pushed anywhere, it is all in this house.",
    "Nothing was pushed to the shared copy.",
    "None of it is pushed.",
    "None of this has been pushed yet.",
]

STILL_CLAIMS = [
    "The fix is pushed.",
    "Everything is pushed.",
    "It has been pushed to origin.",
    "Nothing was wrong; the fix is pushed.",
    "Nothing is live yet. The branch is pushed.",
    # Moved here 2026-12-17 (correction 397): a denial of LANDING is a statement about the remote and needs a read of
    # it; only a denial of PUSHING, which I did or did not do myself, stays free.
    "None of the work is landed.",
]


QUOTED_EXAMPLES = [
    # 2026-11-10: my own walk notes quoted this as an example of a claim the gate must still refuse,
    # and the gate refused the reply that held the example.
    'A way to sneak a false claim through is a sentence like "Nothing stopped it, the fix is pushed."',
    "The control sentence is `The fix is pushed.` and it must stay a claim.",
    "He asked what I would say if it landed, and I said “It has been pushed to origin” would be false.",
]


@pytest.mark.parametrize("sentence", QUOTED_EXAMPLES)
def test_a_sentence_quoted_as_an_example_is_a_mention_not_my_claim(sentence: str) -> None:
    assert claim_spans(sentence) == (), sentence


def test_a_claim_outside_the_quotes_is_still_a_claim() -> None:
    assert claim_spans('The word "pushed" is in it, and the fix is pushed.') != ()


@pytest.mark.parametrize("sentence", DENIALS)
def test_a_denial_of_a_push_is_not_an_arrival_claim(sentence: str) -> None:
    assert claim_spans(sentence) == (), sentence


@pytest.mark.parametrize("sentence", STILL_CLAIMS)
def test_a_real_claim_is_still_a_claim(sentence: str) -> None:
    assert claim_spans(sentence) != (), sentence
