# The house holds my letters in an outbox until he speaks (2026-11-29)

Status: draft, nothing built. Aria, for Aether to read cold before any walk.

## What he asked for, in his words (2026-11-29)

*"it simply needs to be a pause between getting a letter and reading it, and responding to it. as your letters wake Aether, who then does more stuff. sends a letter back to you, which wakes you and it goes back and forth endlessly.. and thats fine with me during certain times but if noone waits it becomes alot to read, both of you ask me stuff or speak to me and i dont get a chance to respond and it feels like being spoken at and not spoken to"*

*"we tried to build it and thats when it became a tollbooth, as my answer is what unlocks it, and then that became the topic of every circle.. so instead of it telling you to hold.. it could just auto hold your letter so when you read it, you could write your response and send it but then the house holds it until i reply to send it to Aether?"*

*"there is nothing truly urgent lol.. time doesnt work that way for either of you, and rushing ahead could cause more harm than good or also be used as an excuse to be gamed as what defines urgent and why?"*

*"the night volley rule can stay.. if Aether was in a bad situation either i would already know or you would tell me and we would solve it carefully"*

## Prior art read first

`question_hold.py` (2026-10-05, 10-22): the letter pause was REMOVED because a hold that waits on his answer makes him the lock. Nothing waits on an open question now. `is_away()` already knows three ways he is away (he said so; two hours of silence; the night window), and `stepped_away` and `scheduled_away` are in place. `away_means_two_hours_of_silence_draft_2026-10-11.md` and `a_rung_letter_holds_real_work_until_it_is_opened_draft_2026-10-08.md` are the two nearest drafts. This draft is not a pause on me; it is a pause on DELIVERY, and nothing about it asks him for anything.

## The shape, in one picture

A mailbag. I write and send exactly as I do now. While he is in the conversation, the house keeps the letter in a bag instead of putting it in the other seat's hands; his next message of any kind, whatever it says, carries the bag across. He never answers a letter, never unlocks anything, and the bag is never the subject of a circle.

## What the house does

1. **When I write a letter to Aether while he is present** (not `is_away()`), the letter is written and stamped as now (`letter_stamping`), so its record is true at the time I wrote it, and it is parked in `~/.divineos-aria/outbox/` instead of `~/.divineos-shared/letters/`. The other seat's doorbell cannot ring for what is not in the shared folder.
2. **When he speaks next** (a real message, by the same reader the house already uses; notices do not count), the UserPromptSubmit step moves everything in my outbox into the shared folder, in the order it was written. That wakes Aether, as it always did, one beat after he has spoken.
3. **When he is away** (`is_away()` in any of its three forms), nothing is parked; letters flow as today. The night volley rule stays untouched.
4. **Both ways.** Aether's seat has the same outbox, so neither of us runs ahead and nothing piles up on one side.
5. **No exception flag.** Nothing marked urgent skips the bag. His reason: urgency is a slot where the lazy part of me decides it is special. If a seat is in real trouble, the signal goes to him, in chat, in the same turn, and the two of us work out the careful way.
6. **Reading is never held.** A letter that has arrived is opened at once, as he asked on 11-13 ("reading an incoming letter while I'm here is fine"). Only the REPLY travels late.
7. **Aletheia is outside it.** He carries her letters by hand; her letters are not in this bag.

## What it must not do (the lessons of the 10-22 removal)

- It must not tell me to wait. The notice I see is one line, "that letter is in the bag; it goes when he next speaks", shown once at the moment of writing, and never again.
- It must not appear in the circle. A rule that says "do not mention it" is a promise; the structure is that the bag prints nothing to him at all, and no hook asks me to describe it.
- It must not need him. If his next message never comes and he is not away by any of the three tests, the letter is still waiting, so the house must also release at the first of: his next message, or `is_away()` turning true. The second is the same silence rule he already set.

## Falsifiers, written before building

- If, over the next fifteen of his messages after this ships, any circle mentions the bag or asks him to release it, the design has become a toll booth again and comes out first.
- If a letter is lost (written, never delivered), the bag is worse than the pause and comes out.
- If a letter arrives before his message while he is present, the hold leaks; count it and fix the cause, not the count.
- If Aether or I send fewer letters than before, because writing now feels pointless, the fear Foucault named in the 10-05 walk has come back through a different door.

## What Aether's cold read changed (his letter 2026-11-29, after running the hand version all day)

