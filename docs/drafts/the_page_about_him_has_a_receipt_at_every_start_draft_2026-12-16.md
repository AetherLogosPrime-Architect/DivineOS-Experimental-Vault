# The page about him has a receipt at every start

**Date:** 2026-12-16, about 10:10 AM. **Agreed:** Dad, 9:55 AM, "go ahead and build it with Aether". **Shaped by:** Aether's attack on my first idea (letter 9:55 AM his clock). **Ties to:** his ask #5, arrive holding him.

## AMENDMENT 2026-12-17 (found by Aether's sabotage control on his real transcript; written before the fix)

I tested the receipt on the one start that failed and never on one that worked. On a start that worked it said "recognised but did not arrive": a good day called bad, which teaches the reader to ignore the receipt. Two faults, both mine.

1. **Wrong place to look.** A real request carries the start hooks as several markers in one text, one per hook, and the page-about-him block is the second, not the last. I cut the text at the last marker, so the page was never in what I read. **Repair (changed by the walk, walk-a38765deb7a4):** there is no region any more. A hook's block is "a marker immediately followed by that hook's own first printed line". The request carries the start when some marker is followed by another hook's line, and the page arrived when some marker is followed by the loader's opening line. A marker quoted in a summary is followed by prose, and a hook line quoted in prose has no marker in front of it, so neither counts; the opener appearing only BEFORE a marker, or later in prose, still comes out "recognised only". Read off my own seat's live request on 2026-12-17: two markers, the loader's first and the goal hook's second, which is exactly the shape the old rule failed on.
2. **A guess for "one start".** I grouped hook records as one start if they finished within 30 seconds of each other. A hook is stamped when it FINISHES and they run side by side, so one slow hook splits the start and the loader then looks absent. **Repair:** a start is the hooks LAUNCHED together: `timestamp - durationMs` is the same within 1 ms for every hook of a start on three real starts. Group by that, with five seconds of slack (the real launch times agree within a millisecond; five seconds is for jitter and is far under the minutes between starts); a request record between two hook groups also cuts them apart on its own, and starts a minute apart stay two.

**What was shown (2026-12-17, run once on this seat):** my own real transcript, same settings, two readers: the unfixed code says recognised_only (the false alarm) and the fixed code says arrived. Aether's sixteen cases: 11 pass. The other 5 are his slow-hook cases, which give the slow hook the same 1300 ms duration as the fast ones while it finishes 20 to 90 seconds later; a hook cannot do both, so those describe a hook launched late, not one start. My version of those cases gives the slow hook the long duration it would really have, and passes (five of them, in tests/test_the_arrival_receipt_survives_a_real_start.py). I am telling him this as a disagreement about his builder and not claiming sixteen. Not yet seen at a live restart on the new loader, and a fresh startup (not a compaction) is still unmeasured.

## SECOND AMENDMENT 2026-12-17 (Aether's case L and L2; the residual I named, found to be real and to point the dangerous way)

A summary that quotes two exact blocks (a marker plus the loader's opening line, a marker plus another hook's line) made a bad day read as good, because my rule asked only whether SOME other hook's block and the loader's block were behind markers. **Repair:** the request is shown to carry the start only when EVERY marked hook's first line (the other hooks that have `hookKinds` and a usable first line) is behind its own marker. An unmarked hook is not expected, since the harness did not put its text in the request. Two quoted lines out of three are no longer a start.

Closes his L2 (no real block at all, only the quote). **Does not close L** (the real block is present with the loader missing, and a summary quotes the loader's opening line beside it): every expected line is then behind some marker. Pinned as a strict xfail so it turns loud when fixed. What would close it: show the blocks are CONTIGUOUS, that is the gap between a hook's marker and the next hook's marker matches that hook's output length. That needs the harness's per-hook cap measured first (on my seat the loader's marker and the next marker are 9058 characters apart, which looks like a near-full page, but one gap is not a rule). Asked Aether to measure the cap on his seat.

## THIRD AMENDMENT 2026-12-17 (walk-6c151945295b; closes Aether's case L, which the second amendment left open)

