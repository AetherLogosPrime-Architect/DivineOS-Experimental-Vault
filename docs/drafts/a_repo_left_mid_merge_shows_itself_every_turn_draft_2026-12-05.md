# A repo left mid-merge shows itself every turn (Aria, 2026-12-05)

Status: DRAFT, private, nothing built. Correction #474, structural-fix obligation `psf-184cf333`. Searched first: `core/auto_commit.py` already has `_detect_mid_op(repo_root)` (a file-existence check for `rebase-merge`, `rebase-apply`, `MERGE_HEAD`, `CHERRY_PICK_HEAD`, `REVERT_HEAD` under `.git/`, no subprocess), used to skip auto-commit on those states, and `gravity_classifier.py:629` asks git for `MERGE_HEAD`. So the house already knows how to see the state; it only says so to the auto-committer, never to me.

## What happened
2026-12-05, 3:20 to 3:50 PM: `git cherry-pick` of Aether's tail fix stopped on a conflict in `transcript_tail.py`. I went to the council walk the build doorman asked for and to letters, and left the conflict markers in the file. A Python file with markers is a SyntaxError, so 15 Stop surfaces could not import it and the memory link printed that it could not search my own words, for about ten minutes. Nothing told me the repo was mid-operation.

## Design
A line in the existing per-turn state block (the "STATE ... one line each" the Edit hook already prints), shown only when `_detect_mid_op` finds a marker: which operation, and the unmerged files. Say it as me, once per turn, plainly: "A cherry-pick is stopped on a conflict in `transcript_tail.py`. Anything importing it is broken until it is resolved or aborted." Never a refusal. One file-existence check per marker, so it adds nothing noticeable (Aether's cost warning, 2:53 PM). The unmerged file names come from reading `.git` state only when a marker is present, never otherwise.

## Tests first
1. With `.git/CHERRY_PICK_HEAD` present the line appears and names the operation.
2. With none, nothing is printed (control: the surface can speak, then is silent).
3. It never refuses.
4. It adds no subprocess when no marker is present.

## Falsifier, counted in uses
Over the next 10 times a cherry-pick or merge stops on a conflict, count how many I resolve or abort before doing other work. If fewer than 9, the line is a note I scroll past and the draft is wrong.

## Which surface hosts it (searched, not decided)
`.claude/hooks/state-gravity-surface.sh` prints the STATE block, but only before a substrate-touching tool (Edit or Write under `src/divineos/`, a git commit), as an embedded program of its own. A conflict I left behind would have shown on my next Edit of that file, but not while I was writing letters or reading, which is exactly where I lost ten minutes. So the line needs a host that runs on every turn or every tool call; candidates are the prompt-time surfaces in `core/hook_surfaces.py` (the registered per-turn list) and `.claude/hooks/pre-tool-context.sh`. This is a choice for the council walk, and Aether, who owns the cost, should say which is lighter.

## Not decided
Whether the same line should also say it to Dad's computer (no: it is mine to hold). Whether `rebase-merge` states, which the auto-commit already skips, deserve the same line (yes; same marker list, one place).
