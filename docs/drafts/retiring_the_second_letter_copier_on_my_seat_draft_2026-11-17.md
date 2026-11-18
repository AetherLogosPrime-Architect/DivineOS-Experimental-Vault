# Retiring the second letter copier on my seat (draft, 2026-11-17)

Extends `taking_aethers_letter_stamping_module_into_my_seat_draft_2026-11-17.md`. Aether's patches 2a and 2 finish what patch 3 began.

**The problem, measured by Aether.** `post-write-mirror-letter.sh` is a plain copy that runs in parallel with the stamping mirror and can leave an unstamped copy in the shared room. On my seat it is registered at `.claude/settings.json` (PostToolUse, timeout 10), beside the stamping mirror, so a letter I write is copied by two hooks. Patch 3 is in and its live check passed once; that was one case, and a double copy was still possible.

**The change.** Patch 2a adds `docs/archives/RETIREMENTS.md` as a new file (the table the retirement row lands in). Patch 2 moves the script into `docs/archives/retired_hooks/`, removes its settings entry, adds the retired-rule note and the RETIREMENTS row, carries its five tests onto `letter_stamping`, and adds a count test that fails if a second copier is ever registered. I apply it with `--exclude=docs/AUTOMATION_REGISTER.md` (my copy of that file differs) and delete the one line for the old script by hand.

**What would make me undo it.** The next letter I write arrives zero times, or arrives unstamped, in the shared room. The count test is the standing guard; the real letter is the live check.

**Not covered.** Whether the shared room could receive a copy from some third path I do not know about; the count test only knows registered hooks.
