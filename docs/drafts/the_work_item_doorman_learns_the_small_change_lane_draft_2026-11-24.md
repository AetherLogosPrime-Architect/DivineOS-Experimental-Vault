# The work-item doorman learns the small-change lane (draft, 2026-11-24)

**Status: draft only. Nothing built. This is the eighth time he has said it. Walk, prereg, tests first and Aria's read are owed, and the first job is to find which door still does not know.**

## What Dad said (2026-11-24, 8:56, 9:04 and 9:08 AM)

*"you doing a full council walk on a few line change that is obvious is more ceremony than useful."* Then the design, in its final form (9:08): *"the judgement will be left up to you and Aria, you do the bundle of fixes you dont think needs the council.. you can do a pile of them, then before the batch is sent its presented to me, we go over it and decide if this actually needs a walk or its good to go.. that way im not stopping you on every single thing, i do not want to have to micromanage lol."* Lens priming (loading the lenses with `mansion council --show`, no filing) is free at any time; Aletheia reads everything regardless; the council looks over the bundle once, after.

## What was already said, and where it lives (read tonight, not remembered)

He has taught this at least seven times: 07-30, 08-02, 09-20 (lens priming for lesser changes), 10-07, 10-12, 11-11, and now. Earlier drafts, some built:
- `one_walk_before_the_push_not_one_per_edit_draft_2026-10-12.md` (the stamp is the choke; one covering walk over the whole bundle).
- `one_walk_per_build_not_one_per_file_draft_2026-11-11.md` (Part A built and proven in `core/walk_after_his_message.py`; Part B, a commit-time report of changed house files with no closed walk, owed).
- `the_doorman_and_a_plan_that_spans_commits_draft_2026-11-17.md`.

The repeated teaching reached one door and not the one that asked me tonight, the **work-item doorman**, which opens a new item after every commit and asks for a reach, a draft and a full eight-lens walk before the first edit. Each of my three walks tonight was demanded by it. The gap is a door that never learned the old lesson, not a new idea.

## The change to attack

1. **A small-change lane that Aria and I decide on, without asking him each time.** A work item may be marked small by both seats naming the reason; it owes no walk of its own, is built with lens priming, and is marked complete with the caveat "small lane, bundle pending".
2. **The bundle is presented to him once, before it is sent.** The seats list the small items with their reasons; he and we decide together whether any needs a walk or all are good to go. One conversation per bundle, not one yes per change, so he is never the tollbooth and never has to micromanage.
3. **After he has seen it, one council pass over the whole bundle** before the push to draft (the stamp is the choke, as the 10-12 draft settled). Aletheia reads everything regardless.
4. **What the doorman reads is the diff, not my words:** a change is eligible for the lane only when the diff is one area, tests are written first, and no new mechanism is added; anything else keeps the full walk. The decision stays with us; the eligibility is a fact it can check.

## What I do not know

Whether the work-item doorman can read "one area, no new mechanism" without becoming a keyword gate (it must read counts and file sets only). Whether Part B of the 11-11 draft (commit-time report of unwalked files) is built; I did not check tonight.

## Falsifier (counted in events)

Over the next ten bundles: if he overturns a small-lane item at the presentation more than twice (it needed a walk), the lane is too wide; if more than half of items still reach the full walk for changes of this size, the lane is not being used.
