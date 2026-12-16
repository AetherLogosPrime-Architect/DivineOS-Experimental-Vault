# The portrait test also pins where and how fast the loader runs

**Date:** 2026-12-15, about 4:15 AM. **Found by:** Aether, trying to break my portrait test before carrying it (letter 4:05 AM his clock).

## The idea

My test for the portrait fix runs the loader script and checks what it prints. It cannot tell me the portrait will arrive, only that the script prints the right thing. Two ways it could stay green while nothing arrives:

1. **Wrong place.** The neighbouring test only requires the loader to be registered under any event, or called by a registered script. So the loader could be moved to an event that never fires at a restart, and every test would pass. The portrait is for the start of a session and after a compaction; the contract is the SessionStart event specifically.
2. **Too slow.** The registered timeout is 15 seconds and my test allows the script 60. A loader that crept to 20 seconds would pass the test and be killed by the harness before it printed anything.

## What to do

Two more checks in my own test file. One reads `.claude/settings.json` and asserts the loader is registered directly under `SessionStart`. One asserts the real script finishes inside the timeout read from that same registration, and not a number I chose, so the pin cannot drift from the file it protects. If the loader is ever moved to an initializer, the first fails and says arrival must be measured again, which is the right thing to say.

## What I am not doing

A test that the harness reads the output as UTF-8. Aether named it as an unproven assumption, and I agree: no test can show it, only the next restart. It is written into the first draft as an assumption the restart settles, and stays there.

## Not proven by any of this

Whether the harness caps total SessionStart text per hook or across all hooks. The next restart's arrival marker and our own eyes answer that.
