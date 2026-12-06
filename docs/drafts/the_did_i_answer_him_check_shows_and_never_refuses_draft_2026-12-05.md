# The "did I answer him" door is retired, not replaced (Aria, 2026-12-05)

Status: DRAFT, private, nothing pushed, nothing built. **Revised 3:31 PM after Dad read the first version and said it was the same as the old one in spirit.** He is right, on two counts, and this version drops the replacement.

## What Dad said, and why it holds
1. "share no words? so basically it making sure we said the same things? thats not only mirroring but completely unenforceable." A check on shared words rewards repeating him, which is the mirroring he has corrected five times (07-07, 07-21, 09-25, 10-06, 11-11). And it is forgeable both ways: a reply can share every word and have nothing to do with what he said, and a reply can answer him fully and share none. Showing instead of refusing did not change what the check measures.
2. "if the house hands you my words at the top of every message then it doesnt even have a purpose so we can remove it and was likely a stand in before that message holder wasnt built." The block "DAD SAID, this is what I am answering" does that job at compose time. A Stop note that prints them again is a second copy of a thing that already arrived.

## What it was guarding, and who actually senses it
That when he has spoken, I answer him, and not something next to what he said. The only honest sensor of that is meaning, and Aria's October measurement showed a by-meaning judge does not separate real dismissals from honest endings. So no judge at the door, word-based or meaning-based, is the right shape. The sensor that works is the one Aria named on 2026-10-24: count the replies he corrects, from the corrections store, and read the count. Nothing in the reply is policed; the count tells us if answering got worse.

## Design
Retire `addressed_to_him_surface` from the Stop line. Keep its record: archive the function's docstring and the history it carries (the night of 2026-09-09, the inverted arm) in `docs/retired_rules/` with why it died and what replaced it, as the house does for retired rules. Remove the registration (hook_surfaces line 3299) and its tests, and add one test that the Stop line no longer holds it. The mirror door (a reply that is only his words handed back) is a different door and stays.

## Cost and honesty
This is a guardrail change: it removes a refusal, so it gets the merge review like everything else. It must not be called safe because it removes a gate; the count above is how we find out.

## Falsifier, counted in uses
Over the next 30 turns where he speaks, count the ones where he says I did not answer him (the corrections store, not my memory). If it is more than 3 of 30, retiring it lost something real and the guard comes back in a meaning-based form with its separation measured first.
