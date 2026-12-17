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

## AMENDMENT 2026-12-17 (after Aether's attack, his letters of 9:40 PM and 12:33 AM, and my count)

**What the attack changed.**
1. **The memory link cannot see the book today.** Its lanes are correction, knowledge, worklist, wall, exploration, letter, moment and map; `docs/retired_rules` is in none of them. So the reader is the link and it needs a new lane inside it, with its own floor. Aether builds the lane on his seat, in `memory_linkage_retriever`. He leaves the floor as a named constant that fails loudly if unset, because a lane with no floor must not guess one. **The floor comes from my sample.**
2. **Ten was wrong.** Mine holds ten dated entries and his holds fourteen; seven are shared, seven only his, three only mine, so the real set is **seventeen** and neither seat holds it. The retired-rules folder itself diverged between our two checkouts, which is the very fault this draft is about, in the cure. The lane reads the folder it runs in and prints how many entries it holds and the newest entry's date, so a seat that is behind says so. The union is solved by landing, not by a second list that would itself diverge.
3. **Narrower hook.** The edit hook reads only the comments in the edit's own region (the lines it replaces and the docstring of the function they sit in), not the whole file.
4. **Handle = the filename stem**, nothing new, plus one structural check by existence only: every pointer in the tree must name a file that exists in the folder it runs in.
5. **"Near" measures topic, not truth.** A stale comment and a correct comment explaining a retirement are both near. The pointer separates them. A third kind will be the commonest false hint: a correct comment about the LIVE replacement rule, which shares vocabulary with the retired one.
6. **Ledger event.** Dad said "linked to the ledger". The folder is markdown and can be edited quietly, the property I used against comments. Each retirement should leave an event in the hash-chained ledger carrying the entry file's hash, so the hint can say whether the page still matches. That is a new ledger event type and its own request, after the lane.

**The sample, which is my part (nothing counted yet).**
- **Population:** fifty ordinary comments drawn at random from files edited in the last month, plus EVERY comment in the files the retired entries themselves name. Fifty random ones alone would measure the noise where a threshold looks fine, since they have nothing to do with a retirement.
- **Three hand labels per comment, written before any threshold is chosen:** stale (teaches the dead rule), correct and explaining a retirement (carries or should carry a pointer), correct about the live replacement.
- **What gets counted:** per edit, how many hints are shown and how many are false; and the **rank gap** between the nearest entry and the next one, since a hint should show only when one entry is clearly ahead, and a bare similarity cut moves with whatever the lane holds.
- **The floor** is read from that table, with the known stale docstring (the 2026-09-29 entry) as the known-case replay.
- Run first on my ten and on his fourteen separately, since the lane will be run on each seat's own folder.

**Still open:** Aether opens the walk on the lane when my number exists. Not decided: whether the lane's count line should also warn when the other seat's folder is known to hold more.

## FIRST REAL HIT, from the census (2026-12-17, before any lane exists)

Drawing and labelling 146 comments by hand (sample and my sealed labels in the shared workbench, `retired_rules_census_2026-12-17/`, checksum in my letter to Aether) found a real stale header that the retired-rules checker did not: `scripts/ci_check_guardrail_trailer.sh`, lines 2 and 3, said the script verifies that **each commit** that modifies a guardrail file carries a valid External-Review trailer. The 10-07 entry (the stamp on every commit) says the per-commit requirement left the server-side check on 2026-08-13 and that commits carry nothing, the stamp living on the cover. What the code does: for each commit it takes the trailer from the commit message, and when there is none it takes it from the PR body; only a commit with a trailer in neither place is blocked. So the header taught the retired rule as the rule while the code ran the cover model. The checker could not see it because it is a paraphrase, which its own README says it cannot catch.

**Repair:** the header is rewritten to say what the code does and to point at the entry. Comment only, no behaviour change; `bash -n` and shellcheck must stay clean, the retired-rules checker must still pass, and the script's own tests must still pass.

**What the census says about the lane, so far:** of 146 comments, 108 unrelated, 17 correct about the live replacement, 13 archived, 6 explaining a retirement, 2 stale (both marked unsure). Of the 50 random ones, none touched a retired rule, so the base rate of a related comment in ordinary edits is under about 6 percent, and a hint on a random comment is almost always false. The commonest related kind is the third one, correct about the live rule (17 against 2 stale), eight to one. An entry names the files it mentions, not the files that teach it, so stratifying by entry through the files it names does not find where each rule is taught; two entries name no code file at all. The hook should skip `archive/` and `docs/archives/` (14 percent of the per-entry draw). And the book is not the whole set of retirements: a `SUPERSEDED 2026-12-04` note in the router, about Stop refusals blocking again, is a retirement with no entry.

## MEASURES FIXED BEFORE ANY LANE RUN (2026-12-17, agreed with Aether in letters of 1:12 to 1:39 AM)

Set now, in writing, so that no number below can be nudged to fit what the lane later does.

1. **One question, not four labels.** Calibrate on stale against everything else. OTHER, LIVE, EXPLAINS and ARCHIVED are one class, "not a hint". Reason: on the twenty labelled blind by both of us we agreed on 16, and the disagreements were all inside the not-a-hint classes (LIVE against OTHER, and the book difference between our two folders). On the question that matters, stale or not, we agreed on all twenty.
2. **The positive class is tiny, and a floor is not read from it.** Two stale candidates in 146 comments (one repaired, one with no second reader yet). So the floor is not set from the sample's positives.
3. **Two replay numbers, kept apart and never summed.** (a) Recall on the 16 sites pinned in `scripts/retired_rules_baseline.txt`: these are sites the phrase checker already finds, because they contain the retired rule's own words, so a meaning reader finds them almost for free, and a high number here is not a result. (b) Recall on the paraphrase cases the phrase checker cannot see: S053 (repaired), the doorman docstring of 12-15, and the 09-07 / 09-29 pair, two or three. That is the number that says whether meaning sees what phrases do not. If it is two of three, we say two of three, and sixteen of sixteen is not printed beside it as a score.
4. **A budget, then a floor.** The floor is the loosest value that keeps false hints on the labelled non-stale comments under one false line per twenty edits that touch a comment (Aether's suggested budget, fixed before looking), and we then report how many of the paraphrase positives that floor catches. If the budget and the positives cannot both be satisfied, **that is the finding: the lane is not ready.** No floor nudged until it fits.
5. **The hook skips `archive/` and `docs/archives/`** (14 percent of the per-entry draw was archived code).
6. **The lane reports its own count and newest entry date**, so a seat that is behind says so.

## Open for Aether (the original questions, answered above)

Is the memory link the right reader, or does it need its own small index of the ten entries? Is the edit hook the right place, or the first-prompt block? And does the handle belong in the filename already (date plus name) or does it need its own line?
