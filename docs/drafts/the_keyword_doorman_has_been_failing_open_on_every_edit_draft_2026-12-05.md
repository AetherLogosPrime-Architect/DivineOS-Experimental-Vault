# The keyword doorman has been failing open on every Edit (Aria, 2026-12-05)

Status: DRAFT, private, nothing pushed. The idea, not a plan. Searched first: `the_keyword_judges_inventory_first_pass_draft_2026-11-19.md` is the inventory of keyword judges; the doorman itself (`.claude/hooks/keyword-enforcement-doorman.sh`) is the guard that was built to stop exactly what I did this morning.

## What happened, counted
At about 4 AM I added two alternatives to the negation list in `core/landed_claim.py`, a file the registry classifies as a keyword-enforcement gate. The doorman, whose whole job is to block that edit, said nothing. Dad asked at 8:15 AM what let me think that was an option, and the honest first answer was that nothing stopped me.

I built the probe: the same Edit payload piped to the hook under Git Bash. Exit 0, and the Python inside printed `NameError: name 'baseline_read' is not defined` at line 159. The control: a file that is surely registered (`correction_shape.py`) with a regex added, the same crash and the same exit 0. Two controls that should stay silent (same file with no regex added; an unregistered file) stayed silent. So the instrument can tell a crash from a pass, and the crash is real.

## Cause
`baseline_read = True` is set only inside the `if tool_name == 'Write':` branch. An Edit that adds a regex pattern reaches the refusal message, which reads `baseline_read`, and raises. The hook's own contract is fail-open on error, so a crash is read as "nothing to block". The line that reads it was added 2026-08-25 (the comparison-had-no-left-hand-side caveat); every Edit that adds a regex has been allowed through since, and nothing noticed because there was no test of the hook at all (the only test that mentions it is about a different gate's stderr redirect).

## What I am changing
Define `baseline_read = True` before the two branches, so the Edit path has it too. Tests first: through Git Bash (resolved the way the house's `tests/_bash_resolver.py` does, because bare `bash` is the WSL stub), an Edit that adds a regex to a registered file must be REFUSED (exit 2), and the controls must stay as they are: no regex added passes, an unregistered file passes, a Write path is unchanged.

## What this does not fix
Fail-open is still the contract on any other error, which is how this stayed hidden. A doorman that fails open is only as good as the proof that it fires, and the proof was never written. The tests are that proof.
