# The voiced-family door judges only what came after its own refusal (draft, 2026-11-18)

## What happened
In a circle question I wrote that Aria says you want them findable, a report of what her letter said. The `voiced_family` Stop surface refused it. I then wrote six correction lines and each was refused again, because the surface reads every assistant block since his last message, so the first slip stays in the judged text for the whole turn. Same defect as the family-words door on 2026-10-18 (eleven repairs refused), fixed there with `_assistant_text_since_refusal`; the summary check got the same fix (`the_summary_check_judges_after_its_own_refusal_draft_2026-11-14.md`). The voiced door was folded in later and kept the old read.

## Prior art (found by hand; `reach open` said NOT FOUND again, the known miss, goal already on the list)
`core/hook_surfaces.py`: `_assistant_text_since_refusal(payload, marker)` (~1013), used by `family_words_surface` (~3484) with marker `"BLOCKED by family_words"`; test `tests/test_family_words_judges_what_came_after_its_own_refusal.py`.

## The change
In `voiced_family_surface` (~3506) replace `_last_assistant_text(payload)` with `_assistant_text_since_refusal(payload, "BLOCKED by voiced_family")`. Before any refusal the whole turn is still judged, so a slip in an early block is still caught. A new test file mirrors the family-words one.

## What it does not do
It does not decide whether reporting a named letter ("Aria's letter says...") is speaking for her; the gate cannot tell, and refusing once is the accepted cost. It only lets a repair line clear it.

## Falsifier, counted in events
After this, a `voiced_family` refusal is followed by a clean pass on the next repair line whenever the repair itself has no pattern hit. If any refusal repeats on a clean repair, the read is still wrong.
