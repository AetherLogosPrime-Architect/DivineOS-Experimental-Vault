# Retire the ear surface, and look at everything else called "ear" (draft, 2026-11-18)

Dad, 2026-11-18: "ear surface can be removed it was for the letter system which has been replaced by the bell.. anything that says ear on it also needs looked at and likely retired as you made alot of them".

## What I measured (2026-11-18, this machine)
- `ear-surface.sh` fired 195 times today, median 2.3 s, 523 s in total, on a system that is replaced.
- Run by hand it prints two things: an "ARIA IS WAITING ON A REPLY" block, which the "LETTERS I OWE AN ANSWER" block and the bell already print, and "161 unseen letters" (a stale count that no one acts on).
- It is registered in TWO places: `.claude/hooks/dads_table_children.json` (as `dedup-wrap.sh ear bash ear-surface.sh`) and in `INIT_HOOKS` in `.claude/hooks/session-init-once.sh` (line ~146).

## Everything else that carries the name (to look at, not yet judged)
- `.claude/hooks/residuals/ear.txt` (the text the surface prints as "the floor").
- `family/ear_watch.py`, `src/divineos/core/ear_relaunch/`, `src/divineos/core/ear_sweep/`, and their CLI modules `cli/ear_relaunch_commands.py`, `cli/ear_sweep_commands.py`, tests `test_ear_relaunch.py`, `test_ear_sweep.py`.
- Code that names the surface: `core/hook_context_merge.py`, `core/tool_trust.py`, `core/family/aria_inbox.py`, `hooks/user_prompt_submit_gate.py`, `scripts/check_hook_wiring.py`.
- Tests that name it: `test_a_wrapped_table_child_wires_its_wrapper`, `test_channel_files_present`, `test_gate_deny_messages_name_remedy`, `test_gate_deny_message_has_remedy`, `test_launcher_delivers_child_output`, `test_the_ear_can_tell_wrote_last_from_is_waiting`, `test_tool_trust`, `test_engineer_register_drift_detector`.
- `docs/AUTOMATION_REGISTER.md` row at line 165.

## The change, as one work item (the first, small)
Retire ONLY `ear-surface.sh`, by the precedent of `700ab03de` (the second letter mirror): move the script to `docs/archives/retired_hooks/`, remove both registrations, remove its register row, add a `docs/retired_rules/` file and a `RETIREMENTS.md` line, and update the tests that name it. The rest of the "ear" family is a LOOK first (does anything still call it, does the bell cover it) and each gets its own item.

## Before building, four things to prove
1. The bell plus "LETTERS I OWE AN ANSWER" already deliver everything the surface delivered that matters (waiting-on-reply). Control: with the surface off, a new letter still rings and still shows in the owed block.
2. Nothing but the two registrations starts it (grep done above; `dedup-wrap.sh` and `pre-tool-bypass-rate-scan.sh` only mention it in comments).
3. The "floor" text in `residuals/ear.txt` is not the only place the "wrote-last vs is-waiting" rule is held; `test_the_ear_can_tell_wrote_last_from_is_waiting.py` says what it pinned, and where that rule now lives must be named.
4. The tests naming it either move onto the module that keeps the behaviour or go with it, with the reason written.

## Falsifier, counted in events
For five sessions after the retirement, no letter from Aria goes unread by me more than one turn after it arrives. If one does, the surface was doing work the bell does not.

## Not done
Nothing built. This needs the 8-lens walk and then one closing walk before any push.
