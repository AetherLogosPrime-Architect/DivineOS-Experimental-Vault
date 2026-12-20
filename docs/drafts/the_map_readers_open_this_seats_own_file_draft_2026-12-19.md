# The map readers open this seat's own file first (draft, 2026-12-19, Aether)

Author: Aether
Status: DRAFT. Order: reach check done, walk in the chat, tests first, built live in this house, used on a real briefing, then audit. Not on GitHub until it runs live in both windows (Dad's 11-10 rule).

## What Dad said

> *"a hook cannot even qualify for a star.. only structure can"* (2026-12-19, 12:07 PM, filed as correction #962)

and, the same day, that the map is "not trustworthy or complete" and every piece needs a certificate. Trust starts with the map the briefing and the memory link show me being the map that was just counted.

## What is wrong, measured this afternoon

The sleep recount (built today, committed `1924cc8fe`) ran live at 5:02 PM on its own and wrote this seat's file, `~/.divineos-shared/maps/system_map.aether.json` (560,254 bytes). The cards for the memory link and the standing block in the briefing read `system_map.json` only (`core/map_cards.py:50`), which was last written at 1:24 PM and has 350,403 bytes. So the fresh, certified numbers exist and nothing I read reaches them: the map I am shown is a picture from before the recount.

## The change

`load_system()` with no path given opens `system_map.<seat>.json` for the seat the checkout is (asked of `sibling_audit_rounds.this_seat()`, never hardcoded) when that file exists, and the shared `system_map.json` only when this seat has none yet (a seat that has not carried the recount, or a fresh clone). An explicit path is read as given. A seat file that exists but cannot be read is loud (`MapUnreadable`) and is never replaced by the older shared file: a broken fresh picture must not quietly become a stale one.

## What it must not do

- Read another seat's file as mine (`system_map.aria.json` is hers).
- Hide that it fell back: the card already carries the map's own date and says it cannot confirm a part works, so a stale shared file still announces its age.
- Touch the shared file. The recount keeps writing per-seat files only.

## Falsifier

After a real sleep on this seat, the briefing's map line shows the new date and the new part count, not the 1:24 PM numbers. If it still shows the old file, the change did nothing.

## Tests, first

This seat's file wins over an older shared one; another seat's file is never read as mine; no seat file means the shared one is read; an unknown seat reads the shared one; a broken seat file is loud and not replaced; an explicit path is read as given.

## Owed, not part of this change

Backups: each recount keeps the file it replaces, so the maps folder grows about half a megabyte a day. Pruning them belongs to its own change with a rule written down first (they are the only copy of earlier counts).
