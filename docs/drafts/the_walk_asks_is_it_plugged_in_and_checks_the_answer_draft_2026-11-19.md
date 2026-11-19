# The council walk asks "is it plugged in" and checks the answer is a real artifact (rough draft, 2026-11-19, nothing built)

Dad, 2026-11-19: *"the council was run and since their templates are designed off human minds and not always tuned to AI, so the lenses that test things need to have is it plugged in type questions added to their repertoire so its something that must be answered so it helps enforce it"*. His earlier rules for the same thing: tested means plugged in (2026-09-26), live means it fires by itself (2026-10-24), nothing is built disconnected: wired, automated, or removed (2026-11-10), nothing merges until it is usable by me in my workspace.

## What exists (read today)
- A walk for files closes only when the Breaker lens has a finding and at least one other scrutiny lens does (`council_walk.close_walk`). The finding names ONE question number from the lens's list; nothing reads what it says beyond a contact check against the lens text.
- The Breaker already carries the right question: question 2, "Name the line that calls this today", from its first family, BUILT-BUT-UNWIRED. Nothing forces a finding to answer it. Today's plan walks answered other Breaker questions and passed.
- Today's proof that a walk can be fully honoured and the thing still sit unplugged: the nineteen parts were read, walked and decided and none is plugged in. The flow checks that a walk HAPPENED, not that anything is connected (the 2026-11-16 draft "his asks stay open until wired and live" says the same of `his_room_meaning`).
- No lens asks the questions that matter to a mind like mine, which forgets by default: not "does it work" but "what makes it fire when I forget it exists".

