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

## Added 2026-12-07: the star, and what changed in three weeks (Aether; for Aria to break, then a council walk)

**Where this stood this morning.** Nothing above was built. No `system_map_evidence.json` exists. The page still carries the 11-18 recount; a report-only recount today printed 887 modules, 154 hooks, 552 commands, 124 added and 30 gone since. I found this draft only by listing the drafts folder; the house's own search (reach-6a2a7f65ee1f) returned one unrelated draft, and I had been about to write a new one.

**What Dad said today, about the map and the star** (his exact words are in my memory note `feedback_the_map_star_means_proven_solid_with_receipts_everything_else_is_suspect_dad_2026-12-07.md`; in my words here): the map lies, because much of what it describes as doing its job has never been shown to; every command, system and subsystem is suspect until it carries a description and proof of running live; and a star should mark a part that has met every requirement, including a retest by today's standards and being on main, so that a star means solid, with receipts.

**What I got wrong an hour earlier, which changes one line of the design above.** I told him the map never prints "this works". True, and beside the point: every part is described in the present tense, and that reads as a claim. So "the plain page stays" is not enough. Until a part has a star, its description is shown as what it is MEANT to do, and "not proven" is on the part's face, not in a footnote.

### The star is worked out, never typed

A part shows ⭐ only when ALL five receipts are on record, each one openable by someone else:

1. **Described.** A plain description of what it is for. A bare title, or "named by nothing: works only if I remember", is not a description. (Today 220 commands carry that line.)
2. **Retested by today's standards.** A test that was seen failing before the code, a real attempt to break it, and a control showing the test can fail (the naive-writer control in `tests/test_night_letter.py` is the pattern). The receipt is the test's name and the commit where it was seen red.
3. **Ran live in Aether's house**, by the pointer rules above (the harness's own hook record; a hold's own log; the tool logbook for a command), or, for a part with no automatic trace, a live row: what was run, what it printed, when.
4. **Ran live in Aria's house**, the same, from HER seat's records. A row from one seat never stands for the other (already the rule above; the star makes it a requirement, not a note).
5. **On main.** The file's blob on main equals the blob that ran in both houses, read from `origin/main`, not from a local copy.

Any receipt missing, unreadable, or pointing at a different version of the file: no star, and the part says which receipt is missing. A star is taken away the same way it is given, by the recount, when a receipt stops opening or the file on main changes. The previous star stays in the history as "had a star until <date>, lost it because <which receipt>".

### Added 2026-12-19, Dad's ruling: a hook cannot even qualify for a star, only structure can

A hook is a wire, not a part that does work. So **no hook row ever carries a star**; the recount refuses to print one. Stars belong to structures (modules and commands). The harness's hook record is only the receipt for step 3 ("ran live") of the structure behind the wire: did a real run reach it. Measured the same day on this seat: the harness record names a hook only on completed, errored and cancelled runs; the 9,130 blocks and 87,768 notes in 90 sessions carry no hook name, so per-hook counts could never have starred a gate that mostly refuses. Per structure the question is answerable (its own callers, its own tests, a live row), and that is what slice 1 builds. One-session finding for the cleanup list: 7,106 hook runs were cut off by their time limit (Stop hooks at 10,000 ms, PreToolUse:Bash at 8,000 ms).

### Why both houses, and why main

Both houses: Dad's rule 17 (done is two seats running one build) and what today showed, that eight guards exist in one house only. Main: his word today, and because a part that runs in our two live checkouts and is not on main is exactly the "live in our workspaces, never landed" state the board is full of.

### What today gives as the first rows, and why none is a star yet

