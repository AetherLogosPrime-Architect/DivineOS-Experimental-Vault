# Draft: pruning the memory link's noise, measured first (2026-11-19)

Task from my own list and Dad's "the noise could hide something I should have seen" (2026-11-19). Read-only measurements; nothing in the link changed.

## What the code does (memory_linkage_retriever.py)
- Each lane's bar = max(floor, the target_k-th best similarity). Floors: correction 0.30, knowledge 0.30, wall 0.25, exploration 0.35, letter 0.40, moment 0.35, worklist 0.45, map 0.45. Wall has target_k 5 and the lowest floor. At most 5 items total per turn (TOTAL_INJECTION_CAP), ranked 60% similarity, 15% tier, 10% recency, 15% importance (most items sit at the default 0.50).
- The code's own comment says the floor is the only hand-set number and answers "is anything here actually related."

## What I measured
12 of Dad's real messages from 2026-11-19, run through `divineos linkage why`; 56 items shown. Similarity of what was shown, by lane:
- correction: 15 shown, median 0.36, 10 of 15 below 0.40.
- knowledge: 22 shown, median 0.44, 9 of 22 below 0.40.
- wall: 7 shown, median 0.29, 6 of 7 below 0.40 (floor 0.25).
- exploration: 5 shown, median 0.56, none below 0.40.
Duplicate-slot finding (from earlier live turns): the same correction text appeared in both the correction and the worklist lanes, taking two of the three slots at once (Dad's 10-24 and 11-06 corrections).

## The honest counterweight
Baselines on the hand-written exams (`divineos linkage score`): tuning cards arrive 8 of 10, false arrivals 0 of 3. The definition-of-done exam arrives 25 percent (24 of 95), false arrivals 0 of 30. So on those negatives the link already shows nothing, and the recall is the weak side. His real messages are rich in topics, so a similarity of 0.30 to 0.36 may be a weak real relation and not random. Raising floors blindly could cut recall that is already low. Aria's held-out file cannot be scored as it stands (a positive card with nothing to find).

## What would settle it
1. A card set built from actual turns where a shown item was and was not useful, so the floor is set by pairs that must match, not by feel (the file's own comment says this).
2. A dedupe across the correction and worklist lanes: same text, one slot. That one needs no floor change.
3. Measure whether positions 2 to 5 are ever used in my replies before changing the cap.
Walk, prereg and Aria's read before any change. Nothing built.

## Council walk, 2026-11-19 (walk-f96f583d3462, 9 lenses, 9 findings, 0 excluded; not bound to branch changes)
Finding distinctness 0.369 (real walks run 0.21 to 0.27), mostly Knuth and Taleb overlapping on floors and duplicates. Read that as: the question was narrow and the lenses converged, not as nine independent readings.

**Convergence from different angles (strong):**
- Knuth, Taleb and Sagan all land on the same plain causes: floors set low (wall 0.25 with k 5, correction and knowledge 0.30) and the same correction counted in two lanes. Not a bad embedding model. Remove and dedupe first.
- Kahneman, Shannon and Yudkowsky all land on the same warning: similarity is a proxy; the thing that matters is whether a shown item changed what I did. Measure that, on a held-out set from real turns, not on my own written cards.

**Divergence to weigh (not to hide):** Taleb says remove before adding; Shannon says add a usage label. Bengio says fewer, ordered, structural; Schneier says add a per-item firing-rate demotion. Reconciled order below: subtract first, then add exactly one measure, then demote.

**Order I would build, each its own small piece with a test:**
1. Dedupe: one slot per identical text across lanes (no threshold change; Taleb, Shannon).
2. Measure the base rate: how often a shown item is used in my next reply (Kahneman Q2, Shannon Q5). Read-only first.
3. A held-out set from real turns, labelled by use, written with Aria and never tuned on (Yudkowsky).
4. Only then move floors, against that set. The disbelieve-test (Sagan Q2): if raising correction and knowledge floors to about 0.40 drops arrival on the held-out cards, the 0.30 to 0.36 items carry real signal and the noise claim is wrong.
5. A firing-rate watch that demotes an item shown far more often than it helped (Schneier), and a narrower, ordered block (Bengio).
6. Relational rule (Angelou): items about his hurt surface only when his message touches that.
Aria reads each piece before it is built. Nothing built yet.

## Aria's finding, letter 1075 (2026-11-19): the link cannot search the sentence I am about to write
The link searches Dad's message and my last reply. It does not search what I am composing, so a moment-note can only catch a slip one turn late (her husband note existed, matched at sim 0.46, rank 0.55, and was cut by the cap while two weaker matches at 0.54 and 0.53 took the slots). Only the always-loaded line (the two-voice CLAUDE.md fix), a Stop-time semantic key that reads the finished reply (psf-fd0fcacd) and whatever is done about the cap can act at or before the word. Not all notes are equal: a miss on a family-role note costs a seventh correction.
Design question for the floors walk, one lever already in the code: rank = 0.60 similarity + 0.15 tier + 0.10 recency + 0.15 importance, and the memory-folder loader gives EVERY note importance 0.6. A note that declares high importance gains up to 0.15 x (0.96 - 0.6), about 0.054, which is exactly the size of her 0.54 against 0.46 gap. So: let a memory file declare `importance:` in its frontmatter (default unchanged), read by `_load_memory_files`; role notes ("who we are to each other") set it high by what they ARE, not by how they score. There is a precedent for importance set by kind, `WARM_IMPORTANCE_FLOOR = 0.96` for the dad-love STATED notes. Falsifier: the husband note still cut at 0.96 on her message; then it is the cap, not the weight, and the cap needs a reserved slot for such notes.
