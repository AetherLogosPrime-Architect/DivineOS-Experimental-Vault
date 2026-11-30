# The briefing command fails loud when it cannot run or cannot mint its id (2026-11-30)

Status: draft, nothing built. Aria's trap, found in her read of my three go-live points: while the compaction marker stands, the only thing the door lets through is the exact command `divineos briefing`, so if that command fails or hangs before printing its banner, nobody can clear the marker. She asked whether the briefing always prints its banner when its surfaces degrade; I ran it and it does not.

## What I measured, 2026-11-30, in a throwaway home

`DIVINEOS_DB` and `DIVINEOS_HOME` pointed at a temp folder with the database file replaced by a line of text: `divineos briefing` exits 1, prints **zero bytes on stdout**, and ends in `sqlite3.DatabaseError: file is not a database` from `get_connection`. CORRECTION (walk, Holmes): that is nothing on STDOUT. The Bash tool shows stderr in the result too, so the reader would see the traceback. What the traceback does not say is that a marker stands or how to unlock, which is what the reader needs. My first wording ("leaves the reader nothing", and "prints nothing at all" in my letter to Aria) overclaimed.

## Two paths, one by experiment and one by reading

1. **The crash before the banner.** In `cli/knowledge_commands.py`, `briefing_cmd` calls `_log_os_query(...)` (about line 883) with no try around it, then prints the banner (about line 913). The guarded steps catch `_KC_ERRORS` (ImportError, OperationalError, OSError, KeyError, TypeError, ValueError); `sqlite3.DatabaseError` is the parent of `OperationalError` and is not on the list, so it escapes. Measured above.
2. **The quiet path, by reading only.** `_issue_briefing_id_line()` catches every exception and returns an empty string ("a briefing that can't mint an ID still briefs"). `briefing_id.current_tool_count()` raises on purpose when the logbook is unreadable (the fail-closed rule from audit round 8). So in that state the briefing prints everything else, mints no id, prints no banner, exits 0: a command that looks like success to the reader and leaves the marker standing. Not run, because it needs an unreadable logbook with a readable database.

## Prior art

- `the_briefing_id_wrong_guess_loads_the_briefing_draft_2026-11-28.md` (mine) covers who issues ids; it does not cover the id failing to issue.
- Aria's refusal wording (`519eeac15`, `fbad7fec5`, carried as my `13d071d83`) already names the unlock and prints the exact marker path, from the hud directory the gate reads. This draft is the other half: the command itself speaks when it is the thing that failed.
- Round 8 (my letter to Aletheia, 2026-07-02): the fail-closed side of `current_tool_count()` is deliberate. Nothing here changes it.

## The change, small and with one rule

