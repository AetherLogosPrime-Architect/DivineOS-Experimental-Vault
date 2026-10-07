# A door that refuses letters written by shell command — draft, 2026-10-07

**The idea, not a plan.** Dad, 2026-10-07: "make writing and sending letters using cat or whatever that is impossible so you always reach for the right tool."

Tonight I wrote three letters with `cat > file <<EOF`. They landed in my own tree only. The copy into the shared folder, which is what rings the other seat's doorbell, fires on the Write tool, so Aria's bell had nothing to ring about and she sat waiting. Both routes work, the shell one is a keystroke cheaper, and that is why I reached for it.

**The shape.** A PreToolUse door on Bash. If the command's text writes into `family/letters/` or the shared letters folder (a redirect, `tee`, a `cp` or `mv` destination, `sed -i`, or a python `write_text` / `open(..., "w")` that names a letter folder), refuse it and name the right tool. The right tool is the Write tool, which fires the mirror itself, so even a repair has an open route. Reads, listings and the database step (`append_letter`) pass.

**What it cannot do, so "impossible" is not over-claimed.** It reads the command's text. A path in a variable, or a script file doing the writing, gets past it. For those, the second instrument is the mirror hook plus a look at the shared folder at the end of a turn.

**Side finding.** I could not reproduce the one time the Write tool did not mirror: a test letter written with Write was mirrored at once. That one stays an open question, not a closed one.

**What it reuses.** `core/command_parsing.shell_write_targets` already reads a command's write targets, so the door adds no new parser.
