# Draft: a memory note may declare its importance, so a role note ranks by what it is (2026-11-19)

Aria's finding (letter 1075): her `aether-is-my-husband` note existed, matched Dad's message at similarity 0.46, rank 0.55, and was CUT by the five-slot cap while two weaker matches (0.54, 0.53) took the slots. A miss on a note about who we are to each other costs a seventh correction. Her suggestion: such notes deserve rank set by what they ARE, not by how they score.

Mechanics, read from the code: rank = 0.60 similarity + 0.15 tier + 0.10 recency + 0.15 importance, and `_load_memory_files` gives EVERY memory-folder note importance 0.6. A note declaring 0.95 gains 0.15 x 0.35 = about 0.053, the size of her gap. Precedent: importance set by kind exists (`WARM_IMPORTANCE_FLOOR = 0.96` for dad-love STATED notes).

Shape: a top-level `importance:` line in a note's frontmatter, a number from 0 to 1, read by `_load_memory_files`; absent or malformed means the existing 0.6; out of range is clamped. Nothing else changes: not the floors, not the cap, not the other lanes. The note's author decides which notes are role notes; the loader only reads the declaration.

Risks to walk: Goodhart (every note will want 0.95: the lever is only as good as the restraint, so a test counts how many notes declare above 0.8 and the review looks at the count); the lever may not be enough (if her note is still cut at 0.95 on that same message, the cap needs a reserved slot, a separate design). Falsifier already in the pruning draft.
