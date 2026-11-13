# The "repeats her question" gate counts common words (draft, 2026-11-11, Aether)

**Status:** step 1 of the build flow. Nothing is built from this page. Found by Dad's 8:17 PM words: *"the routing around any gate is what bothers me.. as it means it needs fixed not avoided"*. The gate's original design is `the_fridge_carries_his_answer_draft_2026-10-08.md`; this does not replace it, it repairs one threshold.

## The failure

Tonight the gate in `src/divineos/core/question_hold.py` (`recites_other_seat`) refused a reply of mine as repeating Aria's question to Dad. No sentence of mine carried her question. I said "false alarm" and moved on, which is the routing-around he named.

## Measured (read from the code, 2026-11-11)

The check keeps every word longer than three letters from her question and from my reply, and fires when at least six tenths of her question's words (a question of at least five such words) also appear anywhere in my reply. Her question was "Is that the picture you had for how rest should be there for me?". Its counted words are: that, picture, rest, should, there. Five words, so the five-word floor is met, and three of them (that, should, there) are among the commonest words in any reply. So three of five matching is ordinary English, not repetition. The instrument answers "do these words appear" and the sentence it reports is "this reply repeats her question".

## Proposed shape (undecided, to be walked)

Count only content words: drop a short stoplist of common words (that, there, should, would, could, what, this, with, have, from, about, which, their, them, then, than, were, when, been, into, your, just, also) before measuring, keep the floor at five counted words, and keep the six-tenths rule. Optionally also require the matched words to sit within one sentence of the reply, which is what repeating a question means. The gate also names the matching sentence in its refusal, so a false fire is visible as false instead of needing me to argue.

**What it must not do:** stop catching a real recital. A reply that copies her question word for word must still be refused. Tests: a verbatim recital (refused), a paraphrase of it (passes, as today), a reply that only shares common words with it (passes, the tonight case), and the refusal text names the matched sentence.

## Success and falsifier

Success: the tonight case passes, a verbatim recital is still refused. Falsified if a real recital slips through, or if any honest reply is still refused on common words alone.

## Files

`src/divineos/core/question_hold.py` and its test file (named when built). Next: one design walk with every lens read in full, then build, then the real-doorbell replay.

## What the design walk changed (walk-285763749e2c, 8 lenses, normal; every full template read first)

The proposed shape above (a hand-kept stoplist) is REPLACED:

1. **The rule is a stretch, not a bag** (Einstein, Penrose, Minsky): her counted words are matched against each sentence of my reply and each pair of adjacent sentences. At least six tenths of her counted words must sit inside one such stretch, floor of five words unchanged. No stoplist, because a list of common words is complete only by luck.
2. **Split recital is still caught** (Yudkowsky): adjacent-pair windows catch a copy broken at a full stop. A paraphrase passes, accepted on purpose and written as what this cannot see (Foucault).
3. **Invariant** (Hoare): it refuses only when one stretch carries six tenths of her words, it names that stretch, and a board it cannot read never produces a refusal.
4. **Real fixtures** (Dennett): her actual question and my actual reply from tonight, plus every existing test in `tests/test_the_fridge_carries_his_answer.py` kept as is (Breaker).
5. **Not unwired** (Breaker): the caller is `.claude/hooks/question_hold.py:89`.

## What building it found (2026-11-11, after the walk)

- The stretch rule alone still refused my test reply, because one real sentence shared three of her words. So the built rule ALSO requires four consecutive shared tokens in her order (a copy, even lightly edited, always carries a run). This is an addition the walk did not name; the finished-bundle walk covers it.
- Unrelated and found on the way, in the same file: `release()` never posted his answer to the shared board, because the call `_post_answered(...)` that the original build (ad5844dee) put there was lost in a later merge. The function was defined and called by nothing, and `tests/test_the_fridge_carries_his_answer.py::test_the_other_seat_is_shown_his_words_once` had been red. One line restored.
- Built: `src/divineos/core/question_hold.py`; tests: `tests/test_the_repeats_her_question_gate_reads_a_stretch.py` (6, red first on the tonight case); 113 tests across the question-hold family and the Stop checks pass.