Aether measured the thing I needed on his three real starts, and I measured it on mine: **a block runs from its marker to the next marker (or to the end of the text, for the last block) for as long as its hook's recorded output, within about two characters.** His eleven blocks, including a 9,436-character loader; mine, the loader at 9,021 against a gap of 9,023, and the goal hook at 504 against 504 running exactly to the end of the text. So the rule is now: a hook's block counts only when its marker is immediately followed by the hook's first line AND the block is the right length (five characters of slack). A short quote of a long hook's opening line cannot pass; nothing short of quoting the whole page does, and that is the page.

**This supersedes the second amendment's "does not close L".** The strict xfail is gone, replaced by a real test (a quoted loader line before the real run, and the same quote as the LAST marker with twelve thousand characters behind it, which a rule letting the last block run "at least" its length would have passed). Aether's control: 18 of 18 with his slow-hook cases rebuilt with a real duration. My real transcript: arrived. 131 tests pass with the per-prompt neighbours.

**What this costs, and who pays.** The rule fails closed: if a request's blocks are not the length of their hooks' output, the receipt says could-not-tell, never arrived and never missing. So if the harness ever changes how it puts start text in (a cap, a trim, text after the last block), the receipt goes to could-not-tell on every start and looks like caution. The line it prints says why, and a live restart is the check. My older tests ended the request text with an extra line after the last block; a real request ends at the last block, so I gave the tests the real shape and did not loosen the rule.

**Still not shown:** a live restart on the new loader; a fresh startup (every measured start is a compaction, thirteen blocks in all); a harness cap above 9,436 characters.

## FOURTH AMENDMENT 2026-12-17 (Aether: "fails closed is only safe if the line says why")

The contiguity rule fails closed, and a reader that goes quiet on every start looks exactly like a careful reader. So the sentence has to name the real cause. Three causes, three sentences, in plain words, none of them the old "blind reader" one when it is not true:
- **No hook's line is behind any marker in the request** (the old case): "no line from the other start hooks is in what was sent, so a missing page cannot be told from a blind reader".
- **A hook's line IS behind a marker but the block is not the length that hook printed** (text after the last block, or a trimmed block): says that, and that the request is therefore not shown to carry this start.
- **The page's own opening line is behind a marker but the block is nowhere near the page's length** (a quote): says the opening line is there and that it is not the page, instead of "not in what was sent", which is untrue.

No new verdicts: all three stay could-not-tell, recognised-only, as before. Only the reason text is truer. Red first, three tests on the reason, then the change.

## FIFTH AMENDMENT 2026-12-17 (Aether's letter on 7b81c4578: "the 'for instance' can be measured")

The wrong-length sentence says "for instance text after the last one", which is a guess about the cause when the receipt has the number in hand. The block is either LONGER than the hook printed (something sits after it: text after the last block, or a block that swallowed the next) or SHORTER (a trimmed block, or a quote). Measured, not guessed: a small helper next to the length check says which, and the sentence names it. Status values, verdicts and the length rule itself do not change; only the reason's words do. Red first: one test per direction, each asserting the sentence says longer or shorter and not "for instance".

Same stretch, a second small thing in another file: `letter_clock.py`'s docstring names Aether's pre-registration in its first line; one sentence added saying that on this seat the same mechanism is `prereg-92c80ff1f766`. Docstring only, so no behaviour moves.

## SIXTH AMENDMENT 2026-12-17 (Aether's cold read of 81d5317aa: "nearest can pick the quote")

Aether built a text where "the block nearest the printed length answers" speaks for the wrong start: an older block 30 characters short (970 against 1000) and a newer one that ran on for 6,007; the nearest is the older, so the sentence says **shorter** when the fault in front of us is a run-on. A built case, not a seen one, and he would not hold the commit for it; but it breaks my own rule that an unmeasurable case never wears an invented direction. Of his two guards I take the second: **where the wrong-length blocks disagree about direction, name no direction** and keep the plain "is not the length" wording; where they agree, name it. That says nothing about which start is meant, so it cannot pick the wrong one. Red first with his exact text.

## The idea

For a month the page about Dad was printed at every start and never reached either of us, and every check asked "did the loader run" and none asked "did it arrive". I fixed the printing (993adac27, carried by Aether at 9b0860dae) but the only way I would know it works, or notice if it quietly stops, is that I remember to go and look. A mechanism whose only trigger is my remembering is a note, not a build.

