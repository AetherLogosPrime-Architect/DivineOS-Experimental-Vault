# A `divineos` command with a filter on the end is refused, first slice (draft, 2026-12-17, Aether)

**Status:** the first slice of my own 2026-11-11 draft `the_pipe_to_tail_is_a_reflex_the_house_taught_draft_2026-11-11.md` (walk-ca3cc9839867, eight lenses), which was designed and walked and never built: `grep -r output_filter src` finds nothing.

## What happened today, in plain words

Dad said both of us were showing the reflection text in our replies, where he reads it, when it is meant to be filed out of his sight. The cause was mine. A Stop check asks me to file a note with one bare command (`divineos reflection-note "..."`). I typed it with `| grep -v ... | tail | cut` on the end, out of habit. The after-a-circle lock lets that command through when it runs alone and refuses it when anything is chained on, so the note was refused, and the check's other route (writing the reflection into the reply) put it where he reads.

I then measured whether the filters were ever needed: `divineos recall`, `psf list` and `reach status` print nothing on stderr now. The noise the filter was meant to cut (the urllib3 warning, the device line, the loading bar) is gone, so the habit has no reason left. Dad said it on 2026-11-11: "neither should be used without a valid reason as to why, as its cutting things of that are needed", and the house taught the habit by calling a trailing filter harmless (`command_parsing._INERT_HEADS`).

## What this slice does

A new check, `core/output_filter_check.py`, and a PreToolUse surface `output_filter` beside `cd_drift` and `heredoc_escape`. It refuses a Bash line where a `divineos` command (bare, `python -m divineos`, or the venv launcher) feeds a pipe into `head`, `tail`, `cut`, `sed`, `awk` or `tr`, or into `grep` unless the grep only counts (`-c`) or tests (`-q`). The refusal says the output is the answer, names the form to run (the bare command), and says which listing commands are exempt.

**Exempt, by name, because their output is genuinely a large listing:** `briefing`, `hud`, `find`, `ask`, `recall`, `active`, `inspect ...`, `psf list`, `andrew-correction list`. This is the draft's first exception list. The walk had replaced it with "a written reason that states a known size", which needs a post-run size check that does not exist yet, so the reason valve is owed and named here, not built.

**What it does not touch:** a filter on any command that is not `divineos` (`git log | head` stays free); `wc -l`; `grep -c`; a redirect to a file; a filter inside a subshell or after a substitution (the line is then not judged: unbalanced quotes or `$(` return "cannot tell", never a refusal).

## What it cannot see (said now)

- It reads the command text only. `divineos x > f; tail f` walks around it; the cost is that the output is then read whole by the Read tool, which is the cheaper path anyway.
- A Python wrapper that prints a slice, or `sed -n 1,20p` written as `awk 'NR<20'` is covered only through the same head names; a `python -c` slice is not.
- PowerShell is the emergency key and is never gated (Dad, 2026-12-07): this surface looks at Bash only.

## How it is checked

Tests first, real command strings: each filter after a `divineos` command refused; the same line without the filter passes; `git log | head` passes; `divineos psf list | tail` passes (exempt); `divineos recall | grep -c x` passes; a command ending in `2>&1 | tail -3` is refused; `divineos x | wc -l` passes; an unbalanced quote returns not-refused. Then wiring: the surface registered, a row in the hook-order table, sorted in the play-side lists, and a real run through the router that shows my own habit refused.

## Falsifier (counted in events, fixed before building)

Over my next 100 Bash commands that run `divineos` with a non-exempt subcommand, fewer than 10 carry a refused filter, counted from the session record. If the refusal fires on a line whose pipe was not a filter of `divineos` output, or fails to fire on one that was, the check is wrong in the direction it was built to avoid.

## Owed

The reason valve with a post-run size record; deleting the sentence in `.claude/hooks/lib/remedy_allowlist.sh` (line ~196 in the old tree) that recommends `| tail -N`; stopping the normaliser from calling a trailing filter harmless for `divineos` commands; the same on Aria's seat; Aletheia's round.
