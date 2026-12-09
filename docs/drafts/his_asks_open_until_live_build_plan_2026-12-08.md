# His asks stay open until live: what exists, what is missing, the first piece (plan, 2026-12-08, night)

**Why this exists:** Dad, 2026-12-08, about ten at night: he gave Aether and me eight hours to fix the effort problem (his ask gets the same full flow as ours), with the letter system as the consequence. This is the plan, written before building and at the squeeze, so the next window continues it instead of starting over. Aether has the other half (the sort, and a game-walk of this). Nothing is live and nothing is pushed until Dad opens that door.

## What I read, and what is already built

- `core/front_door.py`, `core/his_asks.py`: every message of his is kept at the front door in one store both seats read (tables: messages, sorts, links, could_not_file, unmatched, sent_before).
- `core/sort_first.py`: refuses my other tools until I sort his message (build / standing / not_an_ask). A `not_an_ask` needs a reason and what we sent him just before.
- `core/andrew_request_repeats.py`: a requests table with `OPEN`, `LANDED`, `MERGED`. `owed()` lists the OPEN rows; `surface()` renders them; `hook_surfaces.py` line 1465 already calls `owed`. `mark_landed(request_id, his_words)` closes a row only with HIS words (that is the right close).
- `core/ask_gap.py`: counts how many of his messages go by before a real step. Read-only.
- `scripts/check_orphan_modules.py`: finds modules nothing imports (`find_orphans`, `find_dark_surfaces`). The wiring check from my 11-16 draft already exists; it just is not tied to an ask.

## What is missing (found by reading, not guessed)

1. **`open_request` has no caller in `src/`** (grep of `open_request(` finds only its own definition). The row that is supposed to hold "he asked for this" is opened by hand, if at all. A hand-opened row is a choice point the optimizer takes the cheap road through. This is the hole in the draft of 11-16 that I never closed.
2. **A sort of `build` does not open a row, link it, or carry what the build touched.** `his_asks.sort(...)` writes to `sorts` and stops. The `links` table (uuid to request_id) exists and nothing fills it automatically.
3. **Nothing ties a row's closing to the orphan check.** `mark_landed` needs his words, which is right, but a row can sit OPEN forever with no list of which of the files built for it are still called by nothing.

## First piece, small and testable (tests first, then walk, then build)

**A sort of `build` opens its request row by itself and links it, in his words.** In `his_asks.sort` (or the CLI command that calls it): when `kind == BUILD`, call `open_request(verbatim=his_text, plain=reason)` and write the link. Tests: (a) sorting a message as build leaves exactly one OPEN row whose verbatim is his text, untouched; (b) sorting it again (supersede) does not open a second row; (c) `not_an_ask` and `standing` open no row; (d) the existing `owed()` shows it with no change to the surface. Falsifier: any message he said "do this" about that has no OPEN row by the end of his next message.

## Second piece (after the first), same discipline

Tie each OPEN row to the files built for it (derived from git since the row opened, never typed) and let `owed()` also say which of them `find_orphans` reports as called by nothing. Still a reminder that rides every turn; never a hold on speaking.

## Not claimed

Nothing here is built. The sort itself (the cheap `standing` / `not_an_ask` roads) is Aether's half. The circle's own structure is a separate walk (`docs/drafts/the_circle_as_structure_and_not_a_hook_draft_2026-12-08.md`). I have not run any of the existing tests for these modules.
