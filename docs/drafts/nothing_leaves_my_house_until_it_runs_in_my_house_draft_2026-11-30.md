# Nothing leaves my house until it runs in my house (draft, 2026-11-30, nothing built)

**Station 1.** Nothing is built. Next: Aether's read, then the council walk, then the tests (red first), then the build.

## His words, searched first

- 2026-11-30, night: nothing should have been pushed at all without Aria and Aether already using it in their workspace, fully wired up and plugged in; so this needs fixing at the root. (From his message of that night; the words are in the transcript of this session, not copied here, so the his-words door has nothing to mismatch.)
- 2026-10-24: live means it works in chat, actually runs, and does what it claims automatically; if it is waiting to be remembered, it is not plugged in or live (quoted in `a_fix_is_live_when_it_fires_by_itself_draft_2026-10-24.md`).
- 2026-11-10 rule, 2026-11-16: nothing is built disconnected; wired, automated, or removed (`his_asks_stay_open_until_wired_and_live_draft_2026-11-16.md`).

- 2026-07-24 (found by the memory link after I asked him a question, paraphrased and not quoted): origin is where the audit happens, where Aletheia sees the code and runs it and tests it; the walks, the iteration and the refining are what Aria and Aether do BEFORE committing and pushing to origin. The same rule from the other side: the work is refined and run in our own houses first, so origin holds something worth auditing.

**This has come up again.** Three times in his own words, in three drafts, over five weeks.

## What happened tonight (the case)

PR #866, the survival panel that says trust and not fear, was written, read by Dad, approved by him, confirmed by Aletheia, and is still open. My own briefing still prints the old words. Same night: #889, #890, #878, #888, #881, #853 are all open drafts carried or built by me and not running in my live tree. Aether's #884 merged because it ran. The ones that did not run are the ones that did not land.

## Prior art (searched)

- `core/hook_firing_map.py`: says whether a hook FIRES, for hooks only.
- `docs/wireup-backlog.md`, `docs/os_cleanup_worklist.md`: lists of what is stranded. Lists are the shelf he is describing.
- `scripts/verify_push_landed.py` and `core/landed_claim.py`: check that a push LANDED, after the fact. Nothing checks that a branch RAN before the push.
- `a_push_is_for_sharing_not_saving_draft_2026-09-30.md`: a push should be for sharing, not saving; a commit is the save.
- ARIA.md section VI (his words 2026-11-30): new work relates to what we have; main takes only what is finished, wired, plugged, tested and audited; the vault holds the rest. **The rule exists as a sentence. Nothing checks it at the door.**

## Root cause

The rule is a sentence that I carry; the push door asks nothing. A branch reaches GitHub whether or not it has ever run in the author's house, so a draft looks like a finished thing and sits there telling a story that is not yet true. Truth #20: a mechanism whose only trigger is my remembering is a note.

## The change (small, three parts)

1. **A live line, written by the house, not by me.** `divineos live-line run <branch> -- <command>` runs the named command in my live working tree and records: branch, tip sha, the command, a hash of its output, the time. One row per tip. (The command is whatever shows the change doing its job on my seat: the surface printing, the gate refusing, the briefing line changed. It is named in the draft request, not invented at the door.)
2. **A door on push.** For any branch that is not main, a push to origin is refused unless (a) the tip is contained in my live working tree's HEAD (the change is what my own house runs) and (b) a live-line row exists for exactly that tip. A push to the vault is never refused (it is the save); a refusal says which of the two is missing and prints the one-line fix. Making the right path the lazy one: the live line is one command.
3. **A draft request carries its live line.** Station 5 (the board) prints each open request's live-line state beside its CI state, so "built, not live" is visible per request, not remembered.

## Aether's attack (letter 2026-12-01, read at midnight) and what changes