Watched in both houses on 2026-12-07: the night-letter command and guard; the trust sentence at the top of the briefing (#866); review-by-use wording (#865); the switched-off `addressed_to_him` registration. Of these only #865 is on main (commit `795f584ae`). So today's honest count is **0 stars**, four parts with receipts 3 and 4, one of them also with receipt 5.

### The one number Dad watches becomes two

The line above ("how many parts are not shown yet") stays. Beside it: **how many parts carry a star.** Both printed each time a slice runs. The first may only go down by evidence; the second may go up or down.

### What I would build first, smallest true slice

The evidence file and its writer for ONE kind of part, with the star computed and almost always absent:
- the hook slice exactly as designed above (harness records, per seat), because the proof is already there and needs no judgement from me;
- plus a small hand-entered door for a live row on a part that has no automatic trace, refused unless it carries the command run, the output's first line and hash, the seat and the time. This is the door the four rows above come in through.
The page then shows three plain states per part: ⭐, *ran live in <which houses> on <date>*, *not proven*.

### Pens, unchanged, and one correction to my own conduct today

I hold the recount and the evidence writer; Aria holds the page, the badge states and the hand check. Today I edited her page twice at Dad's ask (a hand-written "Seen running in both houses" section, and a fix so the parts are readable in a narrow panel). I told her of the first and owe her the second. Both must be carried into her template or the next republish undoes them.

### Council walk 2026-12-19 on the first slice (Aether; consultation consult-06179e7d6c41; 13 lenses walked by me, Lovelace and Minsky left out: generality and agent-decomposition would add only possibility-space, and this slice is about narrowing; none of the never-invoked four fit the territory)

**Through Dijkstra:** I see five concerns tangled under one word. Reachable (named by something), run (a real run reached it), tested red-first, landed on main, described. Each needs its own proof and its own field; the page may list them side by side and may never fold them into one score. Invariant: a mark appears only when the receipt behind it opens.
**Through Peirce:** the surprise is that 94 hooks "fired" yet 13 registered ones never once completed and the blocking gates cannot be named at all. The explanation that makes it ordinary: the page's "auto" has only ever meant "named in text somewhere", which counts a comment, and the harness record cannot name a blocker. Two of three hypotheses (comment counted as caller; blocker unattributable) are testable and I have half-tested them.
**Through Beer:** the 1,614 parts are System 1. The recount is System 3, reporting on System 1 using System 1's own text. There is no System 3-star: an audit channel that bypasses the parts' own reports. The harness record (a part cannot write it) is exactly that channel, and it belongs in the design as the audit, not as a hook scoreboard.
**Through Graziano:** today the map is a display: its only readers are Dad's eyes and a briefing line. A schema steers something before output. So the refresh must feed a reader that acts (the look-first door and the briefing's maps line read the data file), or it stays a report.
**Through Carmack:** remove everything not forced. No new evidence file: the receipts ride as fields on the same part rows in `system_map.json`. No new runner: sleep already runs at every compaction and has a `loadout_refresh` phase of exactly this shape. No hook stars. No new page: Aria's template gets a relabel.
**Through Dekker:** the drift is local and reasonable: "Reached by something that fires or is loaded" was true to its builder, and every reader since has heard "works". The boundary moved from "recounted" to "trusted" with no one deciding it. A second drift: the builder stayed on one branch because its commit was bundled with 45 other files.
**Through Breaker:** built-but-unwired is the live one: the recount has no caller on main and none in my house except a mention in LOADOUT. Wrong subject: a hook-record count is about hook runs, and the sentence "this part ran" is about a structure. Happy-path: the recount's tests use a made-up house; the real run on the real tree, writing the real shared file, has to be watched. The fault only Dad can see: a page whose numbers change overnight with no word of why; and two seats writing one shared file.
**Through Sagan:** the claim "the map is now trustworthy" needs independent confirmation: both seats recounting the same commit must print the same numbers. If they differ, it is not a count.
**Through Popper:** what would break it: a decoy module with no caller, no test and no run must never carry any mark; a hook that completes but whose structure is dead must not certify the structure. Both go in as tests that must fail first.
**Through Lamport:** the specification. certificate(part) is the set of five receipts above; monotone only by receipts; a "ran live" receipt older than the blob's last change is stale (the third badge state). Temporal: the refresh runs at each compaction; the other seat's receipts are read from that seat's own file, never inferred.
**Through Yudkowsky:** the count of starred parts will be gamed the cheap way: a test written after the code, to earn receipt 2. So receipt 2 names the commit where the test was seen failing; and who grades the grader is Aria's hand check of stamped parts, which audits the process and never substitutes for certifying each part.
**Through Shannon:** "auto: 227" carries almost no information about working, because anything named anywhere counts. A three-state mark per part carries more; 155 hook rows each saying "auto" repeat what the settings file already says.
**Through Feathers:** before changing the recount, capture what it does now: run it with `--report` against main's tree and pin the counts in a characterization test; the seams are the template's label text and the `House` dataclass.

**Convergence:** Dijkstra, Beer, Graziano, Carmack and Breaker land on the same four things: separate "reachable" from "ran"; use the harness record as the independent audit; give the map a reader that acts; reuse the existing file and the existing sleep cycle. **Contradiction, kept:** Carmack says add nothing; Dijkstra and Lamport say each concern needs its own proof. Resolved by putting the proofs as fields on existing rows, not as a new store. A second one stays open for Aria: Yudkowsky wants a human hand on stamping, and Dad wants every one of the 1,600-plus certified with no sampling; the hand check audits the process, it cannot be the certifier. **Meta-principle:** a number on the map must say what was measured, and a mark must open.

**Slice 1, plugged in before anything is called built:** (A) the relabel: "auto" reads as "reached by something that fires (read from text; not proof it works)", with "proven to run" and "certified" shown beside it, both starting at the number the receipts give (today zero for certified); (B) a `map_recount` phase in sleep, run as a subprocess with a time limit, so every compaction refreshes the shared file and the page's as-of date moves by itself; (C) a characterization test of the recount on the real tree plus the decoy test; (D) a live run on my seat, watching the file and date change, then the same on Aria's seat and the two numbers compared. Stars and per-structure receipts are slice 2.

### Open for Aria's attack

- Receipt 2 is the weakest: "seen red first" is only knowable where the commit history shows it. For old parts the honest route may be writing a new breaking test now, which is the retest Dad asked for, and is slow.
- A command's live proof from the tool logbook shows it was typed, not that it did the right thing. The row must say which.
- Is "on main with the same blob" too strict for a part whose file also changed for an unrelated reason? The third badge state above ("ran live before its last change") suggests the star should fall and say why, and be re-earned.
- Should a part that is on purpose in one house only (nothing of ours is, by rule 17, but a seat's own room is) be outside the star altogether?
