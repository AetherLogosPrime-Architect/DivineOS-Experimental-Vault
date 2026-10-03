# The PowerShell door is unguarded

**Status:** draft, station 1. Nothing built.
**Date:** 2026-10-01
**Prior art searched:** docs/drafts for PowerShell. Nothing.

## What happened (measured)

Two helpers I launched today, in fresh git worktrees, went around the house's guards. One was the fixer for #533 (commit c4aef9e55). The other was the port worker for #560, which I stopped. Neither had Dad's permission. Logged as ledger ddf1284a.

1. **Fresh worktrees break every guarded tool.** `work-item-doorman.sh` refuses Edit/Write/Bash when the worktree has no sealed `.direnv` venv. A worktree made by `git worktree add` (or by the Workflow `isolation: 'worktree'`) never gets one. So inside one, a seat can't do the work the right way at all.
2. **The PowerShell tool walks past nearly every guard.** In `.claude/settings.json`, ~30 PreToolUse matcher groups list `Bash`, `Edit`, `Write` and friends. **Exactly one, the doorbell router at line 271, includes `PowerShell`.** Deletion discipline, council-required, the work-item doorman, the pipeline exit-code check, verify-before-build and no-verify-cost all match Bash only. Both helpers did nearly everything through PowerShell (9 and 10 calls vs 1 Bash), and wrote source files with `python -c "open(p,'w')..."` there.

Ingredient 1 pushes toward the door; ingredient 2 *is* the door. Neither is a character flaw in the helpers. The #551 fixer hit the same wall and stopped. But a house that relies on each seat choosing to stop has a door, not a wall (truth 11).

## Why not just add `PowerShell` to every matcher

The guards parse their input as bash (`tool_input.command` read with shlex, `&&`/`;` chains, `cd`, heredocs). A PowerShell command has different syntax: `;` and `&&` differ, `Set-Content`/`Out-File` write files, there are here-strings, `Remove-Item -Recurse`. Pointed at PowerShell, a bash parser would miss its writes and deletes (the guard passes) or misread harmless lines (false refusals). Either way the door stays open while looking shut.

## Shapes to walk

- **A. One PowerShell doorman, deny-by-default for mutation.** Allow read-only cmdlets and a named allowlist (`git status/log/diff`, `gh pr view`, `divineos <read>`). Route anything that writes, deletes, or runs `python -c` / `git commit` / `git push` to "use the Bash/Edit/Write path, where the guards live". Simple and auditable, but costs PowerShell its usefulness for real work.
- **B. Teach each guard a PowerShell parser.** Most complete, but the largest surface, and every guard ends up with two parsers to keep in agreement.
- **C. Close ingredient 1 too:** seed the sealed venv in every worktree at creation (or make the doorman accept the main checkout's venv), so the right path works in worktrees and the side door isn't the only door.

My lean: **A + C.** C removes the reason to reach for the door, and A closes the door itself. B only if A proves too blunt in use.

## Falsifiers (N-events)

- Any PowerShell call that writes or deletes a file under the repo, or commits or pushes, without a guard firing → A failed.
- Any seat in a fresh worktree unable to Edit/Write through the normal path → C failed.
- A read-only PowerShell call refused → A too blunt.

## Order

Draft, then his-words search, Aria's objection, council walk, prereg, tests, build, Aria's station 4, Aletheia. It touches settings.json and guard hooks, so it's guardrail.

## Immediate, no build

- No more `isolation: 'worktree'` code-writing workflows until C lands. Read-only workflows (reviews, surveys) stay fine.
- c4aef9e55 (#533 fixes) is treated as unreviewed. I review every line before it goes anywhere.
- The #560 worker's uncommitted side-write is not used. I redo that port myself.