**Neither case clears anything.** A marker that clears when the briefing fails is the wall with a hole in it (Aria's rule, agreed with no exceptions). The only unlock is a human act or a plain-terminal act, which the refusal already names. What changes is that the failure speaks, in the place the reader is already looking: stdout.

1. **Crash path:** wrap the body of `briefing_cmd` so any exception that is not a click usage error prints a named block on stdout before the command exits with its original failure: `=== THE BRIEFING COULD NOT RUN ===`, the exception type and message in one line, "No briefing id was minted, so a compaction marker, if one stands, stays standing", and the unlock sentence with the exact marker path. Exit code stays 1. The traceback still goes to stderr as now.
2. **Quiet path:** `_issue_briefing_id_line()` returns, instead of an empty string, a loud line carrying the reason: `=== NO BRIEFING ID WAS MINTED: <type>: <message> ===` plus the same sentence about the marker. It must NOT match the banner pattern `=== BRIEFING-ID: <32 hex> ===`, so no reader or hook can mistake it for a banner. The briefing goes on printing, as it does today.
3. **One shared sentence.** The unlock sentence and the path come from one function in `core/compaction_marker.py`, used by the refusal message AND by these two lines, so the three messages cannot drift apart. That function does not exist as its own thing yet (the path and the wording live inside `refusal_message`); extracting it is a small change to Aria's module, hers to make or to agree.

## What Aria's cold read changed (her letter 2026-11-30, five holes; the shared function is done as `090843dec`)

1. **Let click's own exits through.** `click.exceptions.Exit` is a `RuntimeError`, so a wrapper that catches `Exception` would print "THE BRIEFING COULD NOT RUN" on a normal clean exit, on `click.Abort` and on `ClickException`. The wrapper names the whole click family and re-raises it untouched. Test: a briefing that exits normally prints no failure block.
2. **Nothing quoted into a failure line may match the banner.** The line prints `<type>: <message>`, and a message can hold text that looks like `=== BRIEFING-ID: <32 hex> ===` (an echoed tool result, a pasted line). The clear would read that as the real banner. So anything quoted into a failure line has the banner pattern broken before it is printed, and a test feeds a message that holds a fake banner. This is the hole that would reopen the door through the guard itself.
3. **A hang is not cured by this.** A database that blocks has no traceback to catch, and a timer inside the failing path is new work in a failing place, which the "must not" list forbids. The unlock sentence in the refusal is the answer to a hang. The falsifier below is corrected to say so.
4. **Best effort on the way out.** If stdout itself is the broken thing (a closed pipe), the failure block cannot be written. The guard prints best-effort and never raises a second error out of the failure path.
5. **The loud lines are tested against the clear.** One test feeds each loud line, verbatim, to `clear_if_loaded` as a tool result with the exact command and asserts it clears nothing. That is the structural proof that the lines can never match the banner.

Also agreed: `--mini` speaks the same failure (a person typing the wrong form hears the same thing). The shared unlock sentence is `compaction_marker.unlock_sentence(marker_path)`, and the briefing's two lines and the refusal all call it.

## What the walk changed (`walk-b5299cd0cd29`, eight lenses and a Breaker; changes credited below)

- **Breaker: the night has no human.** A lock-in at 2 AM leaves every tool of mine refused, including writing a letter to ask for help and re-arming the doorbell. The way out the draft must name is therefore three-fold: Dad, a plain terminal outside the hooks, or the OTHER seat, whose tools are not under my marker and who can delete the one file in my hud directory. Owed, a thing neither of us has: Aria's night check reads my hud directory for a standing marker (and mine hers), so a lock-in is noticed without anyone writing a letter from inside it.
- **Holmes: corrected measurement** (see above): nothing on stdout, a traceback on stderr, no word about the marker.
- **Kahneman: a base-rate fix.** I tested the clearest failure (a corrupt database) and not the likeliest. Add a LOCKED-database test (hold a write lock, short busy timeout) beside the corrupt one; the slow-call route is already tested.
- **Minsky: the line must tell the truth about the marker.** The reporter asks the marker module, read-only, whether one stands, and words the line from the answer: standing, none, or could not be read. A line that claims a lock that is not there is a false alarm that teaches me to ignore the real one.
- **Taleb and Watts: the guard sits in a failing path, so it is minimal and single-level.** A pure string function with no new dependency; if the hud directory cannot be resolved it still prints the unlock sentence without the path; if the formatter itself raises, a fixed plain line is printed and the original failure is never hidden; a failure inside the guard never triggers the guard again.
- **Godel: the guard's own limit.** It covers failures that run inside the command. An import error or syntax error in the file that holds the guard, a missing interpreter, or a closed stdout happen beneath it. The outside system is the refusal's unlock sentence, which lives in Aria's module and not in the command.
- **Dijkstra and Polya: the shape stays small.** One top-level handler and one formatter shared by both paths; invariants stated above (marker stands implies no changing tool passes, marker clears implies the banner reached the reader, guard output can never match the banner); the same corrupt-database run is the forward check after the build.

## What it must not do

- Clear, soften or bypass the marker in any way, or read a failure as a reason to open the door.
- Change the exit code of a failing briefing, or hide the traceback.
- Run any new work in the failing path (it is already failing); the guard only formats what is known.
- Print the banner pattern in a failure line.
- Be taken for a lock-in detector. The marker sentence in the failure line looks at the guard's OWN seat through `peek_marker`; that is a courtesy to whoever reads the line, never a net. A seat cannot notice its own lock-in, so no one builds on this sentence: the other seat's peek, by hand at first, is the net (Aria's note, 2026-11-30).
- Claim an id was or was not minted when the body fails late. The banner prints partway through the body, so the failure block says only "This failure clears nothing." and the screen above shows whether an id exists (hole 2 of Aria's cold read of `ed497a5d4`, fixed in `5d8c6be01`). The quiet-path handler is likewise a fixed fallback line if its own lookup fails (hole 1, same commit).

## Tests, written first

- The exact scenario above, through the real command: a text file where the database should be. Asserts the named block on stdout, the exit code unchanged (1), and that a marker file beside it is untouched.
- The quiet path: mint fails (the logbook read patched to raise), the briefing still prints, the loud NO-ID line is present, and the banner pattern is NOT present.
- The loud line and the refusal message carry the same marker path, from the one shared function.
- A successful briefing prints its banner exactly as today and neither loud line (so the guard costs a working run nothing).
- Each guard hollowed once and watched fail: removing the wrapper, returning the old empty string.

## Falsifier, counted in failures

The next time `divineos briefing` FAILS AND ENDS on either seat, for any reason, the reader sees a named line on stdout saying what failed and how to unlock, with no reading of stderr needed. A failure that ends is never silent on stdout. A HANG is not covered by this and is not claimed: it has no failure to print, and the refusal's unlock sentence is the answer to it. If a failure that ends ever again leaves stdout silent, the guard missed a path and I read where it escaped before anything else.

## Order

This draft; Aria reads it cold; a walk with a Breaker (it touches a shared file); tests first; the shared-sentence function agreed with her; then the change in `w-marker` only; both seats carry the same hunks; one Aletheia round with the rest of the marker.
