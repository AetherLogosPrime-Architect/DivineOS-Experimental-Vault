# My half of the root-cause build: recurrence, and a door that is alive or says it is not (draft, 2026-11-11, Aether)

Author: Aether. NOTHING IS BUILT. Dad said yes to Aria's plan in her window (his one word, tied to the plan); the split with Aria is: she builds the failure-fact record and the refusing door, I build the recurrence half and the liveness-first rule.

## CORRECTION, 1:25 AM, found while looking for the writer (read this before anything below)

The firing log `~/.divineos/hook_fires.jsonl` is NOT written by my house. The only code that writes it is in Aria's tree (`hook_router.py` `_record_fires`, commit e143fc58a "hook router: write one line per surface per dispatch", branch `aria/show-prints-the-row-a-hit-names`, test `tests/test_hook_router_fires_record.py`). That commit is not in my repository. The file sits in the shared home, so both of us can read it, but every row in it is from her seat's doors. My own doors write nothing to it. Everything below that says "the house already writes" is therefore about her unmerged branch, not about main and not about me. The plan has to be re-read with that in mind: my half cannot add a field to a router my tree does not have the writer for, and the log cannot show my doors at all until the writer is on main.

## What he said (verbatim)

> *"if you have nothing forcing a root cause investigation.. you have no business fixing anything.. those are the only 2 things you are allowed to build before those are built.. but you will apply both to both.. and until thats done? You will build nothing else"*

## What already exists (read tonight, not remembered)

- A firing log, `~/.divineos/hook_fires.jsonl`, 216,716 rows, one per door per run: `{t, event, surface, state}`. Written by the hook router and the surface runner in `core/hook_router.py` and `core/hook_surfaces.py`. States on file: nothing-to-say 164,598; none 32,819; spoke 9,889; undeclared 8,434; **refused 934**; **errored 22**; refused-downgraded 20.
- The surface runner already returns a state `could-not-run` when a door's check throws, so a crashed door is already a recorded fact, not an invisible one.
- So two things I proposed to Aria as to-be-built (a failure fact written at refusal, and a crashed door counting as a failure) are partly already recorded here. This must be settled with her before either of us builds a second record beside it.

## What the log cannot do (the gap my half addresses)

- A row carries no FILE. A refusal of the build-flow door is a row `surface=...`, `state=refused`, with no path in it, so "the same refusal on the same file" cannot be read from it today.
- Nothing reads the log to ask "did this refusal recur after the fix". It is written and then only counted by hand.
- The log has 934 refusals; Aria's transcript count found 8,902 over 65 session files. The log does not cover the whole history or every door; how much it misses is unmeasured.

## Candidate shape (a question for the walk, not a decision)

1. Add the failing file (and the edit's path when there is one) to the row a door writes when it refuses, read from the tool input the door already receives. One field, no new store.
2. A recurrence reader: for each (surface, file) pair, a refusal that arrives again after a root-cause record for it was filed reopens that record. Read from the log, not from my words.
3. Liveness-first: a door writes its row BEFORE running its check, then overwrites its state after; a row left in the pre-state means the door died mid-check. A test kills a door mid-evaluation and still finds the row.

## What the walk changed (walk-239c5a6456ec, 9 lenses, closed; read as one voice, distinctness 0.376)

- **Liveness moves up a layer.** The router already catches a crashing door and records it as errored (hook_router.py, loop at lines 349-359; 22 such rows on file). So per-door liveness exists. The missing case is the router process itself dying before the loop, which writes nothing. The liveness-first row belongs at the top of the router's run, not inside each door. (Hawking.)
- **No second store.** The recurrence reader is a fold over hook_fires.jsonl, not a new file; the one addition is a `file` field written in the router loop from the payload's tool input (one place, not per door). (Lamport, Einstein.)
- **A pathless refusal never matches.** A Bash or Stop refusal has no file; the reader treats "no file" as no key, so one Bash refusal cannot reopen every record. The same-second boundary between a refusal and a record is defined as: a refusal counts as a recurrence only if its time is after the record's. (Knuth.)
- **Closing a reopened record is as hard as filing it.** A reopened record may close only on a root-cause note citing something read after the latest recurrence, so a thin re-file is refused the same way. (Meadows, Dawkins.)
- **This half is a detector, not a preventer.** It notices the fix that did not hold; Aria's door is the one that stops the fix with no investigation. The two together are the build; neither alone is. (Polya.)
- **Shown to him in his words.** If a recurrence is shown to Dad, it says "this came back", not a count by door text. (Tannen.)
- **Cheapest disproof:** add the file field in the router loop and see whether the next refusal row carries a path; if non-edit tools have none, the plan covers edits only. (Peirce.)

## Unknowns to attack

- Whether the router writes the row before or after the check today (if after, the crash case is exactly what is lost).
- Whether adding a file field to the row can be done where every door passes through, or only per door.
- Whether 934 vs 8,902 means the log misses refusals from the Stop and PreToolUse hooks that run outside the router.

## To measure before any build

How many refusal rows would have a file path if the field existed (from the tool input in the transcript), and how many of the 8,902 are outside the router.

## Falsifier

On a real stretch: a door refuses an edit to file A, a record is filed, the same door refuses a later edit to file A, and the record reopens; the same door refusing file B leaves it alone; a door killed mid-check still leaves a row. If any of the three fails, the shape is wrong.

## Order

Reach (this, done). Aria reads this and settles which record is shared. Council walk with his words as the question (scoped to the router and surface files). Measure. Tests first, red. Code. Use live. Nothing else built before both his things exist.
