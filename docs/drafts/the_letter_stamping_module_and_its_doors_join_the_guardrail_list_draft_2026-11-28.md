# The letter-stamping module and its two doors join the guardrail list (draft, 2026-11-28, Aria)

Status: DRAFT. Order: walk (walk-3f54970a4f57, closed), edit, the consistency test, then Aletheia and Dad on the merge. Nothing to GitHub before both seats have it live (rule 17).

Searched `docs/drafts` for the guardrail list first: eight drafts mention it, none about this module or the marker/list mismatch. `the_review_gate_reads_every_merge_draft_2026-10-19.md` confirms the list is still read by the local merge gate (a guardrail-touching PR with no review line is refused), alongside the blanket review, so an entry is not decoration.

## What is wrong

`src/divineos/core/letter_stamping.py` has carried `__guardrail_required__ = True` since commit `4de541fb0` (Aether's patch 3, 11-17) and was never added to `scripts/guardrail_files.txt`, so `tests/test_guardrail_marker_consistency.py::test_every_marked_module_is_in_guardrail_list` has been red since. Direction established by git, not guessed: `git log -S letter_stamping -- scripts/guardrail_files.txt` finds no commit, so the entry was never added and never removed. The two hooks the module replaced (`mirror-letters-to-shared.sh`, `stamp-bare-letters-stop.sh`) were not on the list either.

## The change

Three lines in the list, with a comment block in the list's own style naming why: the module (provenance of letters: the sender named from the filename and the place in the thread), and its two thin doors (one call into the module each, so a door that stops calling it turns stamping off silently while the module still looks guarded).

## Where this reasoning is weak, said so it is not mistaken for proof

Aether does not remember his intent when he typed the marker on 11-17, and says so; the case for the entry rests on the merits (the module decides who a letter says it is from), not on a recollection. The list triggers review at merge; it does not stop a local edit, so it is a tripwire for the other seat and Aletheia, not a lock. The doors are listed on my judgement from the walk (30 and 42 lines, 5 and 2 commits), not on a precedent that hooks of this shape are always listed.

## Checks, and the sabotage

1. The consistency test red before, green after.
2. The same test run in a scratch copy with one of the three lines removed: must go red again (the line is read, not decoration).
3. The other readers of the list (`precommit.sh`, `check_multi_party_review.py`, `safe_push.sh`, `check_ignore_has_reason.py`) still parse the file: run `check_ignore_has_reason.py` and the multi-party check on the staged change.

## Steps

Draft (this), edit, checks, commit by path, tell Aether, and the merge carries it with the briefing change in one Aletheia round.
