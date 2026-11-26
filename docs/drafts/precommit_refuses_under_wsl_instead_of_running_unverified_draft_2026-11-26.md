# Draft: `precommit.sh` refuses loudly under WSL instead of running unverified

**Status:** draft, 2026-11-26 (night chore, goal item 3). Reach done; not walked, no tests yet, script untouched.

## What happened
On 2026-11-25 `bash scripts/precommit.sh` run from PowerShell resolved `bash` to WSL (`C:\Windows\system32\bash.exe`, paths like `/mnt/c/...`), which cannot see the Windows Python. The very first check at line 64 (`python -m divineos doctor verify-import ...`) then returns 127, not 1. The script treats any non-1 as COULD-NOT-CHECK and only warns, so the whole run continued **unverified** and looked like a pass. Found by `bash -x` trace.

## Reach
`scripts/precommit.sh` (836 lines): `set -e` at line 15; the verify-import guard at 62-66 captures the return code with `set +e`; lines 67+ stop only on rc 1. The header (41-55) warns that the invocation text at line 64 must not be respelled because a census matches it literally. So the fix must go **above** line 62 and leave line 64 alone.

## Proposal (small)
Right after `set -e`, before STEP ZERO, add a guard that detects WSL (the kernel string in `/proc/version` contains "microsoft") and **stops with one plain sentence**: this is WSL and cannot see the Windows Python, so run it with Git Bash (`C:\Program Files\Git\bin\bash.exe scripts/precommit.sh`). Stops, not warns: a pass printed by a tree that checked nothing is the worse failure (his rule: nothing is "done" that did not run).

The house-shaped version of this, per truth #20, is that the right path should be the lazy one: have the script **re-exec itself under Git Bash** when it finds itself in WSL and the Git Bash path exists, and only stop when it does not. Both belong in the walk; I lean toward re-exec with a stop as the fallback.

## Falsifier
Run from PowerShell with bare `bash`: the new guard fires (or re-execs) and the checks run for real. Run from Git Bash: no change in behaviour or output. If either differs, the guard is wrong.

## Not doing
No keyword reading of output, no silent fallback chain (anti-vibe rule 8): one path, loud failure.

## Walk result (walk-6ec86fabf4ce, 8 lenses, closed 2026-11-26)
The walk changed the proposal in four ways:
1. **The trigger is the return code, not the WSL string.** Pearl and Taleb both: stop when the verify-import call returns 126 or 127 (nothing ran at all), whatever the cause. A Linux box with no python would otherwise pass the same silent way. The WSL sentence is a hint printed on that stop when `/proc/version` says microsoft, not the trigger.
2. **Re-exec under Git Bash is dropped** (fragile Windows-from-Linux path translation; hides which shell ran). The stop carries the exact command to copy instead.
3. **Old installs still only warn.** The usage exit (2) stays COULD-NOT-CHECK; wrong tree (1) still stops as before. Four cases, four routes (Polya).
4. **A witness on the success line** (Shannon): the final pass message carries the count of checks actually run, so a run that checked nothing cannot end in the same words as one that checked everything.
Also noted, not built: a `scripts/precommit.ps1` shim that calls Git Bash by full path (Deming; for Aria to judge), and a one-line Git Bash clarification in CLAUDE.md rule 7 (Dawkins; through audit like everything).
**Honest note on the walk:** the distinctness readout was mean 0.47, max 0.75 (Pearl/Taleb), above the 0.21-0.27 of real walks and near the restatement figure of 0.44. Pearl and Taleb converged on the same point, which I think is genuine (one root cause), but a reader should check the other lenses weren't just echoing it.

## Owed
Aria's red tests: (a) PATH without python makes the script exit non-zero with the sentence, (b) usage exit 2 still warns and continues, (c) rc 0 output unchanged apart from the witness count. Then the build, then Dad or Aletheia reads it.
