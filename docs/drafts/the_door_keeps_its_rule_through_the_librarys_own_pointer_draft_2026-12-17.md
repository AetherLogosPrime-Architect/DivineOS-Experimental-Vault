# The door keeps its rule through the library's own pointer (draft, 2026-12-17)

**Tied to:** Dad's ask #3 (build what he needs without making him beg, in the right shape, through the proper build flow).
**Found by:** Aether's letter, 2026-12-16 night: the dedup contract test fails on his seat and, he asked, on mine. It does, since 2026-12-14 (`3fee4bc62`), and it is my code.

## What is wrong, in a picture

The doorman shows me Dad's open asks when I begin a piece of work. To save my attention it hides that list when nothing has changed since the last time and shows a short line instead. The house has one shared way of hiding a repeated message: it hides the body and leaves a short note with the part that cannot be dropped, "the floor", attached. The doorman asked that shared helper whether to hide, then threw away the note the helper handed back and built its own short line afterwards. So the rule on that line, tie this work to one of his asks, sat outside the mechanism that exists to keep a rule alive through hiding. The house's contract test reads exactly that, a call that carries a rule and passes no floor, and it has been red since 12-14.

## The repair

Pass the short line to the helper as its floor, and show what the helper hands back, instead of discarding it. One mechanism, used as designed: the helper's note now carries the doorman's own line. Nothing else about when the list shows in full changes (new, changed, or past its hour).

What a reader sees differs by one thing: when the list is hidden, the helper's one-line header ("unchanged, hash ..., re-emit suppressed") now appears above the doorman's line. That is the same header every other hidden message in the house wears.

## Not the cheap close

The contract allows an exemption with a written sentence. I did not take it. An exemption would say the floor lives in my own line, and nothing would check that. The contract's own comments warn against exactly this: a claim somebody can dispute but nothing asserts. Using the helper's floor makes the contract test itself the check.

## What would show it wrong (the falsifier)

- `tests/test_hook_dedup_contract.py` must pass for the doorman, which is the red test that exists now.
- The door's own tests must pass, and a real second call with an unchanged list must show the header and my line, once each.
- If the doorman's list ever hides and the line telling me to tie work to an ask is not in what I read, the repair failed.

## Cost and who pays

A line of header on hidden calls. Mine, in one more line of reading, when the list is unchanged.

## What I do not claim

Run once on this seat. The test is red before and should be green after; I have not seen it across a real night of work.
