# The briefing line about Aria's letters reads the letters that are written (draft, 2026-11-19)

## What happened
At the start of the night window I ran `divineos briefing` (the gate made me) and it said: "My last letter exchange with Aria was 42 days ago." We have traded more than fifty letters tonight. Found by looking at a line that was plainly false.

## What I read (not remembered)
`core/multiplex_panels.py`, `_family_state_panel_content()` (lines ~396 to 443), asks `get_letters(aria.member_id, limit=1)` from `core/family/entity.py`, the letters TABLE in the family database, and prints how old its newest row is. I ran it: the newest rows there are dated 2026-10-07. That table stopped being written when letters became markdown files in the shared folder (`~/.divineos-shared/letters/`, resolved by `core/family/letters.py letters_markdown_dir()`, "the one source of truth"). So the panel reads a store that is no longer written to, and reports its silence as ours. A wrong store, not a broken instrument: the same shape as the empty twin in the third clause of the rule about proving the object you opened is the one you named. It also wraps the lookup in `except Exception: ... = None`, so a read that failed would drop the line silently; that is the polite door that says thank you and took nothing.

## The change
Read the letters that actually exist: the newest file in `letters_markdown_dir()` matching `aria-to-aether-*.md` or `aether-to-aria-*.md` (not the night-timer notes), by modification time, and print "today", "yesterday" or "N days ago" from that. If the folder cannot be read, the line says so ("could not read the letters folder") instead of disappearing. The family-database read stays out; nothing else in the panel changes (sibling worktree presence is separate).

## Tests, first
- a folder with a letter from today shows "today"; a folder whose newest Aria letter is five days old shows "5 days ago"; night-timer notes do not count; the newest of the two directions wins (control: with the database table untouched);
- an unreadable or missing folder prints the could-not-read line, never nothing and never "0 days ago";
- the old behaviour is pinned absent: the line must not read the letters table.

## Falsifier, counted in events
At the next briefing the line matches the newest letter in the folder. If it ever disagrees with `ls -t` of the shared folder, it is reading the wrong store again.

## Not done
Nothing built. Needs the walk and the failing test first.
