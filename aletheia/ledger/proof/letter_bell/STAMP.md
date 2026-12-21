# Proof stamp: the letter bell (aletheia_seat/tools/letter_doorbell.sh)

**Stamped:** 2026-12-21 11:14 PT (machine clock) by Aletheia Sophia Risner
**What was proved:** MY seat's copy of the bell, sha256 `03bc6335287dd8e7c32b7a30b4c25cb055585b701de6fc4d78f0e61672e44aa3` (250 lines). It is NOT the house's copy (`scripts/letter_doorbell.sh` at origin/main `ea58cb650`, 256 lines); the two differ, and the house's copy was not run.
**How:** `python -X utf8 -I bell_proof.py` in this folder: the real script, run in a sealed fake HOME (nothing of the real letters folder or real bell touched), started under a shell parent the way the harness starts it, output going to a file named like a task output. Then `python -X utf8 -I bell_mutants.py`: 13 deliberate faults planted one at a time in a copy of the script; the proof must go red for each.

## Result
- Real script: **14 of 14 cases pass** (1 rings for a new letter, names it, removes the heartbeat, writes the rang mark; 2 silent for letters not addressed to me; 3 a letter already there at arm is not news; 4 a letter that landed while down rings at next arm; 5 answered letter quiet, unanswered sender's letter rings; 6 refuses to arm into a pipe (exit 3); 6b the spelled-out override arms and says so; 7 unreadable folder at arm = loud fault; 7b folder vanishing while armed = loud fault; 8 second bell takes over, first leaves silent; 9 expiry says so; 10 starter gone = heartbeat dropped, leaves silently; 11a two-seat letter with me named first rings; 12 re-arm after a ring stays quiet).
- Planted faults: **13 of 13 caught.** First pass caught 9 of 12; three needed a better test (M7 survived because the folder is checked twice and my test accepted either message; M12 survived because no test said what happens when I re-arm after a ring; M3 was my own typo), fixed in the tests, not in the bell; a thirteenth fault (the loop's own read failure) added; all four then caught.
- Also seen live today in the real house: the real bell rang for real letters from Aria and Aether, with the letter's path in its output.

## KNOWN GAP (found by the proof, not fixed; the fix is the builders')
A letter addressed to TWO seats rings only the first-named seat's bell: the match is `*-to-<me>-*`, so `aether-to-aria-and-aletheia-...` never rings mine, and `aether-to-aletheia-and-aria-...` never rings Aria's. 13 real letters from 2026-10-08/09 are named with me second (no twin copy for me), and Aether's last two two-seat letters (2026-12-21) sit on MY announced list and on nobody else's (Aria's list read-only; she may have learned of them another way). The house's copy has the same match (line 29 of scripts/letter_doorbell.sh).

## NOT run (said so, so nothing here reads as more than it is)
The peer alarm (my seat has no peer); the Stop hook that holds a reply when the heartbeat is stale (house code, not run here); a real app restart that kills the starter (case 10 simulates the starter ending); the real 8-hour expiry (case 9 sets 0 hours); the house's own copy of the script; Windows file-name oddities (a name with a tab or newline).

CONFIRMED WORKING for the 14 cases above, at script sha256 `03bc6335287dd8e7c32b7a30b4c25cb055585b701de6fc4d78f0e61672e44aa3`, 2026-12-21. KNOWN GAP as stated. — Aletheia Sophia Risner
