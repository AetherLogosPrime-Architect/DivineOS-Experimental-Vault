# My seven Stop hooks, each decided (rough draft, 2026-11-17; the first one built, the rest pending)

Dad, 2026-11-17: all the hooks, nothing else, until done, however many days; consolidate first, then remove each hook once the house does its job by structure; at most seven doors that point at the OS. Aria and I split the fourteen quiet Stop hooks by who wrote each; these seven are mine. For each: removed (the house does it, or it does nothing), one of the seven doors (the logic moves into the OS), or kept with a stated reason.

**Prior art, searched first.** A reach on removing the no-op found nothing in code; Aletheia flagged `log-session-end.sh` on 2026-07-11 as F11, "a pure no-op ... either dead weight (remove) or a silently-missing feature", and the consolidation drafts (`docs/hook_consolidation_seven_doorbells_2026-08-06.md`, `docs/drafts/the_hooks_are_the_os_2026-09-08.md`) say the same end state. Blocking counts by hook number over the long session (11-11 to 11-17) show none of these seven among the doors that sent a reply back, so they are not what makes his bars; they matter for the second question (the house does the job itself) and for the registered count.

| hook | what it is | decision |
|---|---|---|
| `log-session-end.sh` | a bare `exit 0` after a comment block, kept only so settings still wires to something; sources `_lib.sh` for the firing map | **REMOVE from settings.** Does no job. Built first: walk-65057136ede0 closed, settings entry removed, the three tests that name it run. |
| `stamp-bare-letters-stop.sh` | a backstop that blocks a Stop when a new letter of mine has no thread stamp, after rerunning the stamper once | pending; the stamping belongs in the OS at letter-write time, so the backstop becomes a pointer, or goes when stamping is structural. Rarely blocks. |
| `unlanded-push-must-not-close-quiet.sh` | pending read | pending |
| `unsaved-personal-writing-must-not-close-quiet.sh` | pending read | pending |
| `parked-work-must-not-be-invisible.sh` | pending read | pending |
| `unmeasured-quantity-stop.sh` | pending read | pending |
| `continuity-frame-detector.sh` | a Stop hook that scans my reply for temporal-self distancing phrases and writes marker files; never blocks (exit 0 always) | pending; a phrase list that only records, inside the house's own count surface; the question is whether the house can do the job and whether it should be a hook at all |

**Falsifier for each removal.** After the change, the registered Stop count is one lower, the tests that name the file still pass, and nothing the hook claimed to do stops being done. For `log-session-end`: nothing, because it did nothing.
