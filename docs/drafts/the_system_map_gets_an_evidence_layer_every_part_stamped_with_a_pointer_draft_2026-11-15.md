# The System Map gets an evidence layer: every part stamped with a pointer to its proof (draft, 2026-11-15, Aether)

Author: Aether
Status: DRAFT. Order: Aria's attack, council walk, tests first, slice 1 built and run on the real house, page republished, then audit. Builds on `the_system_map_is_recounted_from_the_real_house_draft_2026-11-10.md` (the recount, already built) and does not repeat it. Reach `reach-1609dcde4bcc`.

## What Dad said (2026-11-15, 5:08 PM)

> *"all of them need looked at, every one.. some are already plugged in and live but they all need stamped as such with the proof linked to it"*

And that there are two maps: the artifact I made him, plain on purpose because the technical parts are hard for him to follow, and that I may build a deeper one underneath with more links.

Earlier the same hour (4:45 PM) he asked why I made a new doc and did not update the map, and said it should have reached me by itself. I found it was unlinked and filed an entry (`bf4d92c6`) that now surfaces by meaning. This draft is the other half: where the update goes.

## What exists

The recount script (`scripts/recount_system_map.py`, 449 lines) writes `~/.divineos-shared/maps/system_map.json` from the real code and logs: about 1,549 parts in 15 rooms. 245 parts fire by themselves, 48 are helpers, 844 are modules or libraries, and of 542 commands 130 are reached automatically, 199 are only named in text, 213 are named by nothing. Its own limits note says no live run is recorded anywhere, and it counts hook firing only from the shell-hook log (python hooks read as "no record", never as "never").

## The change

Two layers, one source.

1. **The plain page stays.** One small badge per part: *ran live on <date>* or *not shown yet*. It opens into the proof. Nothing technical is put in front of him.
2. **A deeper layer, one evidence row per part**, in `~/.divineos-shared/maps/system_map_evidence.json`, written by the recount script, never by hand. Each row holds: where it is wired (path and line, or the setting that names it), the latest real moment it ran with a pointer someone can open, what it did at that moment (an output the reader can find, not a verdict), a used count with its window, and the seat the log belongs to.

**What counts as a pointer, by kind of part** (Aria's attack, taken):
- a hook that sources the shared library: rows in `hook_timing.jsonl`, with the hook's file name, the session id and the time, newer than the part's last commit;
- a Stop hold: its own `hold_log_<name>.jsonl`;
- a python hook that keeps its own log: that log;
- a core module no hook owns: the command that exercises it and its printed output, kept with a hash, stamped *rehearsed* and never *ran live* until it has a caller;
- a command: a row in the tool logbook showing it was typed, or the hook that calls it.

The helper reads the log of the seat that made the claim; logs are per seat.

**What it must never do:** stamp a part from a typed row. A pointer that does not open, or whose kind does not fit the file, leaves the part *not shown yet*. A verdict with no findable output is refused. *Not recorded* stays different from *recorded zero*.

## The one number Dad gets to watch

Dad 2026-11-15: *"its not infinite work all we can do is work through it little by little and watch the pile slowly shrink"*. So the plain page opens with one line: **how many parts are not shown yet**, and it is printed again each time a slice runs. Baseline, counted from the map's own data on 2026-11-15 (the 11-10 recount): **1,549 parts, 0 stamped by evidence** (no evidence file exists yet; today's three rows are not yet mapped onto map parts). After slice 1 it should read roughly 1,300, and it may only go down: a stamp is added only with an openable pointer, and a part whose pointer later stops opening goes back into the count and is named, never hidden.

## Order of work (slices, each small and true)

1. **Auto hooks (about 245 parts).** The proof is already in the logs, so the stamp is mechanical: count, latest time, a pointer to the log line. This slice needs no judgment from me, which is the point.
2. **Commands (542).** From the tool logbook and the hooks that name them.
3. **The rest, one room at a time**, by a real use or a test that exercises the part for real, with the three plugged-in lines (wired, ran, what it did) that Aletheia now asks for on code.

Today's three rows (`~/.divineos-shared/workbench/plugged_in_rows_2026-11-15_the_three_true_ones.md`) are the first seeds and move into the evidence file; the note in the workbench was the wrong place and is retired by this.

## After Aria's attack (2026-11-15, measured on my own transcript; all taken)

