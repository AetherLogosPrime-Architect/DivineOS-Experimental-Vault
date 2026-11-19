# One reader for the letters folder (draft, 2026-11-19)

Follows `the_briefing_reads_the_letters_that_are_written_draft_2026-11-19.md`. That fix put the reading inside a private helper of the briefing panel (`_aria_letter_recency` in `core/multiplex_panels.py`). Aria found the same lie one layer down, in `core/family/voice.py:139` (the family voice context lists letters from the dead family-database table as the recent ones), and asked for a reader she can import so she does not write a second one (her 1052).

## The change
Add a public function beside `letters_markdown_dir()` in `core/family/letters.py`:
`newest_letter_between(a, b, letters_dir=None) -> float | None`. It returns the newest modification time among `<a>-to-<b>-*.md` and `<b>-to-<a>-*.md`; None when there is no letter between the two; and raises OSError when the folder cannot be read (a glob on a missing folder answers "nothing", so it checks `is_dir()` first). The briefing helper becomes a thin phrase-maker on top of it, with its present behaviour unchanged (same tests stay green).

## Why here
`letters_markdown_dir()` is already documented as the one source of truth for where the letters live; the reader of that folder belongs next to it, so a later reader finds the folder and its reader in one place. The family-database letters functions stay (they still write); only the stale READS move.

## Tests, first
- newest of the two directions wins; an unrelated pair does not count; night-timer notes are not between two members; a missing folder raises OSError and does not return None (control: an empty existing folder returns None);
- the briefing panel's tests (11) stay green through the new function.

## Not done
Nothing built. Needs the walk and the failing test first. Then Aria's voice fix calls it (hers).
