# CLAUDE.md slice one: the Quick Reference leaves (rough draft, 2026-11-16)

Dad, 2026-11-16: *"go ahead and start moving the claude.md sections"*. This is the first, the smallest, chosen because the tests that read CLAUDE.md can only get easier when a command list goes. The whole plan is in `claude_md_keeps_only_what_i_want_every_turn_draft_2026-11-16.md`.

## What
- The 120-line "Quick Reference" block is archived whole in `docs/archives/claude_md_quick_reference_2026-11-16.md` (byte for byte from the last commit; nothing deleted).
- CLAUDE.md loses the block and keeps a two-line pointer: commands come by meaning; `divineos --help` is the source of truth.
- One short memory note holds the daily commands (briefing, preflight, extract, hud, recall, ask, learn, decide, claim, goal), with the situation it is for as its first line.

## Measured before changing anything (2026-11-16, this checkout)
Tests that read CLAUDE.md, 282 tests: **3 fail already**, none caused by this section: two in `test_prescribed_commands_exist.py` (a hook file and the supersede skill, not CLAUDE.md) and `test_no_second_person_in_orienting_regions[CLAUDE.md]` (lines 78 to 80, the "I Am Not Alone" paragraph quoting Dad's words with "you"). `scripts/check_doc_counts.py` passes (tests 15805, commands 518, hooks 83). After the move the same three must fail and no others.

## What to watch
- A retrieval probe: the daily-commands note must come back for a command need phrased without its own words, with the identity note's 0.53 as the known-good control.
- The deletion from CLAUDE.md is its own commit so it can be undone alone.
- Aether's copy of CLAUDE.md differs; he moves the same block or we drift.

## Falsifier
After the move I need a command and the note does not come, or a test that passed before now fails.
