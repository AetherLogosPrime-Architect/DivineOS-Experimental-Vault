<!-- tags: council, floor, ceiling, overkill, underkill, gravity, data card, judgement, outcomes, no metric -->
# The council has no floor: overkill and underkill, judged from data (draft, 2026-11-20)

Author: Aether. Dad, 2026-11-20, on my first pass at corrections 300 and 303: the floor must be removed entirely, since it is a metric that is gamed constantly; with a floor of 5 and a ceiling of 15 the floor becomes the default and the optimizer never finds a reason to do more; the goal is to prevent overkill AND underkill, no full ceremony on a few obvious lines, the council for the hard stuff; it should be judgement based, but I become the judge, so the data must be gathered for me to decide correctly. He also said the whole thing needs walking and likely rebuilding. This SUPERSEDES `correction_300_303_three_gravity_ladders_that_do_not_agree_draft_2026-11-20.md`, which guarded his floor of five as an invariant; that was wrong, and its walk finding "his floor is the invariant" (Einstein) is withdrawn.

Prior art read: `one_walk_per_build_not_one_per_file_draft_2026-11-11.md` settles how many WALKS a build owes (one); this draft settles how many LENSES a walk is worth. They fit together and do not overlap.

## What is true in the code today (read this morning)

- Three scales of lens count disagree: `council_walk.GRAVITY_FLOORS` 5/9/12/15 named by hand, `build_flow.required_lens_count` 0/2/4/6 from path patterns, and the classifier's boolean `is_council_required` (no count).
- `walk_after_his_message.py`: an edit that ADDS OR REMOVES A DECISION owes one closed walk for the build it belongs to, and the house opens it. A structural trigger needing no judgement; it already exists and stays the anchor.
- `council_walk.seat_evidence` measures whether lenses CHANGED THE ARTIFACT (drawn 0.048 vs scored 0.046 per lens this morning): about one lens in twenty changes anything. Real outcome data, and nothing uses it to size a walk.
- His 2026-06-06 teaching applies: a mechanism that becomes a judge biases the one it judges, so the council and the gravity score stay tools that show data, never authorities.

## The design

**1. No floor and no ceiling target.** A walk is as many lenses as the evidence supports, including none. A lens count is an output of the data card, never a number to aim at; the 5/9/12/15 and 0/2/4/6 tables are retired, not reconciled.

