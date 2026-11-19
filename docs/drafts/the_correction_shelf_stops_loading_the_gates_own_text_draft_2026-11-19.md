# Draft: the correction shelf stops loading the gate's own text (2026-11-19)

Aria's suggestion (letter 1069) after my dedupe run found one gate line filed 98 times on the correction shelf: `_load_corrections` in `memory_linkage_retriever.py` should skip a row for which `correction_marker.is_machine_origin_prompt(text)` is true. A filter at the reader; the history stays in the append-only file.

Prior art: `is_machine_origin_prompt` already exists (correction_marker.py:861) with a closed, hand-spelled tag list; it was built on 2026-09-18 after a gate's diagnostic was filed as if he had said it. Nothing in the memory-link loader calls it.

Measured today on the real shelf: 895 rows, 212 (24 percent) machine-origin by that test; 213 start with a bracket, one of which the test does not catch ("[false-positive fire, already labelled...]"); control: 0 of 80 rows that read as his own words are flagged.

Shape: in the loop, after the empty-text check, `if is_machine_origin_prompt(text): continue`. The test file feeds the real loader real-shaped rows, with the controls: a real correction that only MENTIONS a gate name still loads; an empty shelf; a shelf of only gate lines.

Not in this piece: the one bracketed row the house test does not catch (the tag list is spelled out one entry at a time on purpose; widening it is a visible edit in correction_marker, which is Aria's and the house's, not mine to do quietly). Retiring the three dead shell hooks is a separate piece.
