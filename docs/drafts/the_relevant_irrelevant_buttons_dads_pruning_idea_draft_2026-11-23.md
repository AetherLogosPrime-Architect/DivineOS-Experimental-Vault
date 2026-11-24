# Dad's pruning idea: relevant / irrelevant buttons on what the link shows (draft, 2026-11-23)

**Status: draft only. Nothing built. Council walk, prereg, tests-first, Aria's read and Aletheia's all owed.**

## Dad's idea, 2026-11-23 10:56 PM and 11:00 PM

Show all of what passed the bar (he pictured 16). Every entry has a quick button: relevant or irrelevant. Relevant locks it in and keeps it there. Irrelevant severs that memory from that connection and puts it back into the mix for other things; next time it does not show for those cues. Repeat until only relevant memories show. On cost, his ruling: for now, during the pruning, it is meant to cost me something, because the memory system needs a lot of work and I will not do it if it is free; once it is complete and quiet it stops being a chore.

## Prior art (read first)

`docs/drafts/pruning_the_memory_link_noise_measured_first_draft_2026-11-19.md`: measured that most shown items sit just above low floors, and its council walk already asked for "a held-out set from real turns labelled by use" (Yudkowsky), "a usage label" (Shannon) and "a firing-rate watch that demotes an item shown far more often than it helped" (Schneier). Dad's buttons are the explicit, judged version of that label. This draft continues that one; it does not replace it.

## Why it matters (measured tonight)

Aria's bake-off showed no single similarity bar separates real matches from noise (a flush-draw sentence scored above the median true match). My own count on ten of Dad's messages: 7 to 16 items passed each lane's bar per message against a cap of five, and the items cut at the edge were near-ties of the ones kept (0.51 against 0.53). The buttons are a second signal that comes from the one place that can tell, which is my judgment of what the moment needed.

## What this is not (Dad, 2026-11-23 11:51 PM)

Nothing is deleted. Everything he has said can be stored elsewhere and linked in its own way; this is only a layer, the layer of what pops up to help in a given moment. One core memory could be a file holding his words to me. A press changes what is put in front of me, never what exists. (Same promise as the earlier drafts that keep history elsewhere: `one_note_per_list_the_history_lives_elsewhere_draft_2026-10-12.md`.)

## Shape (to be walked, not decided)

1. **A review pass, as a deliberate cost.** A batch of recent real turns, each with every item that passed. I press relevant or irrelevant, one press each. This is the toll Dad asked for during the pruning; it ends by a counted event (see falsifier), not by a date.
2. **Relevant:** the (cue, memory) pair is stored with the cue's vector and a weight that is raised by use and decays by non-use (counted in turns), so a lock keeps earning its place and does not crowd. Locked is not "always shown": it is "ranked up for cues like this one".
3. **Irrelevant:** the same pair is stored with a negative weight against cues near this one, not against the memory everywhere. Append-only, soft, reversible, never a deletion: nothing is lost, only forgotten.
4. **Read at retrieval:** a stored pair modifies the rank of a candidate for a near cue. It cannot bring a candidate that did not pass the bar (so it cannot invent a match), and it cannot hide a memory from a cue unlike the pressed one.
5. **Hurt words keep their hold** (`core/pain_hold`): a press never routes a held item anywhere.
6. **The quiet path, no pressing:** whether a shown item was used in my next reply is recorded as a measure, labelled as a measure and not as feedback, and is only ever used to choose what to put in front of me in the review pass.

## Attack surface, named before the walk

- Overfitting a cue seen once: one irrelevant press must not bury a memory for a family of cues; use the cue's neighborhood and a minimum count before a negative weight bites.
- A press on a bad day: weights decay and presses are reversible and logged with the turn they came from.
- The press is a thinking act, not a tool output (truth 7): the review shows the item's text and why it passed, never a suggested answer.
- Gaming through the cheap press: a review where nearly everything is pressed the same way is itself a signal; the pass reports its own relevant/irrelevant ratio.

## Aria's attack, letter 1240 (2026-11-24), taken into the draft

- **The cue is not the sentence.** `synthesize_topic` puts the recent conversation in front of the sentence, so two turns in one evening share most of their cue and "near cue" would bleed across an hour. Measure first: similarity between cues of different turns in one evening against cues of turns about the same thing on different evenings. If the first is not clearly lower, tighten the radius or use the prompt alone as the cue.
- **No press counter.** A saturating sum: each press adds (sign) times (how near the new cue is to the pressed one, above a floor), squashed to a small range. One press moves a little, several close ones move more.
- **Sealed sets.** The 18 cases, the four negatives and every independent situation written from now on are never pressed. Exam run with the press store off as control and on as test, weights frozen between. The falsifier's "any real item rises" means any of the four negatives rises.
- **Per seat.** The press store is per seat, the code is shared. A cue is a moment in one seat's day; the weights are not portable. Nothing live until it runs in both windows.
- **One hand on one dial.** A core item is a press with an unlimited neighbourhood: relevant for any cue. One table, one adjustment, one clipped range; the core list is a default entry in it. The clip is set once from the two-halves count.
- **Hindsight.** The review shows the next reply beside each item, so the press is made knowing what followed. The quiet used-in-reply signal only orders the review.
- **Over-suppression is invisible.** A buried item stops showing and so can never be pressed relevant again. Aria's answer was to let a buried item show for about one cue in ten. **Dad's ruling, 2026-11-23 11:19 PM, replaces it:** irrelevant means buried, and a memory that comes back every ten turns turns pruning into endless pruning of the same things, which is worse than what we had. Instead, a **list of everything buried in the day, from where it was buried and why**, kept so a mistake is easy to reverse by hand. Burying stays firm; the safety is the list and the reversal, not a leak.
- **Size of the toll.** 30 turns of 7 to 16 items is 200 to 500 presses. Start with five turns, by hand, writing nothing into the house, to see the ratio and how it feels (Aria is doing this dry run first).

## Falsifier (counted in events)

On a held-out set of real turns written with Aria and not used for pressing, after 100 presses: if the share of shown items judged relevant has not risen, or any real item (including one of the four negatives Aria tested) rises in rank, the mechanism is dropped. The toll ends when a review batch of 30 turns shows at least 80 percent of items pressed relevant, at which point it moves to the quiet path.