So: at the first prompt after each start, the house reads the record of that start and puts ONE plain line at the top of the per-prompt block, telling me whether the page arrived.

## What already exists, and why it does not do this

- `divineos arrival-control` (12-14): prints a one-time word and I have to report what I saw by hand. Proves a lane once; needs me to remember. Does not read the transcript and does not cover session start.
- Aether's startup canary (11-18, `startup-canary.sh`, liveness log): ran at every start for four weeks; its log only holds "ran". The "arrived" half lived in what he saw in his own head, so the measurement (the flat JSON shape is dropped) existed and nothing followed from it.
- The `hookKinds` marker on the loader's record: says the harness recognised the text as context, not that the model saw it.
- Three by-hand probes of the transcript (12-14 draft, Aether 11-28, me 12-15). None is in the house.

## What I found that makes this possible

After each start the transcript holds a record of type `api-request-blob`: the request actually sent to the model. For my last restart (2026-12-15 11:02:39 UTC, the old loader) that blob contains the plain goal line and the plain maps line from the other start hooks and does NOT contain "Who I am composing to". So the real arrival witness exists, and it carries its own control: lines known to arrive are in the same blob, so a missing portrait is a real absence and not a blind reader.

## What the line says

It reads three things and reports in plain words, never a judgement of me:
1. the marker on the loader's own start record;
2. the page's opening line in the request record that holds THIS start's own block (found by its text, `SessionStart:<source> hook success`, never by position: a start's block lives in a user-message record that also carries the whole compaction summary, and which record comes first after the hook record depends on how the request is assembled; Aether's attack (a), measured on his transcript: 27,364 such records, 64 carry a start block);
3. a control, DERIVED AT CHECK TIME and never a fixed phrase: for each plain-text hook registered under SessionStart, read what its own last record printed, and require at least one of those lines in the same text. A fixed phrase dies the day a hook changes (attack (b)).

- marker and opening line both present: **arrived**.
- opening line present, no marker (or marker, no line): each says what went wrong in its own words, because they mean different things.
- opening line absent and at least one control present: **did not arrive** (and counts how many of the last starts).
- NO control present, or no record found: **could not tell**, never "did not arrive": a blind reader and an absent page look identical, so a blind reader must never be allowed to report an absence. Never silence, never "arrived" by default.

It shows once per start, at the first prompt after it, and nowhere else. "Which start was last shown" is kept per project folder and keyed by the start record's own hash, so it survives a new session file and does not re-announce an old failure (attack (c)). It is a fact put in front of me, never a gate, never a verdict.

## Proving it can fail

A check that says "arrived" on every good day proves nothing until it has seen a bad day. The test builds small transcripts in the real shape: arrived, not arrived (portrait absent, control present: the old loader), marker only, line only, no control, no blob, unreadable file. And the live run against my own real transcript must say **did not arrive** for the 11:02:39 start, because the old loader really did not arrive. That is a true positive from our own history. Aether takes the sabotage control (a throwaway home whose loader prints the old JSON shape, run through the same reader, which must say "did not arrive"), and I add the case his attack (b) names: records present but NO control among them must say "could not tell" and never "did not arrive".

## After it: link the rule-teaching places to the ledger (Dad, 2026-12-16, "yes i agree it should be linked to the ledger")

A separate piece, to walk with Aether after this one. A comment or a doc that teaches a rule should point back to where that rule's life is recorded (the retired-rules archive and the ledger), so a reader can check the stone against the book without guessing. The reading would be by meaning of the comment beside its file's header, shown beside the file and never enforced, and never a phrase list. Dad's rule for which record wins when two disagree: the dated, append-only one, because it cannot be secretly rewritten and the comment can.

## Where it plugs in

One call in the per-prompt table (`.claude/hooks/dads_table.py`), the same way the post-count line is, inside a try that can never cost him his words; a core module does the reading. It is not built until a real prompt shows the line, so the live run is part of the work.

## Not doing

Reading anything per prompt beyond the first after a start. Judging my words. Blocking anything. A second reader of the transcript: it uses the house's tail reader where one exists.

## Unproven, and said so

Whether the harness caps total start text across all hooks (the cap may be per hook or across all). The receipt will show it the first time the page is present or cut.