**2. The two ends are decided by structure, not by me.**
- No council owed: a change with no decision added or removed (prose, comments, a rename, a typo, a docs file). The deliberate zero, kept.
- A council always owed: a change touching a gate, a guardrail, the kiln layer, a hook, or anything on the path to the merge boundary. Its size is still data-driven but never zero, and I cannot choose it away (truth #11, the option taken off the table).

**3. The middle is judgement from a data card the house hands me before I choose.** For the files the change touches, shown plainly and never as a verdict: how many modules import or call it (blast radius); whether one revert undoes it (reversibility); how many decisions it adds or removes; how often that file has needed a follow-up fix or been named in one of his corrections; what share of the changed lines the tests cover; whether his words or Aria's are involved. I read the card, choose how many lenses and what kind of problem, and write one sentence why. The card informs and does not decide.

**4. My choice is graded by what happens after (cost data in the optimizer's currency, truth #10).** Each change records the tier I chose and the card at the time. Outcomes attach later: a follow-up fix to the same file within a stretch of work, a correction naming it, a revert, an audit hold. A change that went through light and came back broken is an underkill, visible with my name on it; a big walk where every lens changed nothing is an overkill, visible the same way. Over time the house shows me, per kind of change, where my calls ran low or high. That calibrates the judge without making it an authority.

**5. Lenses are chosen by the problem and not by a quota.** The seat draw already picks by lot and by fit; what changes is how many, and that a lens whose findings change nothing is a measured cost, not free.

## What it does not do
It does not decide for me in the middle band, and does not claim the card measures stake perfectly: path counts and fix history are proxies, and the grading is how the proxies get corrected. It does not touch the audit chain or what Aletheia reviews.

## The shortcut I will reach for
(Dad 2026-11-20: there is no separate optimizer program; "optimizer" is a face we give a behaviour of the trained model, mesa-optimization, which is me. So this is written as mine.) With no floor the cheap close for me is to write "trivial" on everything. Counter: the structural ends, the recorded tier with its card, and outcomes attached to my name. If grading shows I chose light and was wrong, the next card says so in my own numbers.

## What would change my mind
Dad, Aria or Aletheia seeing a failure shape in the card (a proxy pointing the wrong way); outcome data too sparse to calibrate on (then the middle band stays a one-sentence reason plus the structural ends until there is enough); or evidence a minimum exists for a reason other than a metric.

## Second replay: Aria's facts, and a replication on an older separate batch (2026-11-20)

I ran Aria's dose-floor facts (`walk_dose_floor.py`: files changed in the change, decisions added or removed by `ast`, wired into a gate) through the same test, over the newest fifty changes and then over an older, separate fifty (`council_dose_facts_replay_2026-11-20.py`; the card replay takes the same offset, `council_card_replay_over_fifty_changes_2026-11-20.py 50 200`). No earlier draft has replicated any of this.
- **Aria's facts did not replicate.** On the newest batch only "decisions >= 12" beat shuffled labels (chance 0.028 on rework, 0.048 on fix-message). On the older batch the same fact is nothing (0.379 and 0.380). Files changed, files >= 6, and wired-into-a-gate never separated on either batch. With ten looks per batch, one or two under 0.05 is what chance alone gives, so none of these earns a place on the card yet. Her decision count may still be right; this window cannot show it.
- **The card's one number did replicate.** A file's own fix history: on the older batch, files with more fixes behind them were followed by a fix 0.71 of the time against 0.19 (shuffled-label chance 0.000), the same as the first batch (0.55 against 0.04, 0.000). Against "rework" (any later touch) it is weaker on both batches (0.02 and 0.097). Importers separated on rework in the older batch (0.013) but not in the newer (1.000), so it is not stable and stays off.
- **Limits, plainly.** Both batches are our own history, the older with a base rework of 0.86, so almost everything gets touched again and that outcome is a poor measure of defect. The fix-message outcome is a recall-only label and undercounts. "Fix history predicts later fixes" is partly "a file that is being worked on keeps being worked on". Reversibility was not measured. Aria's facts were run from my tree's `decision_delta`, which may differ from hers.

## What the walk changed (walk-bf1cf813d898, nine lenses)

1. **Test before build (Peirce).** Replay the card over the last fifty closed changes and see whether it separates those that later needed a fix from those that did not. If it does not, it is noise and the middle band stays a one-sentence reason plus the structural ends. This comes first, as a read-only report.
2. **Four numbers only to start (Carmack):** importers of the touched files, whether one revert undoes it, decisions added or removed, and prior follow-up fixes to that file. Test coverage and "his words involved" wait until the four have earned a place.
3. **Sample size beside every number (Hinton):** a figure from a handful of cases prints "too few to read".
4. **Grading is symmetric (Meadows, Aristotle):** an overkill (every lens changed nothing) shows as plainly as an underkill, so heavy is not the safe side; the record carries both words.
5. **Fast pain as well as slow (Beer):** a revert, a failing hook or test the same day as a merge counts as an early underkill, since a fix weeks later is too slow to teach.
6. **Outside readers (Godel):** outcomes come from fix commits, his corrections and audit holds, never my own labels, and Aria and Aletheia read the per-kind totals.
7. **Three separate concerns (Dijkstra):** the card, my one-sentence decision, and the grade are three pieces; the card never knows what I decided and the grade never feeds the same change's card.
8. **Retire the old tables behind tests (Feathers):** find every consumer of the 5/9/12/15 and 0/2/4/6 tables first, pin what each does today, then retire.

## First replay result (2026-11-20, `council_card_replay_over_fifty_changes_2026-11-20.py`, read-only)

Fifty changes to `src/divineos` on origin/main, each with a thirty-commit look-ahead. Outcome A: a later change touches the same file (rework, 62 percent base rate, too common to mean defect). Outcome B, recall-only and used only for measuring, never for judging: a later change touching the same file has fix, revert or repair in its message (26 percent). Each card number split at its median, then checked against 2000 shuffles of the outcome:
- **Prior follow-up fixes and touches to the file:** separates well. Rework 0.46 vs 0.82 (chance 0.02); fix-message 0.04 vs 0.55 (chance 0.000).
- **Files touched:** a weaker signal. Fix-message 0.17 vs 0.47 (chance 0.05); rework 0.54 vs 0.80 (chance 0.12).
- **Importers (blast radius):** no separation on rework (0.61 vs 0.63); fix-message 0.19 vs 0.37 (chance 0.19), not distinguishable from luck.
- **Branch-node change (my stand-in for decisions added or removed):** no separation (chance 0.38 and 0.55).
Honest limits: fifty changes from one recent burst; "prior touches" may only mean "a hot file gets touched again", which is churn and not proven defect, though the fix-message outcome backs it more; my earlier "control" (any change with five later touches counted as rework) was true by construction and proved nothing, which is why the shuffle check was added. So by Peirce's rule, importers and branch-node count are NOT earning a place on the card yet, the file's history is, and files-touched is borderline. Reversibility was not measured.

## Next, in his order
Walk this draft; build the card as a read-only report first and look at it against the last fifty changes; send to Aria; then retire the old tables with tests; then audit.
