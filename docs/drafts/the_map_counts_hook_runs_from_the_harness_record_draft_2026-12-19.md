# The map counts a hook's runs from the harness's own record (draft, 2026-12-19, Aether)

Author: Aether
Status: DRAFT. Order: reach check done, walk in the chat, tests first, built, run live through the real sleep, then audit. Not on GitHub until it is live in both windows (Dad's 11-10 rule). This is the hook slice of `the_system_map_gets_an_evidence_layer_every_part_stamped_with_a_pointer_draft_2026-11-15.md` and the plug-in for two modules that were written this morning and never called.

## What Dad said

> *"nothing is even considered built until it is plugged in and running live and automatically"* (2026-12-09)

and, on the map, that its numbers about what is automated and working are not trustworthy. My own preflight tonight listed `hook_record_counts.py` and `hook_label_map.py` as having tests and no caller: written, not built.

## What exists

The harness writes a record into the session transcript for every hook that runs (completed, errored, blocked, cancelled, spoke), and no part can write or edit it. `hook_record_counts.count_hook_records_in_file` streams a transcript and counts outcomes per (event, label); it read a 344 MB transcript in 2.4 seconds (measured tonight). `hook_label_map.file_for_label` turns a "command hook 13" label into the hook's file from the settings. The recount's hook rule today fills `f` (times seen firing) from the hook's own log or from `hook_timing.jsonl` start rows; a start is not a completed run.

## The change

`collect_house` reads this seat's own transcripts (the project folder named for the seat's checkout, never another seat's and never a worktree's), counts them, maps each label to its file through the settings, and sums per hook file. `recount_hook` then fills `f` from the harness's record FIRST (any outcome shows the hook ran: a gate that blocks is recorded as blocked, never completed), then the part's own log, then the start rows, and records the outcome mix as `runs`. The harness record ranks above a part's own log because a part cannot write it (the walk's Beer finding). The recount's notes say which sessions were read and which labels could not be tied to a file, with the count, never silently.

## The hazard that decides the rules

`hook_label_map` says it needs the settings as they stood when the session STARTED, because labels are positions. If I use today's settings on an older session, a hook added since shifts every later label onto the wrong file, and the count looks fine and is wrong. So only RECORDS dated after the last change to this checkout's `.claude/settings.json` are read, and that cut-off is printed. (First written as "sessions that started after"; the probe of the real folder showed this seat's current transcript opens in November, because a resumed session's file keeps the first run's records, so a file's first record says nothing about which settings its later records ran under. The test of the instrument against the real population caught it.) If nothing qualifies, the count says so in words, which is not the same as zero runs. Known limit, written in the function: a session process already running when the settings changed may keep its older positions for later records.

## What it must not do

- Count another seat's sessions (Aletheia's and Aria's live in neighbouring project folders) or a worktree's.
- Treat "no record" as "never ran": a hook with no readable run says so; a part that is not a hook is untouched.
- Hand a hook a star. A hook cannot carry one (Dad, 12-19); this is evidence about firing for the map's flags, not certification.
- Read the whole history by default: the window is the qualifying sessions of this seat, bounded by the cut-off.

## Falsifier

On the real sleep, the map's "auto hooks not seen firing" falls for hooks the harness record shows completing, and a hook I know does not fire still shows as not seen. A hand check of five hooks against their transcripts disagrees with a count, or an unqualified (older) session's labels are counted.

## Tests, first

Fixture transcripts and settings in a temp folder: completed runs are credited to the right file; a session that started before the settings change is not read; another seat's folder is not read; an unmapped label is counted in the notes and credited to no file; a hook with no record keeps its old source for `f`; no qualifying session says so plainly.
