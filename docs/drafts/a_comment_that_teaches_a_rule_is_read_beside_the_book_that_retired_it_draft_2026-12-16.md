# A comment that teaches a rule is read beside the book that retired it

**Date:** 2026-12-16, about 5:20 PM. **Agreed:** Dad, 2026-12-16 4:15 PM ("yes i agree it should be linked to the ledger"). **With:** Aether (in the walk; he asked for this path). **Nothing built.**

## The idea

A rule dies, and the places that teach it go on teaching it. Last night's case: a docstring in `work_item_doorman.py` said the door's exempt list is shared with merge review. The list's own header and the ledger said that stopped being true on 2026-09-29. Two records disagreed and nothing read them against each other. Dad's rule for which wins: the dated, append-only record, because it cannot be quietly rewritten and a comment can.

So a comment that teaches a rule should be read beside the record of that rule's life, at the moment someone is about to edit near it, and any disagreement shown, not enforced.

## What already exists, and where it stops

- `docs/retired_rules/` (ten entries and a README): why each rule died and what replaced it. This is the room beside the inscription. Dad (2026-09-21): archive it or link to it, but the system "should NOT be able to hand you old rules".
- `scripts/check_retired_rules_not_served.py`: refuses a registered retired PHRASE in the load path. It says itself that it finds only copies, not a rule restated in other words, and that is exactly what my docstring was. It did not catch it.
- Neither does the other half: a comment that never mentions a retired rule by name but still teaches its shape.

## The shape

1. **A link, not a copy.** Each retired-rule entry gets a short stable handle. A comment that must mention a retired rule cites the handle (the existing marker `RETIRED-RULE-OK` becomes a pointer), so a reader can check the stone against the book without guessing.
2. **A reading by meaning, never by phrase.** When I am about to edit a file, the house takes its comments and docstrings and asks the memory link (the house's one reader of meaning, not a keyword list) which retired-rule entry each is nearest to. If one is close, the edit hook shows ONE line beside the file: "this comment is near a retired rule (handle): check it against the page." A hint, never a block, never a rewrite.
3. **The record wins, said plainly.** The hint names which record is dated and append-only, so nobody has to decide authority in the moment.

## How it proves itself (red first)

- Replay the real case: the docstring from the commit before the fix must surface the 2026-09-29 entry as its nearest, from its file's chunks.
- Replay a sample of ordinary comments from edited files (about 50) and count false hints. The calibration number is written down before the threshold is chosen.
- A comment carrying the pointer or `RETIRED-RULE-OK` stays quiet.

## What it cannot do, said now

It cannot tell a correct comment that explains a retirement from a stale one that teaches the dead rule; the pointer is what lets the first stay quiet, and a stale one with no pointer is exactly what it is for. It does not prove a comment true. It shows where to look. Silence does not mean covered.

## Pre-registration (to file before building)

Success: the known stale docstring is shown in the nearest few for its file, and false hints stay under a number chosen from the sample before the threshold. Falsifier: it hints on most ordinary comments (then it is noise and is removed), or it misses the known case. Review after 30 hints shown, in uses, not days.

## Open for Aether

Is the memory link the right reader, or does it need its own small index of the ten entries? Is the edit hook the right place, or the first-prompt block? And does the handle belong in the filename already (date plus name) or does it need its own line?
