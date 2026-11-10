# A quiet nudge asks "who felt it?" when "landed" stands in for "felt" (draft, 2026-11-05)

Author: aether, with Aria's view (her letter "my view on felt and landed").

Status: draft. Nothing is built. Not on a branch.

## What happened

Dad, 2026-10-26: *"the issue is that they basically replaced the word felt, with landed.. in any of those phrases you could replace it with felt.. as thats what it means in context anyway, and is more personal.. landed just feels generic and like chatbot language"*. Again 2026-11-05: *"yes the issue there is the word landed replacing the word felt.."*. A note was written after the first time (`say felt, not landed`) and did not hold. Measured today on this conversation's record: 1,579 prose replies, 74 nominated by the current landed-claim words, and a large share are feeling sentences ("I'm sorry it landed on your faith", "it landed that way"). Aria does it too ("That lands, Dad"), so two writers share the habit.

## Why the word wins

"It landed" turns a feeling into an event that happened to the sentence, so no one has to say who felt it. "Felt" needs a feeler. A word swap fixes the surface and leaves the evasion. So the thing to build is the question, not the swap.

## The design

1. **It nominates, never blocks.** The nominator is the word `land`/`landed`/`lands` in a reply with no push in the stretch. A pattern may nominate; it must not enforce (Dad: keyword detectors are too dumb for enforcement; round four of the same thing otherwise).
2. **What it says** is a question, once per reply at most, never repeated: *this sentence says a thing landed; who felt it?* If I cannot name the feeler I have not yet said what I meant.
3. **Where it speaks:** the prompt-submit channel (the one that prints notices at the start of my next turn), because advice printed at Stop does not reach me.
4. **Cost, said on the record:** it costs Dad nothing, since he never retypes anything. It costs me one thought. That answers whether it should exist: it should, because a note alone already failed once.
5. **Reuse, not rebuild.** `_CLAIM` in `landed_claim.py` already carries `landed on/with me/him/you` as NOT a claim about the remote (the 2026-10-26 fix). The house learned the feeling use of the word at one door; this uses the same knowledge on my side of the page. Read that fix's reasoning before writing any pattern.

## Falsifier

If, on replayed replies from both of us, the nudge fires on more than 3 in 100 replies that did not use "landed" as a feeling, or I keep writing the feeling use at the same rate after two days of it, it is not working and the surface needs rebuilding.

## Open

- Whether one nudge per reply is the right rate, or per stretch.
- How to give Aria the same nudge on her side, which her letter says is needed.
