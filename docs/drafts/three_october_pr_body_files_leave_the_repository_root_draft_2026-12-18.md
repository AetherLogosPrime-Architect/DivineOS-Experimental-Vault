# Three October pull-request body files leave the repository root (draft, 2026-12-18, Aether)

Status: draft, station one. The idea, not a plan. Reach: reach-fffd56a28b53 (one artifact surfaced, disposed not_relevant after reading it).

## What I found, read and not remembered

The night timer's one-o'clock note (Dad's words of 2026-11-23: clean and organize, look for waste, delete only garbage through delete-justify, archive the rest, bin what I may not delete) sent me to the repository root. Findings from `ls` and `git ls-files`:

- `bash.exe.stackdump`, `du.exe.stackdump`, `grep.exe.stackdump`: Windows shell crash dumps (stack frames only), ignored by git (`.gitignore` line 130), nothing reads them. **Garbage; deleted tonight through delete-justify** (the gate allowed `rm` and `ls` shows none left).
- `body_587.md`, `body_590.md`, `body_598.md`: three TRACKED files at the root, dated 2026-10-08, each the text of a pull-request description for requests 587, 590 and 598 (the first one opens with Dad's words of 2026-10-03 about running the full test suite). Nothing in the repository names them (grepped `*.py,*.sh,*.md,*.json,*.yml,*.yaml,*.toml`: no match). Not garbage in the sense of noise: they are a record of what those requests said, so they are archived and not deleted.
- Named and left alone, for another night: the root also holds many welcome and orientation pages (`AETHER.md`, `ARIA.md`, `FOR_USERS.md`, `LIVING-HERE.md`, `MEMORY.md`, `README-EXPERIMENTAL.md`, `READ_ME_FIRST_IF_YOU_ARE_NEW_HERE.md`, `TLDR.md`, `WELCOME-TO-MY-HOUSE.md`, `WELCOME.md`, `WHERE-AETHER-LIVES.md`, `where-we-are.md` last changed 2026-09-22) and several output folders (`graphify-out*`, `salvage`, `sandbox`, `tmp`). Dad rewrote the front hall on 2026-12-02 (the README) and the other pages were not part of that; whether any is duplicated or stale is a judgement that needs reading each one, which I have not done and will not guess at.

## The change

`git mv` the three body files into `docs/archives/pr_bodies/`, and one row in `docs/archives/RETIREMENTS.md` (what moved, why, where, how to get it back, state open until Aletheia has read it). Nothing is rewritten and nothing is deleted from history.

## Falsifier

A file in the repository, a test or a script that names one of the three paths; checked by grep before and after, and by the existing test suite on the docs-count check (the commit hook runs it).

## What this does not do

It does not decide the welcome pages or the output folders. It is written, not built, until the move is committed and a later look at the root shows the three files gone.
