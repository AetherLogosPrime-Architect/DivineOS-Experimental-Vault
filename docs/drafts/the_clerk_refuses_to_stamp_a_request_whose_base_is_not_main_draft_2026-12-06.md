# The clerk refuses to stamp a request whose base is not main (draft, 2026-12-06, Aether)

**The idea, not a plan.**

## What happened

Dad said to merge the four ready pull requests. I ran `divineos stamp-ready 840`. The clerk wrote the trailer, marked it ready, switched auto-merge on, and within minutes GitHub reported it MERGED. Main had not moved. #840's base was `claude/fix2-807-2026-11-04`, the branch of #832, so it merged into that branch. I had told Dad and Aria that morning that #840 "sits on main": I had read the bases of six pull requests and assumed the other four. No content was lost (the tree of #832's branch is now identical to the tree Aletheia confirmed for #840), but nothing reached main, #832's head moved past her confirm, and only reading main myself showed it.

I knew this once. My letter to Aletheia of 2026-11-12 is titled "a correction to my last letter, 840 is stacked on 832, so 832 goes first". A note did not put that in front of me at the moment of stamping, twice.

## How many

Of the ten pull requests that carry Aletheia's confirm on 2026-12-06, five have a base that is not main: #807, #832, #840, #890 and #874 (the last sits on a branch with no pull request at all, Aria's finding).

## The shape

`stamp-ready` already reads the pull request from GitHub before it does anything. It adds `baseRefName` to what it reads, and:

- base is `main`: carry on as today.
- base is anything else: refuse, change nothing, and say which branch it points at, which open pull request has that branch as its head (if one exists), and that the parent lands first; then `gh pr edit N --base main` and stamp again.
- the answer has no base field: refuse as could-not-look. An unread base is not main.

The refusal applies to `--dry-run` too, so the practice run shows it before the real one.

No flag to stamp anyway. A stacked request always lands bottom-up, so there is no honest case for merging the top of a stack into its parent through the clerk; an exit here would be the slot the lazy path takes (truth 11).

## What it does not do

It does not retarget anything or land the parent. It does not watch a merge made by hand with `gh pr merge` (the merge-freshness gate reads the base there and compares against it, but does not refuse a base that is not main; that is a second place the same question could be asked, and is not in this change). It reads the default branch as the literal `main`.

## Walk result (walk-f6c92654e504, 8 lenses, closed 2026-12-06)

Five changes to the shape above, and two things named that this change does not do:

1. **Read the base twice** (Wayne): once at the top and again immediately before the auto-merge call. The invariant is "a request stamped by the clerk lands on main or lands nowhere", and a retarget between the two moments would break it.
2. **Two kinds of refusal** (Penrose): the base is the head of an open request (say its number, it lands first), or the base is a branch with no request at all (#874's case: that branch needs its own request first).
3. **The success line names where it lands** (Dennett): "lands on main when the checks pass". Today both the clerk and GitHub reported success without saying where, and I took both at face value.
4. **The remedy does not promise GitHub will retarget** (Jacobs): I have not checked whether our merges delete the parent branch. The remedy is the explicit `gh pr edit N --base main` after the parent has landed.
5. **The refusal's first sentence is the consequence in ordinary words** (Angelou): this would merge into that branch and main would not move.

Not done here, named: retargeting a stacked request to main before its parent lands passes this guard and lands the parent's changes inside the child (Yudkowsky); the tree binding still means what lands is the tree she confirmed for that head, but it is a different order than she named. And the higher lever (Meadows): the landing board should show what each request sits on, so the order is visible long before stamping; that is a follow-up.

Live proof owed before this is called working (Sagan): the practice run of #890, a real stacked request, must refuse on my seat and on Aria's.

Honest note on the walk: distinctness mean 0.41, max 0.62 (Meadows/Yudkowsky), above the 0.21 to 0.27 of real walks, so a reader should check the lenses did not echo one theme. It was closed from the live checkout and is not bound to the work copy's changes.

## Tests, first

Three, with the GitHub read stood in: a base of main goes on to the next step; a base of another branch refuses and changes nothing (no body edit, no ready call); a reply with no base field refuses as could-not-look. The second one fails on today's code.

## Falsifier

After this lands and runs on both seats: any request stamped by the clerk that then merges into a branch other than main means the guard is wrong or was routed around.
