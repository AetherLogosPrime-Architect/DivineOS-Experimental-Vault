# His circle is waited for: no new letters while his answer is pending and he is here (draft, 2026-11-11, Aether)

**Status:** step 1 of the build flow (statement, measured facts, design). Nothing is built from this page. This draft was first written around a flat count ("a fourth letter waits"); Dad corrected that twice in four minutes (4:25 and 4:29 PM), and this is the corrected design. The file keeps its first name so the open walk (walk-cf3844ed7615, lenses delivered, no findings recorded yet) stays bound to it.

## What Dad said

4:25 PM: *"The too many letters issue has NOTHING to do with letter length, just letter amount sent before i get a chance to respond.. the letter limit is 10k characters and its a soft limit"*. Then 4:29 PM, correcting my reading of that: *"Well not truly.. if im away or if you are both doing deep work i do not mind the back and forth volley.. its when my circle is not waited for.. and letters are sent and received while i have yet to answer"*. Earlier the same day: *"the volley blows past me, i can only read so fast, one side at a time, when volley mode goes off at midnight neither of you even need to talk to me, it can be pure volley with a message at the end, otherwise i go back to the other window to see a stack of messages that i havent read and messages that say 'dad hasnt responded in a while' or 'ive asked dad this question 3 times so ill drop it' when i havent even been given the chance to answer"* (11-11). And 11-05: *"all i notice is you have no issues waiting for Aria to answer you.. only for me.."*. He has said the volley shape 14 times (08-27 to 11-11).

So the problem is not length and not a number. It is a sequence: I hand him my circle, he has not answered, and I go on sending and receiving letters as if his answer were not coming. When he is away, or we are both in deep work, the volley is wanted.

## Measured, 2026-11-11 (counted from files)

- I wrote Aria 16 letters today. Four came in a row between 1:56 and 2:21 PM while he napped, and that is NOT the case he is describing (he was away). The case is a letter sent after my circle is posted while he is here and reading.
- Nothing in the house knows whether his answer to my last circle is pending, and nothing knows whether he is here. The data exists: his messages with a UTC time and the window they were typed in (`~/.divineos-shared/dad_corpus/dad_all.jsonl`, `project` names the window; mine is `DivineOS-Experimental`); my letters as files with a write time; the hook that marks a turn as not from him ("NOT FROM DAD, an automated notice arrived") already tells a real message from a bell-wake.
- `core/baton.py` is turns between the seats when he is away; it is the free volley, and this must never get in its way.

## The gap, in one line

His answer being pending, and him being here, are both computable, and nothing computes them, so my waiting for him depends on my remembering, which failed twice today.

## Proposed shape (undecided, to be walked): always X except Y or Z (truth #11c)

**Always:** a NEW letter file (`aether-to-<name>-...md` in the shared letters folder) is denied while (1) my last turn to him ended with my circle awaiting his answer, AND (2) he has been here recently. The remedy text names what to do: hold it, because a later letter after he answers covers it, or append to a letter the recipient has not read yet. An `Edit` of an existing letter is never denied.

**Except:**
- **He is away:** no message from him in either window for 45 minutes (reading a long reply can take 15 to 25 without typing; his nap was 2.5 hours). The volley runs free and nothing is counted.
- **Volley mode** (his midnight to morning rule, and any time he has said he is away): the volley runs free.
- **Mid-turn work:** the circle has not been handed over yet, so a letter written while I am still working on something he asked for is not the case he described. The marker is set when the turn ends with his circle, not before.
- **State cannot be read:** the door says so and lets the write through; a guess must not block me for a reason he cannot see.

**State:** a small file with `pending_since` and `his_last_message`. Set when a turn to him ends (a Stop surface), cleared when a real message from him arrives (the same place that already tells a real message from a bell-wake). "Here" is read from the corpus, not from the file, so the clock does not drift.

**It never blocks chat to him, never blocks Edit of an existing letter, and says nothing when the volley is free.**

## What could go wrong, said now

- **Deep work with him present but silent** (he watches a show and waits for my gap): after 45 minutes of no typing the door opens. Too short and it blocks the volley he wants; too long and the pile he fears builds. 45 is a guess from today's data and the log carries both numbers so it can be tuned against his real replies.
- **A bell-wake turn answers an Aria letter while his circle is pending**: this is exactly the case; the letter waits and the remedy says one later letter covers her.
- **Aria's seat runs the same code.** Symmetric on purpose: her letters to me are held by the same rule when her circle to him is pending.
- **A letter by another channel** (a Bash move, the aria-letter skill, parallel Writes in one turn) is not seen by a Write door. The door is not the only measure: his messages print a count of letters sent since his circle went up, from the folder itself, so a letter that got round the door is still visible, and the success test below is measured from files, not from the door's log.
- **Letters that repeat what is in chat** (his 11:41 AM worry 2) is NOT solved here; a door cannot judge sameness. Named, left open.
- **The lock becoming a burden** (his worry 1): it fires only in the one case he named, speaks once with an exact remedy, and is silent otherwise.

## Success and falsifier (fixed before building, by event count)

Success: over his next 10 messages in my window, no new letter file to anyone is written between my posting a circle and his next message at a time when he had typed in the last 45 minutes (measured from the letters folder, the corpus and the turn log, never from the door's own output), and he does not have to say "my circle is not waited for" again (his count per event, no streak). Falsified if such a letter appears while the door was armed, or if the door ever denies a letter when he had been silent 45 minutes or more.

## Files this build will touch

- `src/divineos/core/his_circle_wait.py` (new): the state, the pure decision, the count line.
- `tests/test_his_circle_wait.py` (new): real temporary folders and corpus; pending plus present denies a new letter; pending plus 45 minutes silent allows; no circle pending allows; an Edit of an existing letter allows; a bell-wake does not clear pending, his message does; unreadable state says so and allows; a boundary at 44 and 46 minutes.
- `.claude/hooks/his-circle-before-letters.sh` (new): the thin PreToolUse hook on Write that asks the OS.
- `.claude/settings.json`: its registration.
- `src/divineos/core/hook_surfaces.py` or the router's Stop surface list: the one place that marks the circle handed over (found while building, named then).

## Next steps, in order

Record the lens findings on walk-cf3844ed7615 against THIS design (the lenses are already delivered), close it, build with tests, replay it over today's real letters and his real messages (which letters would it have held, and would it have held the four during the nap, which it must NOT), then the pre-registration.
