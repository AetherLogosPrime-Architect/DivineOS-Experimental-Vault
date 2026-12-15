# The bypass command asks him first, on my seat (draft, 2026-12-15, night)

Rough draft for the command side of the ask-first bypass. Reach: reach-3cc1a796168a (nine drafts read, all disposed). Walk: walk-c45c9507e607. Aria's own draft of the whole idea (`a_bypass_asks_him_first_and_waits_for_his_yes_draft_2026-12-14.md`) is carried beside this and is the source; this note says only what is different on my seat.

## What is already on my seat when this starts

The door's own text and the hook allowlist (`scripts/hook_bypass_commands.txt`) came across cleanly and are already staged: the door now tells me to `ask-bypass` first and prints the emergency count. `core/bypass_ask.py` and `core/his_name_gate.py` are on disk with their tests (21 pass); `his_recent_turns` asks the one reader of him. What does not exist yet is the command side: `work-item ask-bypass` and the two-road `work-item bypass`, so the door's text currently points at a command that is not there.

## What I take and what I leave

Take: the `ask-bypass` command and the new `bypass` body exactly as Aria wrote them (his words from a message after the ask, or `--emergency`; nothing else). Leave: the `holds` command in her version of the file, because it reads `doorman.hold_summary`, which my doorman does not have. That is a different piece of hers, not part of this one.

Keep both checks: my required one-sentence floor on `bind` (checked first) and her ask-first rule on `bypass` do not touch each other; they sit in two different commands in the same file.

## How I will do it

By hand on the clean file, through the door, not by a patch tool that leaves conflict markers in a file the whole command line imports (that took the CLI down for a minute earlier tonight, the second time). Replace the old one-road `bypass` command with Aria's two commands; then run her `test_work_item_bypass_asks_him_first.py` and my tie tests together against the one file; then run the real commands on real stores, three roads: nothing (refused with the remedy), his words from after an ask (accepted), and the same words from before the ask (refused).

## What would make me sorry

A bypass that still works on my own say-so. So the real run of the three roads is the first thing I do after the edit, and an extra check that the old `--reason`-only call exits non-zero.
