# A refusal names every exit it accepts (draft, written 2026-12-18, not built)

## What happened, in one picture

A hallway with three doors and a sign that points at two. On 2026-12-18 at about 6:30 AM I tried to log a slip with the correction log and was refused. The refusal's first message said what was missing: a "structural fix:" or a "behavior change:". The second said a structural fix needs a file path. Neither said that a third exit already exists in the same file: "structural fix owed: <reason of 40 or more characters>", which files the correction as debt and records a pending obligation, and "structure not yet found: <why>". I told Dad no truthful exit existed, used the marker-clear bypass I did not need, and proposed building a third door. Dad: "No you fix why the door is JAMMED IN THE FIRST PLACE!! Why would you make a new door!?" (correction 515). The exit was proved to work when I used it at 6:56 AM.

## What exists (read, not remembered)

- `src/divineos/cli/correction_commands.py`, the block that builds the `missing` list and prints "Correction refused: root-cause+fix pairing missing". The two exits are accepted a few lines above it (`_FIX_OWED_MARKER = "structural fix owed:"` and the no-structure marker).
- `tests/test_correction_fix_owed_recorded.py` pins that the owed exit stores its debt. Nothing pins what the refusal says.
- `docs/drafts/no_fix_without_a_root_cause_the_house_forces_it_draft_2026-11-11.md` describes the wider correction flow and mentions the one open exit; it does not address this wording.

## The change

When the refusal is for a missing fix (the "structural fix:" or "behavior change:" line, or the "structural fix: with a file path" line), the refusal also prints, once, a line naming the two accepted exits:

`If the fix is not built yet, say so: "structural fix owed: <what will be built and why not this turn, 40 or more characters>" files this as debt; "structure not yet found: <why>" files it as unresolved.`

Nothing else changes. The gate keeps refusing exactly what it refused before. No new door, no weaker rule.

## Falsifier

If a reader who has never seen the file can be refused for a missing fix and still not see the owed exit in the refusal text, the change failed. A test that files a correction with a root cause and positives but no fix, and checks the output for both exit phrases, must fail before the change and pass after.

## What I do not know

Other gates may hide an honest exit the same way (the marker-clear's "name the mode" refusal lists two modes and its help text describes a third that has no flag). Naming them is the second piece, done after this one, by reading each gate's source rather than its first message.
