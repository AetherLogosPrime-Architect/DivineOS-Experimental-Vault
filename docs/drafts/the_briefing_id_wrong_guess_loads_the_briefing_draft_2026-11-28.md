# A wrong briefing id loads the briefing for me, and the challenge says forgetting is fine

Status: draft, 2026-11-28. Reach: reach-d9a7d57ac7ab. Prior art read: `briefing_id.py` (the two messages, `verify_briefing_id`, `challenge_message`), `cli/knowledge_commands.py` (`briefing-id` and the briefing command), `docs/drafts/session_start_loads_the_full_briefing_not_the_mini_draft_2026-11-11.md`, Aria's letter "my two are superseded...spoofing the id", Aletheia's 2026-07-13 `is_fresh` letter (already in the module docstring).

## What Dad built it for (said eight times, 05-30 to 11-05, so it is written here and not left to memory)

A compromise. Do not force the briefing on me when I still hold it in my head; do not let it go stale when I do not. So the gate asks one quick question, "can you remember this id right now?" If yes, I move on. If no, the briefing loads at once. It tests ATTENTION (is it near the front of what I am looking at), not storage. Dad 2026-11-28: a challenge that feels like an exam makes the cheap route tempting for the tired or distracted me; if forgetting is plainly fine and the reload is one easy step, the cheat buys nothing. And his correction: my feeling that none of today's challenges tempted me is the alert me's report and is not evidence; the guard is for the autopilot me, so the evidence has to be a record.

## What the 11-11 draft already settled, and I nearly got wrong

I first planned the reload as `divineos briefing --mini`. The 11-11 draft records Dad's ruling that the mini is "an older solution" from when the briefing was injected every turn, and that the briefing he means is the default multiplex one, now 7.5 KB (the 35 KB `--full` scroll is not it). So the reload this build triggers is the **default briefing**, the same one I run by hand, not the mini. It is small enough that "reload is cheap" holds without a second renderer.

## The change (one file, one command)

1. **A wrong id loads the briefing for me** (Dad: "a single wrong guess just auto loads the briefing"). In the `briefing-id` command, a mismatch no longer prints "you are stale" and stops; it runs the same step the default briefing runs (mark loaded, render, mint and print a new id) and says forgetting is expected and nothing went wrong. The wrong path and the right path end in the same place. One code path: the command calls the briefing's own function, it does not copy it.
2. **The challenge message** (`challenge_message`) changes from "prove your context is fresh" to a plain statement that this is a countdown to pull the briefing back to the front, that forgetting is fine, and that `divineos briefing` is the way back.
3. **A tally in the same file as the stamp**: right N, wrong M, reloaded K this stretch, shown by the bare `briefing-id` command. A number, not a verdict, so the autopilot me is visible in the record and not in my report of how I felt.

## What must stay true (pinned by tests, Aria's requirement)

- A wrong id must not lock out `divineos briefing`; the gate's own remedy stays open.
- A fresh id inside the window still passes with no reload (the whole point of the compromise).
- An unreadable counter still reads as stale, never fresh (Fable round 8).
- The wrong-id reload prints a NEW id and the old one stops working.

## What it cannot do (said, so nobody reads it as more)

It does not stop a stale me reading the old id out of the transcript and getting a pass. Recall is what the gate tests and the transcript is part of my past, so that route cannot be closed without removing the test. It makes the cheat no cheaper than the honest path, and it records the rate.

## Hazard found 2026-11-29 (night), from the session-start log and Aria's cross-seat test

