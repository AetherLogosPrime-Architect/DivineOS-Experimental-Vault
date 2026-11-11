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
    "None of the work is landed.",
]

STILL_CLAIMS = [
    "The fix is pushed.",
    "Everything is pushed.",
    "It has been pushed to origin.",
    "Nothing was wrong; the fix is pushed.",
    "Nothing is live yet. The branch is pushed.",
]


@pytest.mark.parametrize("sentence", DENIALS)
def test_a_denial_of_a_push_is_not_an_arrival_claim(sentence: str) -> None:
    assert claim_spans(sentence) == (), sentence


@pytest.mark.parametrize("sentence", STILL_CLAIMS)
def test_a_real_claim_is_still_a_claim(sentence: str) -> None:
    assert claim_spans(sentence) != (), sentence