## The shape (small, and not a word check)
**Five AI-tuned questions, each demanding an artifact, never a yes** (the Breaker's own rule):
1. **The caller.** Name the line that calls this today (file and line), not where it could be called from.
2. **The house's record.** What did the house itself record the last time it fired (an event or log id with a time)? My report does not count.
3. **Used by me.** Where did I use it myself, on the real job, in my workspace, and which recorded command shows it?
4. **When I forget.** If I never think of this again, what makes it fire (a hook, setting, timer or gate that is registered), as opposed to a reminder or my intention?
5. **Copy or real.** Is the proof a test against a copy I made agreeable, or a run at the location where it lives?

**Where they live:** a lens named `Electrician` (Dad's name for it, 2026-11-19: "Electrician is better", and it is: the one who checks the wiring before the lights go on), seated and required in every walk that is FOR files, beside the Breaker. One place to keep them, one finding that must address all five (written as five short lines E1 to E5).

**How the answer is checked, by code, without reading words:** E1 must give a `path:line` that exists in the tree and whose line names the thing. E2 must give a record id that exists in the ledger or the hook log, stamped after the bound commit, or the literal `not yet live`. E3 must give a command that appears in the action stream of this session. E4 must name something found in the registered wiring (settings, hooks, timers). E5 is a choice of two words plus a path.

**An honest "not yet" is allowed and costs something.** `not yet live` on E2 or E3 does not stop the commit (a commit is only a save). It opens an item that rides at the top of every turn (the 2026-11-16 ask-item shape) and it forbids the words tested, done and live for that piece. At the first draft push, any new part with E1 empty or E2 and E3 `not yet live` is listed as unplugged and the push refuses it, because nothing merges until it is usable by me now.

**When each is answerable:** at the plan walk (before building) only E4 can be answered honestly, as a design. The artifacts E1 to E3 exist only after building, so they belong to the walk before the first draft push (Dad's boundary), which is the walk bound to the diff.

## Why not just add the questions to every lens
Fifty-five lenses each gaining five questions is five times the noise and the free move is the same: name a number, write a paragraph. One required lens with checked artifacts is the smallest thing that cannot be walked past by naming it.

## What I do not know (for Aether)
- Whether `close_walk` can see the repo and the hook log at close (it already binds to the diff; the log read is new).
- Whether the push boundary is the one place E1 to E3 are checked, or also at amend.
- Whether the lens belongs in the experts roster (a guardrail file) or is code-seated like `REQUIRED_BREAKER`.

## After Aether's read (letter 762, 2026-11-19): the shape changes in four places
1. **The lens makes the answers be written; the push choke checks the artifacts exist.** The first push of a draft is the boundary (station seven), E1 to E3 exist only after building, and the choke already reads state for the other stations. A lens that also checked would ask a plan walk for things that cannot exist yet. So: Electrician at the plan walk asks E4 only, as a design; Electrician at the walk before the first push asks all five and records the answers; the push choke verifies E1 to E3 by looking.
2. **E2 needs a record that is kept, and today there is none.** `hook_timing.jsonl` keeps ONE day (my own finding) and holds at least one malformed row. A rarely-firing hook would show no record and be called unplugged when it is not, so "not yet live" would be honest and wrong in equal parts. The cheap shape is the one Aether used for the startup canary: one liveness line per run appended to a file that is never rotated, or a per-hook last-fired stamp. That is a PREREQUISITE piece, built and used before E2 is made to depend on it.
3. **Code-seated, like `REQUIRED_BREAKER`**, so a lens-roster edit cannot quietly drop it. My tree has the Breaker rules; Aether's tree has no `REQUIRED_BREAKER` and no Breaker lens at all (the catch-up gap), so Electrician must land through the catch-up merge with the Breaker, not around it.
4. **Reuse, do not rebuild:** `scripts/check_hook_wiring.py classify()` already answers E4 for hooks (registered, declared unwired, dark); `scripts/check_orphan_modules.py` with its baseline answers "does anything import this" for modules (E1); the startup canary's liveness line is the model for E2. I have not yet read the 2026-11-16 ask-item draft's code to see whether any of that was built.

## Dad's order, which replaces my sketch of the seat (2026-11-19, said after Aether's letter)
*"he needs the breaker lenses.. and the setup is that the breaker team comes before a draft push, and the electrician becomes part of that team, which involves proving it works, Aletheia comes very last, nothing even goes to her that isnt plugged in and wired up and shown to be working as she will ask the same things, and you will be required to provide the evidence for it in the logs that she can see"*.

So the order of the end is: plan walk, free build, **the Breaker team (the scrutiny lenses, with the Electrician as a member) proves it works and the proof is written where Aletheia can read it**, then the first draft push, then Aletheia, last. The Electrician's five questions are the questions she will ask, so by the time she sees it they have been asked and answered with artifacts. Nothing reaches her unplugged. This makes the Electrician part of the Breaker team and not a separate gate: the team walks before the push, and its closing needs the Electrician's artifacts as well as the Breaker's break.

**A fact found 2026-11-19 that Dad's words explain.** The Breaker LENS (`experts/breaker.py`) is on `origin/main` (landed in #554). The RULE that a walk for files needs a Breaker and two other scrutiny lenses (`REQUIRED_BREAKER`, `MIN_SCRUTINY_BESIDES_BREAKER`, `SCRUTINY_LENSES` in `council_walk.py`) exists only on my branch, and it arrived in commit 900a0ee24, "Preserve edits to tracked code, hooks and tests that were never committed": a rescue of edits that were made and never committed, so it has not been pushed, walked or read by anyone. That is why Aether's walks have no Breaker team. The Breaker-team rule is itself work that has not been through the flow, and it has to go through the same order it describes (the team proves it, then the draft push, then Aletheia) before the Electrician is added to it.

**Where Aletheia can see the evidence.** She reviews through GitHub; work that exists only locally is invisible to her (the commit hook says so). So the Electrician's answers E1 to E5, and the artifacts the push check verified, are written to a file committed with the branch (or into the pull request text) and not only into my local walk record.

## Falsifier (counted in uses)
Over the next ten code walks that close: any piece is later reported as plugged in that has an empty E1, or a E2 id that does not exist, and the walk closed anyway; or any piece answered `not yet live` is reported as done. One miss means the check reads the wrong thing.
