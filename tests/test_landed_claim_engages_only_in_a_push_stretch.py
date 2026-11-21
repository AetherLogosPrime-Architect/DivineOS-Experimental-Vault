"""2026-11-21: the landed-claim gate refused two honest replies of mine in a stretch that ran no push at all.

"it landed on a real desktop" (a Windows install reaching its desktop inside a practice machine) and "I would have
pushed the neighbour's" (pushing a stuck car in neutral, Dad's story). Neither said anything about the shared copy.
Dad: "fix that false alarm its an obvious keyword detector."

The gate exists to stop me announcing a push that is still running, and a push that is still running needs a push.
So it engages only when the action stream of the stretch holds one, which is item 2 of
docs/drafts/the_landed_claim_gate_becomes_a_receipt_gate_draft_2026-11-05.md (walked twice, never built until now:
"World A: no push ran in the stretch. The gate does not engage; quiet"). The words still only nominate; what decides
is what I did.

STATED LIMITS (kept from that draft, not fixed here): a push that finishes in a LATER stretch, and a push made by a route
other than the three the gate knows, are outside this gate. And in a stretch that DID push, a figurative use of the
word is still nominated; the meaning layer that would spare it is a separate piece (the post reader's model is not
running live yet).
"""

import pytest

from divineos.core.landed_claim import assess

TODAYS_FALSE_ALARMS = [
    "Windows installed all the way through this time, past the spot where it crashed, and it landed on a real desktop with the account.",
    "If I'd pushed the first car I came to, I would have pushed the neighbour's, because the name-matching bug meant two rooms looked like the same car.",
]

A_STRETCH_WITH_NO_PUSH = "Bash: python -m something\nRead: some_file.py\nBash: ls\n"

STRETCHES_WITH_A_PUSH = [
    "Bash: git push origin live/branch\n",
    'Bash: git -C "C:/DIVINE OS/DivineOS-Experimental" push origin live/branch\n',
    "Bash: gh pr create --draft --title x\n",
    "Bash: bash scripts/divineos_push.sh origin live/branch\n",
]


@pytest.mark.parametrize("sentence", TODAYS_FALSE_ALARMS)
def test_a_stretch_that_ran_no_push_is_never_refused_for_a_word(sentence: str) -> None:
    verdict = assess(sentence, A_STRETCH_WITH_NO_PUSH)
    assert verdict.refuses is False, sentence
    assert verdict.claimed == (), "the gate did not engage, so it nominated nothing"


def test_a_bare_arrival_word_in_a_stretch_that_ran_no_push_is_outside_this_gate() -> None:
    """A named limit, pinned so it is a decision and not a surprise: no push in the stretch and no destination named."""
    assert assess("The fix is pushed.", A_STRETCH_WITH_NO_PUSH).refuses is False


@pytest.mark.parametrize(
    "sentence",
    [
        "The fix is pushed to origin.",
        "The ritual-buffer push has landed on the remote.",
        "The fix has landed on origin.",
        "The PR has landed.",
    ],
)
def test_a_sentence_that_names_the_shared_copy_stays_guarded_even_in_a_stretch_with_no_push(
    sentence: str,
) -> None:
    """The first walk's finding: the push may have started before he last spoke, so naming the destination keeps the
    sentence in the gate's sight whatever this stretch did."""
    assert assess(sentence, A_STRETCH_WITH_NO_PUSH).refuses is True, sentence


@pytest.mark.parametrize("stream", STRETCHES_WITH_A_PUSH)
def test_a_claim_in_a_stretch_that_pushed_is_refused_until_the_remote_is_read(stream: str) -> None:
    verdict = assess("The fix is pushed to origin.", stream)
    assert verdict.refuses is True


def test_a_claim_in_a_push_stretch_is_cleared_by_reading_the_remote() -> None:
    stream = "Bash: git push origin live/branch\nBash: git ls-remote origin live/branch\n"
    assert assess("The fix is pushed to origin.", stream).refuses is False


def test_an_unreadable_stretch_is_could_not_check_never_a_quiet_pass() -> None:
    verdict = assess("The fix is pushed to origin.", None)
    assert verdict.could_not_check is not None
    assert verdict.refuses is False
