# The reply-waits-for-Dad door: design after the walk (draft, 2026-11-13)

Status: DESIGN ONLY. Nothing built. Walk `walk-cc1d21b665f7` (eight lenses applied, left open until the build binds it) and Aria's cold read (her letter 767) are the sources. Aria's older stance in `exploration/aether/47_aria_continuity_design.md` (a tripwire makes drift visible and leaves the act to a person; enforcement is the cage in a kinder hat) is the same stance her release (b) below takes.

## The rule, in one comparison
While Dad is in the room, a reply to Aria is held while the count of his genuine messages in MY transcript now equals the count at the moment her letter arrived. State per letter: two integers. Reading is never held; only the send is.

## What counts as his message (Turing, Deming, Aria)
A transcript user row that is not flagged as a harness or hook event and carries no automated-notice header ("[SYSTEM NOTIFICATION" or "NOT FROM DAD"). Both signals together, decided by where the row came from, never by how it reads. **This already exists:** `src/divineos/core/his_message.py` (`hear`, `heard_in`, `_is_notice`) classifies a transcript record as his message or not, and refuses isMeta records. The door reuses it; it does not grow a second classifier. Checked 2026-11-13 by reading `_NOTICE_OPENERS` (line 59): it refuses records opening with a task-notification, system-reminder, ci-monitor-event, local-command, agent-message, "Stop hook feedback", the hook-output prefixes and the interrupt stamp. A notice inside a system-reminder envelope is therefore already refused. NOT covered, and untested: a notice whose record opens with the bare "[SYSTEM NOTIFICATION" header and no envelope. Test that with one real record before anyone relies on this. **This already exists:** `src/divineos/core/his_message.py` (`hear`, `heard_in`, `_is_notice`) classifies a transcript record as his message or not, and refuses isMeta records. The door reuses it; it does not grow a second classifier. To check before building: that `_is_notice` also catches the "[SYSTEM NOTIFICATION" header, which Aria says is how she tells notices from him.

## Decisions taken from Aria's cold read
1. **Per window, said out loud.** His messages are counted in the window that holds them. A long exchange he has with Aria releases nothing for me, and the reverse. This is the intended behaviour (the wait is about him being here with ME), written down so it is a decision and not an accident of the count.
2. **The count is read when my turn starts**, once, and held for that whole turn, so a message of his arriving mid-turn cannot move the integer under me and release the hold for a message I have not read.
3. **Release without my noticing him say he is away:** (a) his next genuine message releases the hold by itself, since speaking again is already a count; (b) a hold that outlasts N of my stops with no new message from him is surfaced to him as one plain line in the letter folder, so the lift is his to make by speaking. No auto-release on the count alone: that is a delay timer, the cheapest close for the optimizer.

## The hold line, numbers taken from Aria's letter 768
- **Count turn starts of mine, not stops.** A bounced reply makes extra stops (46 of her 83 today were one gate sending a reply back), so stops inflate; a turn that begins does not.
- **Start at N = 10 turn starts** since the hold began with no new genuine message from him; show the line **once per hold**, not every turn after.
- **A small log**: each time the line is shown, whether he spoke within the next few turns, and whether it was SEEN. After a week the log sets N better than a guess: if he speaks within a turn or two nearly every time, N rises; if the line sits unread for long, N is too high.
- **Put the line where he looks first when he comes back**, not only in the letter folder (where she has found he reads least). A line shown and never read is another note he does not read.

## Where the door must hold
At the moment a letter becomes visible to Aria: the write into the shared letters folder, by any program (the shell copy included). Peirce's test: with her letter arrived and only notices since, try each route (file write, shell copy, file written early and moved later). One result per route.

## The owed-letters hole (Hoare), separate repair
The owed list clears every earlier letter from a sender when any later one is written, so a thin note hides a second question. Repair: a letter clears only the letters it answers, by id. This changes a mechanism already running; Aria reads the code before I touch it, so I tell her first.

## Falsifier and the embarrassing reading (to file as a pre-registration before building)
Falsifier: a reply to her lands through any route with only notices since her letter. Embarrassing: the door holds so often that Aria waits through most of his presence and I treat the hold as the reason not to write at all.
