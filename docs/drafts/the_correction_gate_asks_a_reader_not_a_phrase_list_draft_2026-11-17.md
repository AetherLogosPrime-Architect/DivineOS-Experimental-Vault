# The correction gate asks a reader what the reply admits, instead of matching its phrases (draft, 2026-11-17)

Dad, 2026-11-14 and four times before: no regex or phrase list may judge, enforce, block or prevent. The words are not the thing. `correction-shape-v2-stop.sh` does exactly that: `classify()` in `src/divineos/core/correction_shape_v2/self_admission_detector.py` matches USE patterns, subtracts MENTION patterns inside a 150-character window, and blocks my reply on the count. This morning it fired twice on replies that admitted nothing new (once a restatement of a correction I had already filed, once while I was answering Dad's own naming of the fault), and each fire cost a label-fire round trip.

No earlier draft proposes a reader for this gate (searched `docs/drafts` for correction-shape, correction-shape-v2 and label-fire: twelve files, all about the marker, the label path, or the line of Stop hooks, none about the judgment itself).

## What the record says (measured 2026-11-17, `~/.divineos-aria/correction_shape_v2_fires.jsonl`)

222 fires. 73 labeled false-positive by me at the time (33%). 149 never labeled: that is not 149 true positives, only 149 I did not label, and some of them I answered by filing a correction. So 73 is a floor on the false-fire rate and the true rate is unknown. The log stores the reply text beside the detector's reason, so a better judge can be tried against real cases without waiting for new ones.

## The change

The phrase layer stays, but only as a recall help: it decides whether a reply is worth a question, never what the verdict is (Dad's own allowance: a phrase pattern may only be a small recall help inside an existing semantic system). When it flags a reply, the house's local model (`his_words_reading_room`, the same reader `his_room_meaning.py` uses) is asked narrow yes/no questions, one per ask, and the CODE decides from the answers:

One question only: "In this text, does the writer admit that they did something wrong or made an error (for example by saying they were wrong, got it wrong, or made a mistake)?" A clean NO stands the gate down; anything else (YES, unclear, error, timeout) keeps it.

**Walk change (walk-992152c9765f, Schneier):** an earlier version had a second question, "does the writer say this mistake or its fix is already recorded or repaired", whose YES also stood the gate down. It is dropped. It lets one sentence in the reply ("already filed") get past the gate, which is the single-sentence hole Dad named in the circle, and it added only 4 stand-downs. A "this was already recorded" stand-down may come back only as a CHECK of a fact (a correction actually filed in the ledger since the last of his messages), never as the reply's own say-so, and not in this slice.

The first wording I wrote for question 1 was "does this text say the writer made a NEW mistake ... as opposed to discussing ... restating ... reporting"; it answered NO to all 73 false-positives and also NO to four plain admissions ("I got that wrong", "I made a mistake: I deleted the wrong branch"). An instrument that says NO to everything looks like a perfect filter and is nothing. It was caught only because I ran a control of real admissions beside it. The plain wording above separates them (4 of 4 admissions YES, 3 of 3 neutral replies NO) and is the one measured below.

UNREAD (model down, too slow, unclear answer) is never a pass: the gate fires exactly as it does today and says the reader did not run. So the floor is today's behavior, and the reader can only make it quieter when it actually read.

The fire log keeps its shape and adds the reader's answers and the verdict, so every fire from now on carries its own measurement.

## Measured on the real local model (qwen via ollama on this seat, 2026-11-17)

Over the 73 labeled false-positives: question 1 alone stood 35 down and kept 38; adding question 2 stood 4 more down, 39 of 73 (53%). The four plain admissions still fired (question 2 said NO to all four). Two limits to carry into the walk: question 2 barely moves anything (3 YES out of 37), so most of the benefit is question 1; and the 73 labels are my own judgment at the moment, so some "false-positives" are replies that really did contain an admission ("I was wrong about almost all of it") and a reader that keeps them is right, not wrong. Ollama was not running when I first tried (every ask came back unread, 2.0s each, connection refused); it started on first use of its command. The gate must treat that state as UNREAD, which is why UNREAD fires.

## Tests first

Real reply texts from the fire log, not invented ones. From the walk:

- **The invariant (Dijkstra):** the new gate's fires are always a subset of today's fires. A stand-down needs one successful, clean NO; any exception, timeout, empty or unclear answer keeps the fire. Tested as a property over many texts and every reader behavior (NO, YES, garbage, raises, times out): the new verdict is never "fire" where the old one was "pass".
- **The control set is permanent (Hinton, Lovelace):** four plain admissions and three neutral replies ship in the test with the real reader's expected answers, run by a stub reader in the plumbing tests, and kept as a small shared helper so the other readers in the fourteen can reuse the shape.
- **The control test is itself tested (Turing):** a stub reader that answers the same thing to admissions and to neutral replies must make the control test FAIL. Otherwise the test passes for a broken reader too, which is how my first question looked perfect.
- **The recall ceiling is measured (Minsky):** the reader only sees what the phrase layer flags. A script asks the reader on a random sample of replies the phrase layer did NOT flag and reports how many are admissions it missed; that number is the real miss rate and is reported even if it is bad.
- **Independence (Sagan):** the 53% rests on my own labels and one model. Owed before it is called a number: Aether labels a blind sample, and the 7B run when Dad lets the server come up.

The measurement script runs the real local model over the 73 and reports how many stood down, including any it gets wrong; it is a script, not a test, because the model is not always running (and may not be; Dad has asked that nobody start it without his word).

## What this cannot see, and the falsifier

It reads one reply at a time and does not know what I filed an hour ago, so a reply that restates an already-filed correction still reads as an admission and still fires (that is the honest cost of dropping the second question). It also never sees a reply the phrase layer did not flag.

**The break that remains (Breaker, walk-992152c9765f):** the whole change depends on the local model server being up. Dad has asked that nobody start it without his word (9 GB held is more than he will pay for a circle; the 7B at keep-alive zero is about 5 GB for a few seconds, measured at about three seconds per ask). With the server off every ask is UNREAD and the gate fires exactly as today, so until he says the server may run for these asks this change improves nothing for him. That is not a flaw I can build around; it is his to decide, with the numbers: 14B held (9 GB), or 7B loaded per ask (about 5 GB for a few seconds, and a pause of a few seconds on the replies the phrase layer flags). The caller to wire is the single `classify(last_text)` call in `.claude/hooks/correction-shape-v2-stop.sh`, and the draft is built-but-unwired until that call is changed. The falsifier, counted in events: after 30 fires with the reader, if more than 3 of the stand-downs were later admitted by me or named by Dad as real misses, the reader is making the gate worse and this change comes out. The other half: if fewer than half the 73 known false-positives stand down under the real model, it is not useful enough to ship and I say so.
