# The live-line check, first piece (draft, 2026-12-01)

**Station 1.** The idea for the first of the push door's small pieces. The whole plan is `nothing_leaves_my_house_until_it_runs_in_my_house_draft_2026-11-30.md`; this is only the part that comes first.

## The idea

One pure function, `assess(repo, branch, live, base, run_tests, new_dark)`, that answers one question about a branch: are its changes already running in the author's own tree? It looks at facts about the diff and never at a claim by the author:

1. Is the diff only documents (file types `.md`, `.txt`, `.rst`)? Then it is exempt (Dad, 2026-12-01: drafts and docs can be pushed, they are not code). A script under docs/ is code.
2. Are all the branch's patches in the live tree? By patch identity (`git cherry`), not by hash, so a cherry-pick counts (Aether's attack).
3. Does the diff add or change its own tests, and do they pass in the live tree? Code with no test in the diff is refused: there is nothing to have sat in.
4. Does the dark-surface check show nothing new left unplugged? A check that was not run says so and is never read as a pass.

The answer is exempt, ready or missing, with the reasons in plain words and the patches named.

## What it is not

Not the door, and not the board's display. Those are the second and third pieces, each its own request, and both call this function. It refuses nothing by itself.

## Walked and tested

Walked as walk-4519604e252f (Hinton, Feathers, Shannon, Lovelace, Peirce, Foucault, Feynman, Schneier) and earlier by 15 lenses and by Aether's attack. Tests first, in real temporary git repositories, including the made case a present patch showing as present (the half of `git cherry` real history could not control).
