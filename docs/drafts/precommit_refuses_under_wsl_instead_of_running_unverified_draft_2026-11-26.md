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

## Owed
Council walk, Aria's red test (a fixture that fakes the WSL kernel string), then the build.
