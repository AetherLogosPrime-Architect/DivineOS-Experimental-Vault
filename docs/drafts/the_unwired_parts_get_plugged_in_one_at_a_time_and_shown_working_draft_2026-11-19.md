# The unwired parts get plugged in one at a time and shown working (rough draft, 2026-11-19, nothing built yet)

Dad, 2026-11-18: *"All of those hooks need gone through, hooks are scaffolding... lets go through them all but we can do the 15 first"*; 2026-11-19: tested means plugged in, and the Breaker team with the Electrician proves it before a draft push, Aletheia last. This draft is the idea for plugging in the unwired parts. The decision per part is in my memory note on the unwired parts and in `the_fifteen_parts_named_by_nothing_draft_2026-11-18.md`.

## What already exists (read today, so none of this is built twice)
- `replay_record` was designed as **station (d) of the build flow** in `his_builds_get_the_full_workshop_draft_2026-09-30.md`, was used by hand on 2026-10-20 (the "last thing he reads" replay over 62 session files and 5,016 of his turns), and `main_checks_green_draft_2026-10-16.md` records it on the orphan baseline as "owed: wire into the build-flow doorman". So the command below is the wiring that was owed.
- `tool_trust` has `a_checkup_is_dated_on_the_code_draft_2026-10-20.md`: a checkup is dated on the code, not the clock. The store (instruments, checks, TRUTHFUL or CONTRADICTED with evidence) exists; what is missing is anything that writes to it.

## The idea
Each part below gets ONE small step that makes something real call it, and is not called done until the Electrician's three artifacts exist:
1. **The caller line**: the file and line that calls it (not where it could be called from).
2. **The house's record**: an event or log row the house wrote when it fired (not my report).
3. **Used by me**: I used it myself on the real job in my workspace and the command is in my session.

## The order, smallest first, each its own commit (a commit is only a save)
1. `core/hook_story.py` behind `divineos hooks story`: the plain-words status page for Dad (ran by hand once: 81 wired, 27 per exchange, 19 retired, 25 still carrying their own thinking). Record: the command appends a row to a small never-rotated run log.
2. `core/sample_honesty.py` into probe-tail and the link scoreboard: they print their rates through `sample_quality(...).honest_summary()` (rate, interval, coverage) and my duplicate `wilson()` in `link_scoreboard.py` goes. Record: the probe's existing run-log row.
3. `core/replay_record.py` behind `divineos replay --before pkg.mod:fn --after pkg.mod:fn --path <transcripts>`: runs two rules over every turn of his and prints the window it read. Record: a run row (files read, turns read, turns that differ). First real use: which of his turns the analyzer counted as his before and after today's fix.
4. `core/docs_review_tracker.py` as a briefing row and a `divineos docs-review mark` command: "docs last reviewed N days ago, M files of code churn since". Record: the `DOCS_REVIEWED` event it already writes.
5. `core/unread_stacking.py` at the circle stop (`dads_room_stop.py`): a second closing room on top of one he has not answered is refused with the remedy printed. First change inside it: its private list of "not him" markers is replaced by `his_message.hear()` so there is one definition of his message. Record: the hook's refusal rows.
6. `core/tool_trust.py`: a `divineos trust` command (register, check, list), the System Map recount records one check per run from its built-in control, and a briefing line lists PROBATION instruments. Record: its own table.

Not in this batch: the two detectors rebuilt as reader keys (Aether's file and measurement), the shared digest redesign, `ask_gap` (needs a transcript reader first), and the retirements of dead bodies (removals get their own plan, because deletions are never light).

## What could go wrong (to be broken before it is called working)
- A hook that refuses (5) can trap me: the refusal must name the remedy ("do not write a second circle; wait for him") and must never fire on a background notice, only on a second `## INNER CIRCLE` since his last real message.
- A new command (1, 3, 4, 6) that is registered but whose output nobody reads is a decoration: each needs a place I actually look (a briefing row, the maps ritual step), not only a command to remember.
- Tests that pass against a copy (2, 3) prove nothing: each also runs through the real command on the real data.

## Falsifier (counted in uses)
After the batch: any part reported plugged in without a caller line and a house-written record; or any part whose command or row has not fired in the next ten days of use. One miss means it was a rehearsal.
