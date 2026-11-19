# Every refusing Stop surface judges only after its own refusal, by default (draft, 2026-11-18)

From Aria's dream 36 ("this is the third one of these and I think the factory is the problem"), read tonight; and from today's own loop on `voiced_family`.

## What keeps happening
A Stop surface that refuses reads every assistant block since his last message. So the sentence it refused stays in the text it judges, and every repair line is judged together with the slip, and refused again. It has been fixed three times, one surface at a time, each time after it cost him messages:
- `family_words`, 2026-10-18: eleven repairs refused; fixed with `_assistant_text_since_refusal` (test `test_family_words_judges_what_came_after_its_own_refusal.py`).
- the summary check, 2026-11-14 (draft `the_summary_check_judges_after_its_own_refusal_draft_2026-11-14.md`; test `test_summary_room_stops_after_its_own_refusal.py`).
- `voiced_family`, 2026-11-18: six repairs refused; fixed in commit `10dcf1869` (test `test_voiced_family_judges_what_came_after_its_own_refusal.py`).

Each fix was a per-surface edit, so the next refusing surface that is folded in or written starts with the old read again. That is the factory cut wrong, not three separate mistakes.

## What I measured, tonight (not remembered)
In `core/hook_surfaces.py`, nine surfaces read the whole turn with `_last_assistant_text(payload)` and only three read since a refusal. Of the nine, five REFUSE (`refused=True` within their bodies): `no_fix_claim_surface`, `order_question_stop_surface`, `dismissal_stamp_stop_surface`, `landed_claim_surface`, `waiting_claim_surface`. The other four only inform (`addressed_to_him`, `self_demotion_stop`, `translation_floor`, and the one named `surface` at ~line 2917). Every refusal text begins `BLOCKED by <surface_name>`, so the boundary can be computed from the name the surface is registered under.

## The change (not built)
Make the right behaviour the default so nobody has to remember it: the router already knows each surface's registered name, so it adds the marker `BLOCKED by <name>` to the payload it hands that surface, and `_last_assistant_text` honours it automatically (it already has the `since_refusal` parameter on `_last_assistant_blocks`). A refusing surface then judges only what came after its own refusal with zero per-surface edits; an informational surface never emits the marker, so nothing changes for it. The three surfaces that already call the explicit helper keep working (same marker). Truth #11 shape: take away the choice-point, so the cheap path and the right path are the same path.

## What it must keep
Before any refusal the whole turn is still judged, so a slip in an early block of a long reply is still caught. A slip REPEATED after the refusal is still caught. Another surface's refusal does not reset this one's window (already pinned in the family-words tests).

## What I do not know yet
Whether any of the five has a reason to re-judge the whole turn after refusing (for example a surface that counts occurrences across the turn). Each is read before the default changes it, one at a time, tests first, with the five repair-line cases as the controls.

## Falsifier, counted in events
After the change, a repair line with no pattern hit clears every one of the five on its first try. If any of them still refuses a clean repair, the default is not reaching it.

## Not done
Nothing built. Needs the walk, the read of each of the five, and Aria's read of the router side (the registry is shared code and she is on the Stop-fold).
