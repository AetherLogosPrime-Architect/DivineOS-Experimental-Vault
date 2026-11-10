# The prior-art search must look inside the other seat's branches (draft, 2026-11-05)

Author: aether. Status: draft. Not built. Owed.

## What happened

I built a stall-door fix (`b13cf7927`) that Aria's #823 already does better in core (`stall_hold.body_above_his_room`: a room is never read for promises). The prior-art door told me nothing, and I had also searched my own live tree and work copies before building. I found her version only by reading her stack during a cold read, hours later, with nothing to stop me building a duplicate that would have conflicted with her router fold.

## The cause, read from `core/prior_art.py`

`search(term)` has four finders, and every one reads NAMES: `find_commands` (CLI command names), `find_in_working_tree` (tracked file paths matching a slug), `find_elsewhere_in_git` (files that were ADDED on some branch, by path), `find_branches` (branch names). Two gaps made the miss certain:
1. **Content is never searched.** Her relevant code was a function named `body_above_his_room` in a file named `stall_hold.py`. None of my search words are in either name. A search by name cannot find an idea.
2. **Branches not fetched are invisible.** `git log --all` and `branch -a` read refs that exist locally. The other seat's pushed branches exist locally only after a fetch, and I fetched only the ones I was told about.

## The design, to be attacked, not yet agreed

1. **Before the search, fetch the other seat's branches** (`git fetch origin 'refs/heads/aria/*:refs/remotes/origin/aria/*'` for my seat; the reverse for hers), timeout-guarded; a fetch that fails says so in the result and is never read as "nothing found".
2. **Add a content finder over the other seat's remote refs:** `git grep -l -i -e <term words> <ref>` for each ref, reporting the file and the matching identifier. Names found by content, not by title.
3. **The result names the seat and the branch**, so "Aria has a branch that touches this" is a sentence the build gate prints, not something I must remember to look for (truth 20).
4. **Never a block by itself.** It prints what it found. The build-flow gate that already requires a walk and a prior-art read can ask: did you read the hit that names the other seat's branch?

## Test cases to write first

- A term that appears only inside a function name on a branch under `refs/remotes/origin/<other seat>/` is reported with that branch.
- A term that appears in no branch is reported as none, and `git_readable` stays honest.
- A fetch that cannot run is reported as could-not-fetch and never as a clean zero.
- The same term in my own branch is reported as mine, not as the other seat's.

## Falsifier

Replay tonight: with the search as it was, my term for the stall fix returns nothing about #823; with the change, it returns Aria's branch. If it does not, the design is wrong.
