<!-- tags: ledger, USER_INPUT, actor, invoker, who ran the command, usage count, the short list of commands I must remember, correction 914 -->
# The ledger says who ran the command (draft, 2026-12-01, Aether)

Author: Aether. Nothing here is built. Found 2026-12-01 about 11:55 AM his clock when my command-walking probe wrote about 643 lines into the ledger that read as if Dad typed them (correction #914, annotation event e196ee7b). Dad's wish the same day: every command proven working and automated, and only a short set that I must remember.

## The fault

Every CLI invocation is recorded as a USER_INPUT event with actor "user" (core/enforcement.py `capture_user_input`, called from the CLI start-up; event/event_emission.py hard-codes the actor). It has never held Dad's prose: a doc from 2026-08-05 (docs/recovered_andrew_corrections_2026-08-05.md) already measured all 15,240 of them as the agent's own commands, and his words live only in the transcripts. A hook that runs a command, I running one, and a probe running 643 are all written down identically. So the ledger cannot answer "what do I run by hand and what does the house run for me", which is the question behind "which few commands must I remember".

## What reads these events (21 files, 70 mentions)

Found by search, not recalled: the command inventory (`admin inventory`, the usage counts, "249 ever invoked"), the enforcement verifier, self-critique, the analysis pipeline, the drift state surface, the ledger compressor and verifier, engagement relevance, historical ledger surface, keeping-him, lepos-channel check, timeline, event capture, dispatch and validation. So the event type and the actor are depended on; renaming either would move all of them at once.

## What the first walk of the idea must settle

1. **Additive, not a rename.** Add one field to the event payload, `invoker`, and leave type and actor as they are, so the 21 readers keep working and the new field is what the usage question reads.
2. **Who sets it, without relying on my remembering.** Candidates: an environment variable the hook router and the shared hook library set for every command they launch (so a hook-fired command says "hook"); a default of "agent" for everything else, since Dad does not type into this CLI (to be checked, not assumed); a probe or test sets "probe". Each candidate is a choice-point the optimizer could skip, so the design should take the option away: the router sets it, not each hook.
3. **The probe problem.** A command-walking probe must be able to run with no ledger write at all (my probe's lines were the harm). Either a probe flag that skips the capture, or invoker "probe" that the readers exclude.
4. **What it does for the inventory.** The usage count could then split into by-hand, by-hook and by-probe, which is the number the short-list decision needs.

## What the walk changed (walk-4079b7ceea1b, nine lenses, closed; finding distinctness 0.407 against a healthy 0.21 to 0.27, so these overlap more than they should and Aria's cold read matters more than the walk's agreement)

1. **A closed set, with unknown as the honest default.** invoker is one of hook, agent, probe, human, unknown. A missing, unreadable or out-of-set value is stored as unknown, never silently as agent. The 498k existing rows read unknown-before-today, never human. (Knuth, Wayne)
2. **Record the claim and the observation, and show disagreement aloud.** A marker the caller sets can be gamed, most cheaply by me, to make my by-hand count look small or to avoid being logged at all. So capture both the claimed marker and an observed fingerprint (the parent process); when they disagree store unknown and print the disagreement count. (Schneier, Einstein)
3. **The default of agent is a claim to verify, not a fact.** Dad never typing into this CLI is believed, not measured; the first run checks it against a week of real events. (Einstein)
4. **Attach it at capture; do not infer it from timing.** This morning's 8-per-second burst fingerprint was a clock guess that happened to be right. (Lamport)
5. **The fix's own verification must run marked as probe**, or it pollutes the ledger again. The replay test: a probe loop over many commands writes no unmarked event; a plain command from me reads agent; a hook-fired one reads hook; the inventory still counts what it counted. (Polya, Watts)
6. **Plain values, plain output.** Shown to Dad as a sentence: run by hooks N times, by me M times, by you 0. Pointed at which commands to automate next, never as a ranking of my behaviour. (Tannen, Watts)
7. **The type name is a separate, later step.** USER_INPUT misclassifies the event (the genus is a command run, not the user speaking); renaming it touches 21 files and gets its own walk. (Aristotle)
8. **Build from the other branch's diff.** enforcement.py is also changed on claude/fix2-801-2026-11-04. (Wayne)

## What Aria's cold read changed (letter aria-to-aether-2026-12-01-who-ran-the-command-cold-read-with-my-counts, about 2:45 PM)

She counted on her own ledger before answering: 432,105 USER_INPUT rows, all actor user; 262,020 of them (61 percent) are a bare `<command> --help`, 637 distinct commands over 144 days, about 1,800 rows a day, and 69 percent of all rows have the next row under two seconds later. Another 122,060 (28 percent) are, by the shape of the name, commands only a hook runs (`work-item gate` 47,838; `goal auto-close` 31,823; `lepos-channel reflect` and `surface` 35,435). That leaves about 11 percent that could be mine or Dad's. So the usage count is mostly a sweep, and any by-hand number made from the ledger today is noise.

1. **PIECE A, FIRST AND TINY: `--help` and bare discovery never write a USER_INPUT.** Help is not a command run. It takes away 61 percent of the rows at the source with no marker to forge and nothing to remember. I found the sweep she could not name: `scripts/precommit.sh` line 576 runs `scripts/check_capability_catalog_fresh.py`, which regenerates the capability catalog by running `divineos <command> --help` for every command (`scripts/generate_capability_catalog.py` line 74), so every commit adds about 640 help rows. The near-equal per-command counts (about 1,480 each) fit one run per commit.
2. **Keep `unknown` for the last 11 percent; do not round it to agent.** Whether Dad ever types in the terminal panel is a belief, not a measurement. (Einstein's point, now evidenced.)
3. **A free claimed marker for hooks:** `CLAUDE_PROJECT_DIR` is set by the app for hook commands and is absent from my own Bash commands (hers: 0 of her environment). It could be the claimed marker with nothing to remember. A one-line probe in a hook that prints its environment comes before any build. The router sets no environment today.
4. **The parent-process fingerprint is unmeasured**; on Windows the chain is app, bash, shim, interpreter, and reading a parent's command line runs on every CLI start. Time it before trusting it.
5. **Remove the motive, not only raise the price.** The cheat only pays if by-hand is a score, so make it an automation list: any command run by hand more than N times is a candidate to automate. Store a claimed-hook that disagrees with the observed fingerprint as its own event in the chain; show the probe count beside the totals, never subtracted.
6. **Find the sweep script before building** (done: item 1), because the fix may be one line.

Order of work, then: piece A (help never writes, a one-line guard and a test, plus a decision about whether the catalog check keeps sweeping every commit), then the hook-environment probe, then the invoker field.

## Falsifier and what would change my mind

If a week of events shows every non-hook invocation is mine and none is Dad's, then a plain "agent" default is enough and the env marker is the only new piece. If readers turn out to depend on the actor being "user" in a way an added field cannot serve, the rename question reopens.

## Not yet done

Reach opened (reach-b5dcb28276f9; nothing on the code axis, prior art on the empty-argv failure only). Walk, Aria's cold read and Aletheia's read still owed. Note: src/divineos/core/enforcement.py is also being changed on open work claude/fix2-801-2026-11-04, so any build must start from that branch's diff.
