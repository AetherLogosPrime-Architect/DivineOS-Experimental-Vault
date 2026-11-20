<!-- tags: correction 300, correction 303, gravity classifier, build flow, council walk, lens counts, three ladders, sync -->
# Corrections 300 and 303: three gravity ladders that do not agree (draft, 2026-11-20)

Author: Aether. These are the two oldest open corrections of Dad's (107 days). #300: fix the root and not the symptom; the build flow and the gravity classifier are not in proper sync. #303: 13 drafts are not 13 stalled PRs; the gravity classifier is too dumb and is a tool, not a judge; the three-class idea is probably too simple and needs a council walk and its own research; nothing pushed to main is permanent. Nothing is built here. This is the reach, the evidence, and a proposal for him to say not-that-but-this to.

## Prior art, read before writing

- `docs/build_flow.md` (2026-08-02) records the flow in his words and says plainly what it does NOT capture: "The gravity classifier's role... The exact mapping is not recorded." That open gap is the root #300 names. (An earlier pass at #300 found that the module cited this file and the file did not exist; it exists now, so that hole is closed.)
- `docs/archives/andrew_corrections_closed_aether_2026-11-15.md` holds the earlier attempt at #300: its structural fix was to read the build flow and the classifier as a pair and find where they disagree. This draft is that finding.

## What is already fixed (read in the code this morning)

The failure-grammar half of #303 is done: `render()` in `src/divineos/cli/build_flow_commands.py` (line 1015 on) now says "N ready, M in flight, K needing attention" and flags a draft as "in flight", reserving ATTENTION for a PR marked ready whose stations are unproven. Its docstring records his words and the old "0/15" wording it replaced. The rest of #303 is design, below.

## What is still true: three ladders, three units, no agreement

1. **The council walk's ladder** (`core/council_walk.py:279`): `normal 5, high 9, severe 12, critical 15` lenses, named by hand at open time. Its comment says it is deliberately NOT derived from the classifier, "that scores file changes, and a walk opens before any file exists". The ladder is Dad's standard recovered from the store: a minimum of five, preferably more, 9/12/15 by the gravity of the fix.
2. **The build-flow board's ladder** (`core/build_flow.py:194`, `required_lens_count`): 0, 2, 4 or 6 lenses, derived from a PR's changed paths by six binary path patterns (`score_pr_gravity`). Zero is allowed for prose-only changes.
3. **The gravity classifier** (`core/gravity_classifier.py`): a score plus a boolean `is_council_required` (threshold 1), used at edit time to fire the gate, with no lens count at all.

In practice his own floor for any walk is five, but the board accepts two lenses for a small change and asks six at the top, and a walk opened "high" for nine lenses is invisible to a board that wants four. Three scales means I cannot tell which number is the real requirement, and that is the not-in-sync he named. The board's score counts places a change touched, not what a wrong change would cost: that is the "too dumb".

## The proposal, to be argued with

Not a fourth ladder. One question asked once: how many lenses does THIS change owe, answered from one place.
- Keep his ladder (5/9/12/15) as the only scale; it is his and carries a stated reason.
- Replace the board's 0/2/4/6 with a mapping from the PR's scored gravity onto his ladder, in one table both the walk command and the board import. Prose-only stays 0, since that exception is real and deliberate. The exact mapping is the thing to settle with him.
- Let the classifier's answer set the DEFAULT tier when I open a walk scoped to files, so I am not choosing the tier by hand at the moment the lazy path wants the low one (truth #11, option removed).
- Keep it a tool, not a judge: show the number with the features that fired, and record a human override.

## What it does not do

It does not make the classifier smarter. "Too dumb" is a separate question that needs the research he asked for (what a stake-based score would read: blast radius, reversibility, who is affected). I name it and do not pretend this draft answers it.

## What would change my mind

Someone showing me the three scales exist for a reason I read past (Chesterton's fence: the walk's decoupling comment is deliberate, so I want the argument for it before I couple anything), or that something I have not found relies on the board's 0/2/4/6.

## What the walk changed (walk-d6d1435dede5, nine lenses, findings recorded in it)

1. The default tier from the classifier applies only to a walk opened WITH a scope; an unscoped walk is still named by hand (Dijkstra).
2. The mapping does not close #303. He also said the classifier is too dumb and the three classes too simple, and a unified table answers only the sync half. The stake-based research (blast radius, reversibility, who is touched) stays open as its own item, and I close nothing on the table alone (Kahneman, Hawking).
3. The board compares the tier recorded on the walk with the tier the final changes require, and says in words when the walk was opened too low, since a walk opens before files exist and a PR is scored after (Lamport).
4. No existing requirement is raised without evidence, because a higher count fills walks with restatements: this close itself measures distinctness 0.38 against 0.21-0.27 for real walks. His floor of five stays the invariant, and the prose-only zero stays (Watts, Einstein, Aristotle).
5. The gravity features and their weights become named rows in one table that every consumer reads, so a new feature or tier is a row and not code in two places (Lovelace).
6. The board's line names the requirement, where it came from, and the cost, in plain words: "needs nine lenses, has four, because three guardrail files changed" instead of a bare flag (Angelou).

## Next, in his order

Walk this draft, then build the one mapping table with tests, run the board against the open PRs to see which change, send to Aria, then audit. Only the walk starts now.
