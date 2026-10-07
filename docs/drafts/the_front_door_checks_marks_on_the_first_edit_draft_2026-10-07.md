# The front door checks the steps already done, on the first edit too

**Draft, 2026-10-07. The idea, not a plan.**

## What happened

Four times on 2026-10-07 I did the search, the draft and the council walk for a piece of work, then made my first edit, and the build front door (`core/work_item_doorman.py`) refused it, listing all three steps as not done. Each time I filed a counted bypass naming "the door only counts steps made after it opens the item", and each time I was wrong about the cause.

## What I found when I read it

The door does count earlier steps. The window of marks starts at the last finished piece of work, the newest commit that is not an auto-commit, not at the moment the door opens an item; a test pins it (`test_the_marks_window_reaches_back_to_the_last_commit`). So steps done since my last commit are counted. That matches the original design (`build_flow_ready_doorman_draft_2026-09-07.md`, invariant I2): an edit is allowed when the three marks exist and precede the edit.

The flaw is in the one branch that opens the item. In `decide`, when no item is open for this branch and session, the door opens one and returns a refusal built from the full list of steps, without reading the marks against the window. So the first edit after any commit is refused with all three listed as missing even when all three exist. The second edit would pass. The refusal text says "I have opened work item X for it", which reads as "your steps do not count", and so I bypassed instead of trying again.

## The shape

After opening the item on that branch, read the marks against the window the same way every later edit does. If all three are there, the edit is allowed and the item is open and satisfied. If some are missing, the refusal lists only those, not all three. The refusal-is-the-opener idea stays: the first edit with no steps done still opens the item and is refused.

## What it will not do

It does not read whether a draft or a walk is any good, which the door never claimed. And the window still starts at the last real commit, so work finished before that commit does not pay for the next piece, which is the protection the window exists for.

## Cost

One branch in `decide`, two tests (steps done before the first edit pass it; some missing lists only those), and the retirement of a wrong belief I wrote into four bypass reasons.