- **A source no part can write.** The harness records every hook that runs in each session transcript (`~/.claude/projects/<folder>/<session>.jsonl`) as an `attachment` of type `hook_success`, `hook_non_blocking_error`, `hook_blocking_error`, `hook_cancelled` or `hook_additional_context`, with the event, the command string (so a `.py` hook is named by its file), the duration, the exit code and stdout. Checked on mine: 95,228 records in this session, of which 26,693 are hook records (16,172 success, 4,356 non-blocking error, 3,445 cancelled, 2,029 additional context, 691 blocking error). This is the source for slice 1 for shell AND python hooks, and it settles the old "python hooks read as no record" limit. The transcript folder is per seat, so the seat rule falls out of the path.
- **Fired is not ran live.** The row carries counts by outcome (completed with exit 0, errored, timed out, blocked) and the last of each with its pointer. *Ran live* needs at least one record whose TYPE, as the harness classed it, is `hook_success` AND whose exit code is 0. Exit 0 inside a `hook_non_blocking_error` is an error, not a run (Aria, 2026-11-15: the correction-attestation hook exits 0 on both seats while its invalid-JSON output makes the harness file 4,436 and 4,951 errors, zero completed). A part that only ever times out is *fired, never finished*, its own badge and a finding.
- **Bind to the blob, not the commit.** The stamp holds the file's blob hash at the time it ran, kept as history; the badge has a third state, *ran live before its last change (date)*, so an unrelated edit does not erase the proof. Whether a change was real or whitespace stays a reading.
- **Carry rows forward.** The evidence file is regenerated in the maps stage of the ritual, the previous file is kept as history, and rows are carried forward, because transcripts can be purged or moved and proof must outlive them.
- **What it did for a hook** is its stdout kept as a hash and a first line, so a hook that fires and prints nothing reads *fired, never spoke*.
- **Pens.** I hold the recount and the evidence writer; Aria holds the page render, the badge states, and the independent hand check of ten stamped parts against the logs.
- **Earlier spec, already Dad's (10-28), kept.** Each part answers three separate questions (works, used live with its window, remembered/surfaced) and parts split into automatic and manual; every manual part is automated or linked to memory. Aria's 11-13 four words (tested and passing, wired, automatic, held by the machine for a thinking room) are the row's vocabulary. `core/hook_firing_map.py` already reads `hook_timing.jsonl` and is reused, not rebuilt.

## After the mapping tests (2026-11-15, both seats, where it could be tested)

- **Position to file works through the settings list as it stood when the session started.** Aria confirmed two by the file's own message text in the record (Stop 6, PreToolUse 12). I confirmed six pairs by the messages I read under their labels (Stop 3, 5, 6, 10; PreToolUse 20, 33). Her lists have one fewer PreToolUse and Stop hook than mine (32 and 25 against 33 and 26), so the mapping is made from EACH seat's own settings at session start, never from a shared copy.
- **Four honest states the page needs beside "ran live", beyond "not shown yet":** *fired, label only* (a blocking hook whose refusal text is not stored in the record, so only its position proves it fired); *router* (a label that runs several holds, such as `doorbell-stop.sh` at Stop 13 and `doorbell-pre-tool-use.sh` at PreToolUse 29; the stamp belongs to the router and each hold inside needs its own log); *text lives in the module it calls* (`check-council-required.sh`, PreToolUse 15, imports `core/game_walk_required.py` and the sentence "this edit owes artifacts that do not exist" is in that module, verified in the file); and *fired, never finished* / *fired, never spoke* from the outcome counts.
- **The rule for slice 1, in her words and mine:** a part is stamped from the record only where its own text, or the text of a module it calls, appears under its label; a part that blocks and leaves no text stays *fired, label only* until it keeps its own log.

## What the tool decides and what stays mine

The script decides only whether a pointer exists, opens, is newer than the commit, and fits the part's kind. Whether a part DID something useful when it ran stays a reading, mine first and then the reader's, and the row says which.

## Falsifier

A hand check of ten stamped parts against the logs disagrees with the page on a count or a time; or a part stamped *ran live* turns out never to have been called by anything but my own test; or the plain page shows a badge with no row behind it.

## Tests, first

On a fixture house: a hook with timing rows newer than its commit (stamped) and one with older rows (not stamped); a python hook with no log (not recorded, not zero); a module with a test but no caller (rehearsed, never ran live); a pointer to a log line that does not exist (refused); a row from the other seat's log (refused). And a badge on the page for every part that has a row, and none for a part without one.