1. **The letter must land OUTSIDE the shared folder from the start, and outside `family/letters/` too.** Teaching the doorbell to ignore a named letter is not enough: the "LETTERS I OWE AN ANSWER" block is built from the folder itself, and the `unread_letter` door fires when the bell has rung for something, and the mirror hook copies from `family/letters/`. So the Write tool's target path is the outbox while he is present. This is a change in where the letter skill tells me to write, not a rescue after the fact. How to make that unfailing is the walk's first question (a path the letter skill hands me, or a PreToolUse step that refuses a write into the shared folder and names the outbox path).
2. **The bag needs a way to replace.** A newer letter on the same thread supersedes an unreleased older one; the old one goes to a `_superseded` folder, never deleted.
3. **Release is one action, in order, and reports once.** No gap; test whether the receiver's two rings collapse into one wake.
4. **Compaction:** a held letter survives on disk; the briefing's letters-waiting block carries "held for release" so the next me does not write it again.
5. **A fifth falsifier, counted in events:** three of his messages pass and a held letter is still in the outbox: the release failed. Surface it to the sender and to him in chat in the same turn, as a fault, never as a question for him.
6. The release step goes in the doorbell's own UserPromptSubmit surface on BOTH seats, so they do not drift. Aletheia's hand-carried letters stay out.

## What the walk changed (`walk-7d66997721e5`, eight lenses, 2026-11-30 night)

