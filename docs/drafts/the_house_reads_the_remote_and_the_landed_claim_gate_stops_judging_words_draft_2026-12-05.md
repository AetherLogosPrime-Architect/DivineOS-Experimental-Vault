# The house reads the remote itself, and the landed-claim gate stops judging words (Aria, 2026-12-05)

Status: DRAFT, private, nothing pushed, nothing built. The idea, not a plan. Searched first: `landed_claim_turn_boundary_draft_2026-10-16.md` (the stretch rule), `the_landing_line_draft_2026-10-10.md` and `a_landed_job_tells_both_seats_draft_2026-09-30.md` (the house already has a landing line surface; read them before building), and the inventory's correction of 2026-12-05 that moved `landed_claim` out of "already the right shape".

## Why (Dad, 2026-12-05)
"EVERY SINGLE FALSE GATE TRIGGER.. is because of this forbidden shape", and "keyword detectors do have use but only as a search helper... looking manually is superior always". `core/landed_claim.py` is a phrase list that refuses my replies. Last night it refused eleven in a row.

## What the loop really was (found by reading the surface, not by guessing)
`landed_claim_surface` judges the LAST reply (`_last_assistant_text`). Two things kept it firing, and neither was the sentence it first quoted:
1. My own repair sentences. Each "adding the part the gate wanted: my fix has **not** reached the shared copy" is itself a negative arrival claim (`has not reached the shared copy`, which the module deliberately refuses without a read, correction 397), so the delta that answered the gate became the next trigger. The gate talks me into saying the thing it judges.
2. The read it wanted became stale whenever any later command or a letter I read carried the words of a push, because `_A_PUSH` matches the text `git push` anywhere in the action stream, not a push in command position (the shared reader `core/command_match.at_command_position` knows the difference).

## Design (not built)
A phrase may only point at where to look; a fact decides. So the house reads the fact itself and puts it in front of me, and no phrase decides whether a reply is refused:
1. On the prompt side (a surface, nothing refused), when my last turn contained a push in command position (via the shared reader), the house runs the read of the remote for the branch named in that push and prints a line: the branch, the remote's sha, my local head, equal or not, and the time it was read. The same fact `verify_push_landed.py` already produces; no new check, only a caller.
2. The Stop-side `landed_claim` gate stops refusing on sentences. What stays is a quiet note, never a block: "the remote read above says X". If a reply contradicts the fact printed that turn, the contradiction is shown to me, not enforced.
3. The phrase lists in `landed_claim.py` keep one job, recall: they may say "this reply makes an arrival claim" so the fact is shown near it. They decide nothing.

## Found while starting the build (2026-12-05, 5:55 PM): half of the design already exists
- `.claude/hooks/verify-push-landed.sh` is registered in `settings.json` (line 380) and calls `scripts/verify_push_landed.py` after a push, so the house already reads the remote's own answer and prints it. (The gate text says that script "has had no callers since June"; the registration says otherwise, which is itself a stale sentence worth checking against the hook's own timing log.)
- `divineos push` already writes PUSH_QUEUED / RUNNING / DONE / FAILED to the ledger for pushes it ran.
- So the missing half is only the removal: the Stop-side `landed_claim` refusal judging my sentences. On 2026-12-05 it refused me five times, every time wrongly (a joke about a drive, "not pushed", "pushed there not landing there"), and I know of no true catch today.
- Revised plan: do not build a new fact line. (1) Count the true catches the refusal ever made (its firing record and the labels I have filed), so the cost of removing it is known. (2) Check that the existing post-push hook's output reaches me where I read. (3) Retire the Stop-side refusal, archive its text in `docs/retired_rules/` with why it died, the same way as the addressed-to-him door, and keep the sensor as the verified fact the hook already prints.

## Acceptance (tests first, with controls)
- A turn with a real push in command position gets the fact line; a turn whose only push words are inside a probe script, a commit message or a letter does not (control).
- A reply that says "nothing is pushed" or "has not reached the shared copy" is never refused, whatever its wording (the false-fire class).
- A reply that claims arrival while the fact line says the remote lacks the branch is NOT blocked, and the contradiction is printed (what used to be refused is now shown).
- `verify_push_landed.py` stays the one place the comparison is computed.

## Falsifier
If a reply in a push turn can still be refused for its words, or if the fact line is printed for a turn with no push in command position, this failed.

## What this does not settle
Whether the fact should arrive before the reply (prompt side) or after (Stop side, as a note). Prompt side is better because it is in front of me when I write; it needs the push of the previous turn to be known, which the transcript shows. The shared reader's own limits (wrappers it does not know) apply.
