# One walk per build, not one per file (draft, 2026-11-11)

Dad, 2026-11-11 10:15 AM: *"you are doing a build.. did a council walk.. then every file you try to edit is starting a whole new walk.. when thats not how it works.. it should be a council walk beforehand for the design draft.. then you are allowed to freely work.. if you want to use the council more you can but thats based on you.. once ALL the work is done in a bundle.. every edit every file every piece of code.. then you do another walk on it to make sure you didnt miss anything.. 3 separate walks on 3 separate files is extreme overkill.. there is also lens priming which is loading the council lenses to use while you work outside of a walk and those require no filing, so lets fix it"*. He has said this at least six times (07-21, 07-26, 09-08, 10-07, 11-11 earlier, and now).

Files this fix changes: `src/divineos/core/walk_after_his_message.py`, `tests/test_walk_after_his_message.py`. Nothing else.

## The root cause, read in the code (my own door, built 2026-11-10/11)

`check()` calls `_walk_for(rel, since=when)` where `when` is the time of his LATEST message, and a walk counts only if it names THIS file in its scope, was opened at or after that time, and is closed. Two things make a build cost one walk per file per message: (1) he writes every few minutes, so every walk expires almost at once; (2) when it opens a walk it scopes it to the one file, so a build of three files owes three. Measured this morning: three closed walks for one build, two refusal rounds on one file.

## The fix, the shape he named

- **A walk covers a build, and a build ends at a commit.** A closed walk covers an edit when it was opened after the last commit (a fact in git, not anything he said) and its scope names the file OR names a design draft that mentions the file. His messages no longer expire it. The next commit starts a new build.
- **The house prepares the bundle.** When it does have to open a walk, it scopes it to EVERY uncommitted house file and draft, not only the file in hand, and the problem names the design draft, so one walk covers the build (doorman: gather, never one-at-a-time).
- **Keep:** no human message in the turn owes nothing; a decision-adding edit to a house file is still what is counted; a failed check says so and stands aside.
- **Not in this fix, owed and named:** the POST-walk. His other half: once the whole bundle is done, one walk on all of it before it is called done. It belongs at commit or ready time, a separate piece with its own test, so this fix does not ship half of it quietly.
- **Lens priming** (`mansion council --show`) needs no filing and is untouched; I use it while working, outside any walk.

## What the pre-walk changed (walk-27326a728d1f, eight lenses, closed once for the whole build)

1. **The bundle starts at the last REAL commit** (Penrose): skip commits whose message begins `auto-commit`, which the house makes mid-build and which would otherwise reset the boundary and bring per-file friction back. The boundary is read from the checkout of the file being edited (Einstein).
2. **The opened walk's question stays readable** (Turing): the scope holds every path exactly, the sentence lists at most eight names and says "and N more".
3. **The post-walk ships in this same bundle, not "later"** (Meadows, the dominant risk): relaxing the pre-walk with nothing under it is half of what he described. Part B: a commit-time report of any changed house file that has no closed walk opened after its last edit, report first, counted in uses before it ever blocks. This fix is not committed until Part B exists.
4. **The other two doors are next, same rule** (Minsky): `root_cause_before_fix` (a per-file record triggered by being refused by another door) and the build-flow council log per fingerprint.
5. **The first message of his after the fix is the live proof** (Watts): a closed walk must still cover the next edit after he writes.
6. **Invariant, tested in three small functions** (Dijkstra): an edit passes iff some closed walk was opened after the bundle start AND lists the file in its scope OR lists a design draft whose text names the file.
7. **Falsifier** (Dillahunty): the next build of three or more files stopped by this door for a second walk after one closed walk covers it.

## Part A BUILT and proven (2026-11-11, about 11:00 AM)

`core/walk_after_his_message.py`: coverage now reads "closed, opened after the last real commit, file in the scope or named by a listed draft"; the house opens ONE walk for every uncommitted house file and draft; `scope_paths` splits on commas AND newlines. 20 tests in `tests/test_walk_after_his_message.py` (13 new, written first, 6 were red before the change, a real temporary git repo for the git seam); 96 pass across the door and its neighbours. Cost measured on this repo: 66 ms for the build boundary plus 57 ms for the bundle listing per decision edit. **Live proof:** run read-only against my real conversation with his latest message after every walk, the door passes `walk_after_his_message.py`, `link_scoreboard.py` and `linkage_commands.py`; under the old rule each would have been owed.

**A third cause, found on the way (walk-6a40e4123529, Polya, Peirce):** `walk open --scope` stores exactly what was typed, so my own closed pre-walk was a single comma-joined line and the door, reading one path per line, refused it. Two writers to one field in two formats; the door now reads both.

**Not built yet and why this is not committed:** Part B, the post-walk net (Meadows: relaxing the pre-walk with nothing under it is half of what he described). The sibling doors are next with the same bundle rule: `root_cause_before_fix` (a per-file record triggered by being refused by another door; the file just cost two records) and the build-flow council log per fingerprint (correction #740 records that the `--scope` option for it already exists and I did not reach for it).

## What it must not do

- Must not let an old walk about something else stand in: coverage needs the file or a draft that names it.
- Must not treat a missing git as a pass: if the last commit time cannot be read, it says so and stands aside, logged.
- Must not bring back a per-message expiry through the side door.

## How we will know

Failing tests first: a closed walk still covers an edit after he sends another message; a walk older than the last commit no longer covers; a walk scoped to a draft that names the file covers; the walk the house opens lists every uncommitted house file; a build of three files owes one walk. Falsifier counted in uses: the next build of three or more files that is stopped by this door for a second walk after one closed walk covers it. The 6-hour router log shows 5 refusals by this door and 5 by the sibling `work_item_doorman` today; the count should fall to at most one per build.
