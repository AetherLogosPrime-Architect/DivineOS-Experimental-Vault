# The goal gate knows every form of the goal command (draft, 2026-12-07)

Prior art searched for before writing: `divineos reach` (reach-a1730dd6fc09) surfaced only the `goal` command; `docs/drafts/a_goal_in_use_does_not_expire_draft_2026-10-01.md` is about a goal lapsing at two hours, a different fault in the same gate. Nothing says the pattern is too narrow.

## What is wrong, measured

The session-goal gate in `src/divineos/hooks/pre_tool_use_gate.py` steps aside for a command that would clear it, using `_ENGAGEMENT_CLEARING_RE`, which matches `divineos goal ...` at the start of a pipeline segment. I ran the real function on seven shapes (2026-12-07, about 8:40 AM):

- `divineos goal add "x"`: accepted.
- `cd <repo> && divineos goal add "x"`: accepted.
- `divineos goal add "x" | tail -3`: accepted.
- `.venv/Scripts/python.exe -m divineos goal add "x"`: **refused.**
- `python -m divineos goal add "x"`: **refused.**
- the same venv form with `cd` and a pipe: **refused.**
- `echo divineos goal add` (a control that must stay refused): refused.

So the cause I filed twenty-three times (the structural-fix note: "chained with cd and a pipe") was wrong. The `cd` and the pipe are fine. The refused shape is `python -m divineos goal`, which is the shape I reach for because a different gate tells me to use the repo's own python. The gate's message already says the bare form; I did not type the bare form because the venv habit is stronger. The counter at twenty-three is also partly inflated: each reflection note I filed re-filed the same line.

## What it does

Teach the matcher that `python -m divineos <consult command>`, with or without a path to the python and with or without `.exe`, is the same command as `divineos <consult command>`. Both forms become right (truth #11, remedy b), so there is no wrong shape left to type.

## What it must not do

Open the gate to any other command. A segment that only mentions the words (an `echo`, a quoted string) stays refused, and so does `python -m somethingelse goal`. Nothing else in the gate changes, and the message text stays as it is.

## Falsifier

After the change, the three refused shapes above are accepted, the control and any other module name stay refused, and the existing coalescing tests still pass. If the venv shape is still refused after the change, the fix is incomplete.

## Not done

Nothing built. Walk and tests first. The pending structural-fix row (psf-169c79f3) should be closed with the commit, with a note that its diagnosis was wrong.
