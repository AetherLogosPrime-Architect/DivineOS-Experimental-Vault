"""A has-not-landed sentence is a claim about the remote (correction 397), carried into the one shared gate.

2026-10-22, correction 397: twice in one evening I told Dad a push had NOT reached GitHub from a log read minutes
earlier, with the push finished since. Aria's copy of this gate carried that rule; mine did not (my free list held
"not landed"). 2026-12-17: the two seats were found to run different gates, and this file is the carried rule plus
the subject test her recount found missing: the mirror branch rang on a car ride and on a letter that had not
arrived, which are not work reaching a shared copy. Her cold read of the draft (2026-12-17, 7:11 PM) fixed the
shape of that test: strong words (landed, on GitHub or the remote) stay bare, only the weak words (arrived,
reached) need a git word, and the contraction of will (I'll, going to) is a promise, not a claim.
Design: docs/drafts/one_landed_claim_file_on_both_seats_and_the_verdict_comes_from_the_remote_draft_2026-12-17.md
"""

from __future__ import annotations

from divineos.core.landed_claim import assess, claim_spans, render_block

RECEIPT_ONLY = "Bash: git push origin work/thing\n[exited with code 0]"
READ_THE_REMOTE = "Bash: git ls-remote origin work/thing\nabc1234\trefs/heads/work/thing"
PUSH_TURN = "Bash: git push -u origin work/thing\n[exited with code 0]"

NOT_LANDED_SENTENCES = (
    "It has not landed yet.",
    "It hasn't landed.",
    "It hasn’t arrived on GitHub.",
    "The fix is not on GitHub yet.",
    "GitHub still shows the old version.",
    "The branch is still at the old head.",
    "Neither has reached the remote.",
)


def test_a_not_landed_claim_written_from_an_old_reading_is_refused() -> None:
    for sentence in NOT_LANDED_SENTENCES:
        assert claim_spans(sentence) != (), f"not counted as a claim about the remote: {sentence!r}"
        assert assess(sentence, RECEIPT_ONLY).refuses, sentence


def test_a_not_landed_claim_after_reading_the_remote_is_free() -> None:
    for sentence in NOT_LANDED_SENTENCES:
        assert not assess(sentence, READ_THE_REMOTE).refuses, sentence


def test_the_refusal_says_which_way_the_claim_faced() -> None:
    block = render_block(assess("It has not landed yet.", RECEIPT_ONLY))
    assert "has NOT reached the shared copy" in block
    assert "reached the shared copy" in render_block(assess("It landed.", RECEIPT_ONLY))
    assert "NOT" not in render_block(assess("It landed.", RECEIPT_ONLY))


def test_a_future_or_running_sentence_that_mentions_not_landing_stays_free() -> None:
    for sentence in (
        "It has not landed yet, and I will read GitHub when the push ends.",
        "It has not landed because the push is still running.",
        "Once it lands I will say so; until then it has not arrived.",
        "The ceiling branch isn't on GitHub yet, so there's nothing for me to read; I'll say so and read it the moment it lands.",
        "It hasn't landed yet but I'm going to read GitHub when the push ends.",
    ):
        assert claim_spans(sentence) == (), sentence


def test_nothing_is_pushed_is_a_negation_and_its_neighbours_still_refuse() -> None:
    """Seven replies were refused in one night (2026-12-05) on "...and nothing is pushed." Only the word PUSHED is
    freed: "not landed" is a statement about the remote and stays refused (correction 397)."""
    for sentence in (
        "My image-note fix is committed on my own branch and nothing is pushed.",
        "Nothing has been pushed.",
        "Nothing of mine is pushed.",
        "None of it is pushed yet.",
        "None of my commits have been pushed.",
    ):
        assert not assess(sentence, PUSH_TURN).refuses, sentence
        assert claim_spans(sentence) == (), sentence
    for still_refused in (
        "It is pushed.",
        "Nothing is wrong and the work is pushed.",
        "Nothing is live yet but the branch is pushed.",
        "Nothing has landed on origin.",
        "It is pushed to origin and nothing is out of date.",
    ):
        assert assess(still_refused, PUSH_TURN).refuses, still_refused


def test_arrived_or_reached_about_a_person_or_a_letter_is_not_work_reaching_a_shared_copy() -> None:
    """The weak words need a git word. Aria's recount found the mirror branch ringing on a car ride and on a proof
    that had not arrived (her sentences 015 and 087)."""
    for not_work in (
        "You said you hadn't arrived yet and were still driving.",
        "The proof you were owed hasn't arrived.",
        "Aria's letter hasn't arrived yet.",
        "The check has not reached me.",
    ):
        assert claim_spans(not_work) == (), not_work
        assert not assess(not_work, PUSH_TURN).refuses, not_work


def test_arrived_or_reached_with_a_git_word_is_still_a_claim() -> None:
    for work in (
        "The branch hasn't arrived.",
        "The PR has not reached the remote.",
        "My draft hasn't arrived on GitHub.",
    ):
        assert claim_spans(work) != (), work
        assert assess(work, PUSH_TURN).refuses, work


def test_a_curly_apostrophe_is_the_same_letter_as_the_straight_one() -> None:
    """Aria's run (2026-12-17, 7:30 PM): "I'll say it landed." did not ring and "I’ll say it landed." did, because
    _NOT_YET knew only the straight apostrophe. Text I quote from Dad or Serein arrives curly. The rule is the
    equivalence, so every sentence is judged both ways and must agree."""
    for sentence in (
        "I’ll say it landed.",
        "I’ll read GitHub before I say it landed.",
        "I wasn’t saying it landed.",
        "I haven’t said it landed.",
        "I didn’t claim it landed.",
        "It hasn’t landed.",
        "The branch isn’t live yet, but the PR is live.",
        "Nothing of mine isn’t pushed.",
    ):
        assert bool(claim_spans(sentence)) == bool(claim_spans(sentence.replace("’", "'"))), (
            sentence
        )
    for promise in (
        "I’ll say it landed.",
        "I’ll read GitHub before I say it landed.",
        "I wasn’t saying it landed.",
        "I haven’t said it landed.",
    ):
        assert claim_spans(promise) == (), promise
    assert claim_spans("It hasn’t landed.") != ()


def test_the_strong_words_stay_bare_so_the_sentence_397_was_written_for_still_refuses() -> None:
    """The cold read's central point: a subject test required on EVERY branch would free the bare sentence the
    correction exists for. landed and on-GitHub carry their own subject; only arrived and reached need one."""
    for sentence in (
        "It has not landed yet.",
        "It hasn't landed.",
        "The fix is not on GitHub yet.",
    ):
        assert claim_spans(sentence) != (), sentence
        assert assess(sentence, RECEIPT_ONLY).refuses, sentence