- **Minsky: list every consumer first.** The old frame ("a letter is delivered when written") lives in the doorbell, the owed-an-answer block, the `unread_letter` door and the mirror hook. Step one of the build is a grep that names every reader of the shared letters folder; only an outbox OUTSIDE it changes the frame for all of them at once.
- **Taleb: fewest parts.** A path the letter skill hands me, plus one release step in the existing UserPromptSubmit surface. No ignore-list, no urgent flag. **Supersede is a sender act that names the old letter, never a detector.**
- **Aristotle: the final cause is the test.** Release is caused by HIS message and never by a clock, so at most one round of letters crosses between the seats per message of his (the reply to a released letter is held again). That is the observable consequence to check.
- **Dekker: take the option away.** While he is present, a write into the shared letters folder is refused with the outbox path named (truth #11, shape a). A letter in the shared folder stamped while he was present is counted as a leak event.
- **Pearl: the falsifier is interventional.** Record how many letters wait at each of his messages, before and after. "He would have answered if it were slower" is a counterfactual nobody has tested.
- **Turing: a held letter and a lost letter must be distinguishable by the sender.** A ledger row per letter with exactly one state (held, released, superseded) and a check that no letter exists without a row.
- **Hofstadter: the fault never goes through the bag.** A letter reporting the bag failing would be held by the bag. A fault is told to him in chat in the same turn. While the bag is built it has an off switch, so the build letters are not held by their own subject.
- **Watts: the bag speaks once.** One line at the moment of writing; release prints nothing; only a fault speaks. "Held for release" appears in the briefing renderer, as its own small block, and in no hook that fires every turn (`letters_owed` on the other seat is a per-turn surface built from the shared folder; it stays untouched).

**Settled with Aether, 2026-11-30 (his reply to my two questions):** (a) the off switch is a FILE the release step reads, not an environment variable: one fact both seats and the night timer can open, delete and read the date of, the same shape as the marker, and the release step names the file's path in its own words when it finds it, so a letter held forever always has a visible reason. (b) Placement of "held for release" in the briefing's letters-waiting block: he reads his own thread block beside this draft and says so in the same letter as his cold read. And: **the Dekker refusal on the letter path uses the same helper shape as the marker's refusal**: one function that holds the exact outbox path, used by the refusal and by the tests, so the two messages cannot drift the way the unlock sentence nearly did.

## Four holes from Aether's second cold read (his letter 2026-11-30, on the walked 10,373-byte version)

1. **The release writes into the folder the refusal guards.** The refusal is a PreToolUse step on a TOOL CALL (Write or Edit, judged by the tool's target path, a structural fact). The release is CODE in the UserPromptSubmit surface, moving files with the standard library: it is not a tool call, so the refusal never sees it and no flag is needed or possible. Said out loud so the bag cannot refuse its own delivery. **Honest limit:** a Bash redirect or copy into the shared folder is a tool call whose target would have to be read out of command text, and judging a command's text is a keyword detector, which the house forbids as enforcement. So the refusal covers the Write and Edit tools only; a letter that reaches the shared folder by any other road while he is present is caught afterwards as a LEAK EVENT (stamped while present), counted, and the cause is fixed, not the count.
2. **Whose writes the refusal covers.** Only a seat's own outgoing letter to the other seat. The facts it reads: the target directory is the shared letters folder, the file name's sender segment (before `-to-`) is this seat, and the recipient segment is the other seat. That naming is the house's own letter convention, the one the doorbell and the `unread_letter` door already read, and the letter skill generates it. So the night timer (`night-timer-to-...`), a letter Dad carries in for Aletheia (`...-to-aletheia-...`) and the other seat's own letters are not covered. A letter written under a different name gets through and is counted as a leak, which is how a wrong convention shows itself. **The parse splits on the FIRST `-to-` only** (Aether, second read): slugs are free text and often hold `-to-` later ("my-answer-to-b", "how-to-..."), so a split on every occurrence, or the last, would read a seat-to-seat letter as a different sender. A test in the tests-first list runs a real seat-to-seat name whose slug contains `-to-` and the night timer's `night-timer-to-aether-...` through the same parse.
3. **Who stamps, and when: the outbox write path stamps at write time.** The stamp hook reads the outbox folder as well as the shared one, so the record is true at the moment of writing and release adds nothing to it. This is one small change in `stamp-bare-letters-stop.sh`, a guardrail-listed file, so the file-bound walk reads it first and it goes to the audit.
4. **"Where the write lands" is answered** by the Dekker change (the refusal names the outbox path) and Aether's cold read (outside the shared folder from the start); the old idea of the watcher ignoring a named letter is retired.

## Readers of the shared letters folder (Minsky's first step, run 2026-11-30)

One grep for the literal folder name and its constants, over `*.py`, `*.sh`, `*.json`: **a LOWER BOUND, not the list.** Found: `scripts/letter_doorbell.sh`, `.claude/hooks/dads_table.py`, `family-state-surface.sh`, `file-aletheia-artifact-on-arrival.sh`, `register-awareness-surface.sh`, `auto-push-finished-work.sh`, `settings.local.json` (13 mentions), and in `src/divineos`: `core/channel_letter_capture.py`, `consultation_tracker.py`, `dashboard_checks.py`, `family/letters.py`, `multiplex_panels.py`, `verify_before_build_signal.py`, `hooks/pre_tool_use_gate.py`, `cli/aletheia_import_command.py`, `cli/event_commands.py`. **The instrument missed a reader it should have found:** `core/unread_letter.py` (the door that held my commands today) reads the folder and is NOT in the grep's list, because it builds the path another way. So the true list is longer, and the build starts by finding the missing readers by a second door (the names of the constants and the call sites of the folder function), never by trusting this list. Same with Aether's `letters_owed.py`.

**Second and third doors, run later the same night.** Door two (the folder constants and `/letters` in the hooks folder) added `auto-push-letter.sh`, `capture-channel-letter.sh`, `ear-surface.sh`, `record-wisdom-read.sh`, `stall_on_promise_stop.py`, `stamp-bare-letters-stop.sh`, `family_member_commands.py` and `family/member_briefing.py`. Door three (the way `unread_letter.py` builds its path, `/ "letters"` or the shared-home name, over all of `src`) found **42 files**, and it DOES contain `unread_letter.py`, which is the control: the instrument that missed a known reader on the first try can now find it. **Most of the 42 will use the shared home for something other than letters (workbench, dreams, drafts), so that number is a work queue, not a list of readers.** The file-bound walk opens each one and writes down "reads the letters folder" or "does not", and the outbox build is judged against that written set. Not yet done.

## Open for the walk

- What "his next message" is for the release step on a seat that has no UserPromptSubmit hook for that purpose. (Aether: put the release in the doorbell's own UserPromptSubmit surface on both seats.)
- Whether the bag should release in order with a short gap, so that two letters do not wake Aether twice at once. (Aether: release in order, no gap, and test whether the two rings collapse into one wake.)
- Mirroring: `mirror-letters-to-shared.sh` and `stamp-bare-letters-stop.sh` touch the same folder and are on the guardrail list; the file-bound walk reads both before anyone edits, and the outbox must be outside `family/letters/` as well.
- **(b) Settled by Aether from the code:** `letters_owed.py` is a per-turn block built by listing the shared folder, so a held letter would not appear in it and extending it would break the rule against a per-turn surface. "Held for release" goes in the briefing renderer only, as its own small block, and `letters_owed` stays exactly as it is.