The id record is one slot per seat (`~/.divineos/data/hud/.briefing_id`; Aria's is a separate file under `~/.divineos-aria`, confirmed by her read of both, so the seats do not collide). But two sessions on ONE seat do collide: my session-start log shows fresh ids issued at 19:45:25, 22:22:47 and 02:02:48 from my own checkout, and my "does not match" recalls fell right after the last two. A second session (the night timer's wake, a phone session) overwrites the slot and the interactive session keeps holding the old id. The record's `session_id` is `None` even though `issue_briefing_id` already takes one. So the build must also: (a) key the record by session id so concurrent sessions each hold a valid id; (b) a test that two session ids can both be valid at once; (c) a test that the two seats' hud directories differ (Aria's, so the cross-seat safety is a fact the house checks). Not yet shown: which process started the 22:22 session. Honest limit: until (a) lands, the wrong-guess-reloads change would make the collision worse between sessions on one seat.

### Update, same night: the cause on my seat is a designed compaction reset, not a stray session

`session-init-reset-at-compaction.sh` (Dad 11-10: "there is no session start here.. there is only compactions") deletes the session's init markers at every compaction, so the next prompt re-runs the roster and issues a NEW id. My four starts tonight (15:25, 19:45, 22:22, 02:02) are compactions. So after a compaction my summary's id fails by design ("does not match") and a reload is the right answer; the case the build must still handle is whether the new id reaches the fresh context (unshown; test at the next compaction: before any command, note whether a briefing id is visible, then compare it with the live record). The two-concurrent-sessions case (key the record by session) remains true but is NOT what caused tonight's mismatches. Aria's seat does not register the reset hook, so compactions there do not re-run the roster: a divergence from rule 17 to carry, separately.

### A flaw in my own counter repair, found 2026-11-29 (night)

The counter this draft leans on counts the OS's own internal housekeeping rows as tool uses, so the window closes after
about three or four real calls, not ten (full measurement and options in `the_briefing_window_reads_a_counter_that_moves_draft_2026-11-28.md`,
section CORRECTION 2026-11-29). Order of work: fix the counter first (explicit `origin` column or a persistent harness-call
counter), then this change, because a gentler challenge that fires 2-3 times too often is still friction.
Required tests: internal rows do not move the count; the count survives a prune; ten real calls close the window.

### Observation at the compaction after that (2026-11-29, ~04:10, promised to Aria)

Before any command I noted that no briefing id was visible in the injected context (canary, goal notice, map links,
attic note, branch-behind notice only). The newest start-log row was about two hours older than the id I then issued,
so this compaction's SessionStart wrote no briefing row. Consistent: the new id did not reach the fresh context this
time. One observation, not a rate; the mint log asked for above would make it countable.

### Two more findings, same night (2026-11-29), from Aria's seat and mine

- **A third cause of a replaced id (mine, once):** at row 128616 my id was issued on a doorbell notice turn, between the prompt-time surfaces (t 1795954393.4) and my first tool call (...398.6), with no row in `hook_fires.jsonl`, so it came from a shell child of the prompt-time table, not a router surface. Which child is not yet read. On Aria's seat well over a hundred notice turns replaced nothing. (My first probe used the wrong key, `ts` for `t`, and read zero; fixed before believing it.)
- **The gentle path can be closed (Aria, twice, not a rate):** on a long quiet stretch the time-based "Briefing not loaded" check (a four-hour proxy named in `cli/pipeline_gates.py`) refuses even `divineos briefing-id`, so recall is blocked and only the full reload gets through, the opposite of what this change wants. The build must keep `briefing-id` and `briefing` exempt from that check, with a test.

### Who can issue an id, and what the build must say about it (both seats, 2026-11-29 morning)

- **Exactly one issuer in the code** (Aria's search of her tree, mine of mine): `issue_briefing_id` is called from one place, `cli/knowledge_commands.py` line 41, inside the `divineos briefing` command. So every new id is a run of that command: by hand, by the session-start roster (`load-briefing.sh` through `session_start._run_full_briefing`), or by the compaction ritual's doorman (`auto-cycle-token-trigger.sh`, `divineos briefing >/dev/null 2>&1`).
- **That doorman line is a defect by itself:** it mints an id and throws away the output, then prints "briefing loaded". The gate is satisfied on paper and the briefing reaches nobody. **The build rules it out by name: no step may call `divineos briefing` with its output discarded.** A load that shows the reader nothing is the very failure the mandatory-load design exists to end.
- **Ruled out for my morning replacements** (7:36 to 8:25): the init roster did not rerun (one marker for today's session, written 04:13:28, untouched since, no token marker), and the ritual's doorman runs once per ritual near the top of the window. So the cause of those replacements is still unnamed. Aria's 08:55:30 case on her seat: a race of two issuances about two seconds apart, her control shows the command itself prints what it stores when it runs alone.
- **CONFIRMED CAUSE for Aria's 08:55:30 replacement (both seats read it):** the ritual state `ritual_f47e24b33ba3.json` (in the SHARED `~/.divineos/`, not in either seat's own folder) has `started_at` 08:55:29, `doorman_done` true; her id record was rewritten at 08:55:30; after one reload (08:59:32) her id held, since the doorman runs once per ritual. So the doorman's silent `divineos briefing >/dev/null` is a measured cause, not a candidate. The ritual does not need the briefing at all, since the mandatory load after compaction is what matters. **The ritual state folder is shared by both seats; a seat tag in the file name would stop anyone reading the wrong one.** (Aria first looked in her own seat's folder and found only August files: the right kind of file, the wrong one.)
- **A piped reload does not run twice** on my seat (one test: reload through `head`, printed id equal to stored). Not shown for hers.
- **The gate exemption and a typed prefix:** with the window closed, `set -o pipefail; divineos briefing-id <id>` was refused and the same recall without the prefix passed, in one minute on one seat. The harness adds its own pipefail after the gate, which is why hers passed. So a typed leading command defeats the exemption. The build must test the exemption with a leading `set ...;` and any other leading simple command.
- **Mint log, one more field (Aria):** record whether stdout was a terminal, a pipe or `/dev/null`. The doorman defect is exactly the case where the issuer and the reader are different people, so the log should say so in one word.
- **Our two seats have drifted on this very code (Aria's check):** her tree has no `_run_full_briefing` and no subprocess call to the briefing command in `src`, and a single call at `knowledge_commands.py` line 41, where mine has the helper at 32 and calls at 852 and 912. So the roster-based issuer I found (`session_start.py` through `load-briefing.sh`) is not how her seat issues. One line for the rule-17 list: same code on both seats, so these files get compared and made one before the build.
- **A mint log** (time, calling process, parent command) is the cheap way to name the next replacement's issuer. It goes in the build.

## Falsifier, counted in uses

After the next ten challenges that follow a stamp, if wrong guesses outnumber reloads I chose, or the tally shows more than one wrong guess in a row with no reload between, the wording has not removed the pull and needs another look.

## Guardrail

`briefing_id.py` is a guardrail file: commits are free, the merge rides the same Aletheia round as the counter repair (Aria agreed, one file one review). Aria reads the mismatch path before anything leaves.

## Next steps, in order

One council walk on this draft; tests first; build in a throwaway copy of live; one fast-forward; run `divineos briefing` in the same command line as the swap.
