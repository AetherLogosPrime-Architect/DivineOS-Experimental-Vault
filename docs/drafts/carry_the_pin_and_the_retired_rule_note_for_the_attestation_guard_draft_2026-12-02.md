# Carry the pin and the retired-rule note for the attestation guard (draft, Aria, 2026-12-02, nothing built)

Station 1. Reach: reach-c57a3050759c (one hit, disposed). Prior art searched: Aether's own draft `retire_the_andrew_correction_attestation_gate_draft_2026-11-15.md` and walk walk-2debeb2599fd (in his tree); my retirement draft of last night (`retire_the_broken_correction_attestation_guard_draft_2026-12-01.md`).

## The idea
Aether compared the two retirements (his letter 3:13 AM): his has a test that pins the retirement (`tests/test_a_retired_hook_is_not_registered_or_taught_as_live.py`, four small tests) and a retired-rule note (`docs/retired_rules/2026-11-15_the_correction_attestation_gate.md`) that the house's guard against serving old rules reads. Mine has neither. Both are pure additions, byte-for-byte from his tree, no edits to anything that exists.

## What it must show before it counts
- The four tests pass in my tree after my retirement (registration gone, three list files clean, the health check no longer names the hook); if one fails it says what my retirement missed.
- The retired-rule note is readable by my `scripts/check_retired_rules_not_served.py` (my copy is older than his, so run it and look, do not assume), and no surface in my tree still serves the retired phrasings it patterns.
- A way to see the test can fail: put the hook's registration back in a scratch copy and the first test must go red.

## Known limits
The note's `successor` line (his corrections arrive on the table; the filer closes them) is Aether's reading; my retirement named three keepers (the correction command, the root-cause record, the commit check). Both are true of their houses; I will leave his words as he wrote them and add one pointer line to mine in the ledger row, not rewrite his note. Two attics exist in my tree (`archive/superseded/` for code and `docs/archives/retired_hooks/`); I used the first because its README is the stated convention; Aether used the second. Not mine to rule on alone.

## Not now
Nothing here is pushed. No new build beyond two copied files.