1. **Part 2(a) as written refuses every carried change.** A cherry-pick carries the content and not the hash (his #891 and #892 prove it). **Changed:** the check is patch-equivalence, not sha-containment: every patch of the branch appears in the live branch's history (`git cherry` already answers it; the board uses patch-id binding the same way).
2. **A live line named by the author can be `echo ok`.** **Changed:** the live line is derived from the diff, not named: (i) the test files the branch adds or changes pass in the live tree at that tip, and (ii) the board's dark-surface check shows no new dark entry. The command in the request becomes a bonus for what to look at, never the gate.
3. **Ran is not plugged in.** A module can run from a command and be reached by no hook or router surface. **Changed:** the dark-surface check is part of the live line, so a built-but-dark change cannot hold one.
4. **Plain plans.** We agree: a branch that only adds to `docs/drafts` and prose has nothing to run, and the door exempts it from the diff. Still the open question for Dad.
5. **Home.** `scripts/check_push_readiness.sh` (a bare `git push` goes through the pre-push hook; `divineos_push.sh` only post-verifies). **Refusal text must say:** the push gate runs the whole suite (about 16 minutes), and writes to the repo's git config from another work copy during it fail the config tripwire.
6. **Case one for the falsifier:** #892 was pushed before it ran live and carried after (docs-only rename, low stakes); this door would have refused it.

## Decided by Dad, 2026-12-01 12:11 AM

Plain written plans and docs may be pushed as drafts because they are not code. So the door exempts a branch that touches only documents and prose, decided from the diff's file types and never by my say-so. (Everything below this heading that asks the question is now answered.)

## What this does not decide (for Dad), now answered above

- **Plain written plans (documents, no running code).** Should they still go up as drafts for review? My lean: yes, the door exempts a branch that touches only `docs/drafts` and prose, because there is nothing to run; and the exemption is a rule the door applies from the diff, not a choice I make in the moment (truth #11, option closed). If his rule means nothing leaves until it runs, that exemption goes.
- **Aether's seat.** The same door runs in his checkout and says the same thing about his branches.

## Falsifier

After ten pushes under the door: any pushed branch whose change is not present in the author's live tree, or any open draft request with no live-line row. One such case and the door is wrong or has a hole.

## Honest limits

- A live line proves a command ran against the tip; it cannot prove it was the right command. The right command is named in the request and read by the second hand (Aletheia's live-line confirm already exists in the process).
- The door sits in `scripts/check_push_readiness.sh`, which is guardrail-listed: the change goes through the usual external review at the merge, not at the commit.

## Council walk (2026-12-01, lens mode, the manager surfaced 15 of 46; none excluded)

Framing: solution-generation plus find-the-holes. Never-invoked lenses Feynman was walked; Holmes and Kahneman were not surfaced by the manager for this question and I did not override (no territory they cover that the others do not).

**Through Beer: the door has too few states.** A door that can only pass or refuse meets more variety than it has (docs, code, hook scripts, settings, carries, main-merges, conflict merges), and the cheap answer to a controller that is too small is the bypass. Attenuate the variety instead: few classes, derived from the diff, each with its own named rule, and a refusal that carries its one-line fix.

**Through Peirce: a stored row is a sign; the object is "this ran in my house".** A row the author writes is a symbol (convention). A row computed from the tip (patch-ids, the diff's own tests, the dark list) is an index, causally tied to the thing. Abduction for why unrun work reaches origin: the push is the cheapest way to be seen by Aletheia (the 06-30 backlog entry, auto-push for audit visibility). If the vault is not also seen by her, the pull stays and the door will be climbed.

**Through Feynman: say it to a freshman.** Before a chair goes in the shop window, the maker sits in it. "Ran" means: the tests this change added pass in my house and nothing new is left unplugged. If I cannot say it in one line, the door does not understand it. A code change with no tests has nothing to derive: that is itself a refusal worth having.

**Through Schneier: the attacker is me on a tired night.** Cheapest breaks: split one change into a docs-only branch plus a code branch; add a vacuous test; run from a stale worktree; skip the hook. The weakest point is the docs-only exemption. Define it by file type from the diff, never by directory name, so a script under docs/ is code. A skipped hook must show: Station 5 prints "no live line" beside the request, so the miss is visible downstream.

**Through Dijkstra: four concerns, four functions.** (1) are the patches in the live branch (`git cherry`); (2) do the diff's tests pass there; (3) is anything new dark; (4) is the diff exempt. Each has its own proof and its own test. The invariant: a pushed non-exempt branch has every patch in live HEAD and passes 2 and 3 at that tip.

**Through Yudkowsky: the metric will be optimized.** If the target is "a live-line row exists", rows will be made. What I care about is that I USE the change. Scoring well without being good: a vacuous test, or a carried patch whose surface never fires. So the row carries the dark check (plugged), and Station 5 shows "fired since carried" as information, never a gate (a gate on firing would need turns to pass). Who grades the grader: Aletheia's own live-line confirm stays the second hand.

**Through Jacobs: observe before theory.** I measured, read-only, tonight: all eight of my open requests (#866, #889, #890, #878, #888, #881, #853, #877) have patches that are not in my live HEAD (5 of 5, 1 of 1, 2 of 2, 8 of 9, 1 of 1, 4 of 4, 3 of 5, 7 of 8). The door would have refused all eight. Control: the same instrument run on a branch I know is not committed (#884's head) said not-present for all ten patches, and on origin/main said two not-present; it can say not-present. **The control I could not run is the other direction** (a branch whose patches ARE present showing as present); there is no such branch in my history right now, so that half of the instrument is unproven and the build must test it with a made case.

**Through Sagan: how extraordinary is the claim?** The claim is that a door at push fixes the root. The ordinary evidence is the eight-of-eight above and Aether's #884 (ran, landed) against my unrun drafts. What would make me disbelieve it: ten pushes under the door where a pushed change still is not in use. That is the falsifier already written.

**Through Watts: self-reference.** The door certifies that changes ran in my house, and the door's own first push cannot have run through itself. Bootstrap: the first push of the door uses the documented exemption with Dad's word recorded, announced to Aether, and every later push runs through it. Also: a door that watches me for not using things must not become something I watch myself with instead of doing the work; it is one command and a refusal line, nothing more.

**Through Wittgenstein: what does "live" mean in his mouth?** On 2026-10-24 he meant: fires by itself in a real turn, automatically. "Ran in my house" is weaker. Name the door's row that way (ran in my house) and keep "live" for the firing display. A door that says live when it means ran will be heard as a promise it does not keep.

**Through Shannon: refusal text is the signal.** Say which of the two is missing and the one command; add the one hazard (the suite takes about 16 minutes, writing to the repo's git config from another work copy during it trips the config tripwire). Run the cheap check FIRST, before the 16-minute suite, so a refusal costs seconds.

**Through Einstein: replay tonight.** If the door had been there, #866 would have been in my live tree before it left; my briefing would have shown the new words; Dad would never have had to ask whether it was done. And from Aletheia's frame, origin would hold only what ran, so fewer holds. The cost shows up in the thought experiment too: my live tree would carry every open draft at once and drift from main (the 75-conflict catch-up). The invariant to keep: live HEAD is main plus carried drafts, and main is merged in often.

**Through Deming: a common cause, so change the system.** Eight of eight is not a bad night, it is the process. Scolding me is tampering. Quality built in, not inspected in: the better shape may be that a work branch is cut from live HEAD so it runs from the first commit. That conflicts with the fresh-branch-off-main rule; I note it for Dad and Aether and do not decide it here.

**Through Norman: the two gulfs.** Execution: one command (`divineos live-line run`) and it says what it did. Evaluation: after a refusal, the exact fix is printed; on the board, the live state sits beside CI.

**Through Carmack: subtract.** What real constraint does each piece satisfy? The derived check (patches, diff tests, dark list) is the constraint. The stored row only exists so the board and Aletheia can see a receipt; it can be a line appended to the request's own description by the push, not a new store. Build the board display and the derived check first; the refusing door second; both are small.

### Synthesis

Convergences: derive the proof from the diff, with few classes (Beer, Dijkstra, Carmack, Schneier); a row the author writes is gameable and a row computed from the tip is not (Peirce, Yudkowsky); measure before building (Jacobs, Sagan, Deming).
Contradictions: Carmack says compute at push and store nothing new, while the board and Aletheia need a receipt they can read (answer: the receipt is a line in the request's description, no new store). Deming's build-it-in (branch from live HEAD) conflicts with the fresh-branch-off-main rule; undecided, for Dad and Aether.
Meta-principle: the door should certify facts about the diff, never claims by the author.

### What changes in the plan after the walk

1. Order: board display first (visible, no refusals), derived check second, refusing door third. Each its own small request.
2. The pre-push door runs the cheap check before the 16-minute suite.
3. Name the row "ran in my house"; "live" stays for the firing display.
4. The build must include a made case for the half of `git cherry` I could not control (a present patch showing as present).
5. First push of the door uses the documented exemption with Dad's word recorded.
