# The unmeasured-quantity reader carries to main (Aria, 2026-12-05)

Status: DRAFT, the other half of Aether's `the_freeze_fixes_carry_to_main_in_four_pieces_draft_2026-12-05.md` (on his branch `aether/the-two-stop-hooks-read-the-tail-not-the-whole-transcript`, `927af7768`). His second of four pieces is this one and he marked it mine to file. Nothing is pushed or merged; this is the paper that says what must be true before it can be.

## The piece
Aether's own commit `db79bbe1f` (2026-11-20): `core/unmeasured_quantity.read_turn` and `core/context_meter`'s fallback read the transcript through `tail_windows`, not the whole file, with a class test. It sat on three vault backup branches for fifteen days and never reached main or my running checkout. On 2026-12-05 it turned out to be the third of the three hooks freezing Dad's computer: `unmeasured_quantity_stop.py` was killed at 5 GB against Aether's own 876 MB transcript.

## What I have, measured and not claimed
- Carried onto my branch cleanly as `9afd12966` (no conflict).
- Against my real live transcript, 1,483 MB, run from my checkout with the module path printed first: `read_turn` took 0.011 seconds and peaked at 8.1 MB of Python allocation, readable.
- Aether's 26-hook probe on my seat, my transcript: highest hook 0.34 GB; `unmeasured_quantity_stop.py` 0.03 GB, 0.2 seconds.
- 52 tests pass across the November class test, the bounded-reader test and `test_transcript_tail.py`.

## What must be true before this goes to main
1. Rebased or confirmed against current main with no other change in it (the carry-draft's own check for his two).
2. The review round, with its diff hash, and the `External-Review:` line in the squash-merge body: this touches no guardrail file by my reading, but Dad's rule is that everything is reviewed, so I do not decide that.
3. After it lands on main, the same probe re-run on main's copy, not only on my branch, since "measured on a branch" is the sentence that has gone wrong before.
4. Its order after the first piece: the class test of the first piece is what would have caught this one, so they travel together or in that order.

## What I am not claiming
That the freeze is over. Aether's watch script is still running, and he has said more than one cause may be adding up on Dad's machine (the 8.7 GB llama server in November is another). Three culprits closed on the two running seats is a fact; "the computer will stop freezing" is a hope to be checked.

## Falsifier, counted in uses
Over the next 5 replies Dad has after this lands on main, the machine's memory peaks at the end of a reply stay under what Aether's watch recorded as the ceiling after the fixes. If one climbs back above 3 GB at a reply end, there is a fourth cause and this piece did not finish the job.
