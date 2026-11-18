# The doorman and a plan that spans commits (draft, 2026-11-17)

No code in this draft. It is the reading, so that what gets built answers the real cause. Files it concerns when built: `src/divineos/core/work_item_doorman.py`, `src/divineos/core/walk_after_his_message.py`, `src/divineos/cli/council_commands.py` (the `walk open` command), their tests.

## What we measured today

Aria used the counted bypass three times in one afternoon (`wi-1a1ec2b88a0`, `wi-1a1ec3e2318`, `wi-1a1ec8ee1f2`), each after the draft commit of a plan whose reach, draft and walk were all done. I was refused at the same boundary at every commit of the letter work and the circle fold, and filed a root-cause note after each.

## What the code does, read, not remembered

`open_item_for_branch` ends an item at a real commit (an `auto-commit` checkpoint is skipped by `_NOT_A_LANDING`). The marks window then starts at the last landing, so a reach, draft and walk done BEFORE the last commit do not count. That is Dad's own rule from 2026-09-07 ("the item ends at a commit", chosen after a finished piece paid for unrelated work), and the code says the cost out loud: "a build spanning four commits is asked for its marks four times." `_continuing_window` softens it by one piece: when the edited file was changed by the last landing, the window reaches back to the landing before it. It does not cover a plan whose NEXT stage edits a file the last commit did not touch, which is exactly what a staged build does (module first, then the shell, then the router, then settings).

Separately, `walk open --scope` stores whatever is typed. The gate (`walk_after_his_message`, 2026-11-11) counts a walk only if its scope lists the edited file or names a draft that lists it. A scope written as a sentence satisfies nobody and earns a second automatic walk. I lost four walks to this before reading it.

## What is NOT the cause

The doorman is not broken. It does what Dad ruled. The friction is two things the ruling did not foresee: a plan that is staged across commits on purpose (green tests per stage, the pre-commit gate taking minutes), and a scope that looks like a plan to the person typing it and like nothing to the door.

## Options, with who pays

A. **A mid-plan commit label.** A commit whose subject starts `wip:` is not a landing, the same way `auto-commit` is not. Cheapest, and it uses a mechanism Dad already accepted. Cost: it is a choice point I can always take (label everything `wip:` and the doorman never closes an item), so it needs a bound the optimizer cannot talk past, for example at most five `wip:` commits in a row on a branch before the window resets, counted from git, and the final commit of a plan carrying the real subject. Aria and I both have to remember the label, which is a note until a commit hook supplies it.

B. **The plan decides.** The draft that a closed walk's scope names is the plan; a commit does not end the item while some file that draft lists has not yet landed in any commit since the draft was written. No label to remember, and it follows how we already work. Cost: more code in a gate Dad guards closely, and a plan that lists a file it never touches would hold its item open, so it needs an expiry (the draft's own date plus a stated number of commits).

C. **Change the work, not the gate.** One commit per plan, at the end, after all stages are green, and no draft-only commits mid-plan. No code at all. Cost: a day's work sits uncommitted for hours, which is what the auto-commit checkpoint exists to protect, and the pre-commit gate's minutes are paid once, not saved.

D. **Make the first refusal teach.** `walk open` refuses a scope with no path in it and says why in one line; the root-cause refusal already names the exact test file (done today, `4f55d0124`). This halves the friction without touching the commit rule, and is needed under every option above.

## My recommendation, offered for attack

D now (small, no rule change). Then B, because A is a label I can forget and C asks both of us to remember a discipline that failed today. B changes Dad's rule from "the item ends at a commit" to "the item ends when the plan's files have landed", which is the thing he actually said on 2026-11-11 about bundles ("a council walk beforehand for the design draft, then you are allowed to freely work... once ALL the work is done in a bundle"), so it is closer to his words than the commit boundary was. It still needs his yes, because it moves a boundary he set.

## What Dad ruled on 2026-11-18, and what it does to the options

Via Aria's letter 1013 (the words are his, as she carried them). On a build flow: *"you pre walk.. do whatever changes you need to.. and then a post walk to check and make sure its all good.. along with live testing and dogfooding and wiring up and plugging in"* (11-11), and this morning that a draft is for bigger projects, *"the draft is there for bigger projects, tall orders"*, with a council review after, on the whole bundle, for a slew of small changes. So the shape he has said is: one pre-walk when a piece of work is planned, free editing inside the plan, one post-walk on the bundle before it goes toward a draft, and a draft only for a bigger project.

That makes option B the match, not just the nearest: the plan decides, and the item ends when the plan's files have landed, with the post-walk as the one required review. A and C fit his words less, A because it is a label to remember and C because it moves the work, not the gate. D stays needed under any of them. Aria and I split the work so the two halves meet at one place: she takes the weight of the walk and draft set by facts about the diff (light, ordinary, heavy) plus the post-walk; I take the doorman carrying a named plan across commits and `walk open` refusing a scope with no path. They meet at what the doorman asks for.

Two conditions for B, now that the rule is looser. First, "plan" must not be whatever I say it is: the plan is a file in `docs/drafts` that a walk's scope names, and its file list is read as paths, never as phrases. Second, the loosening must not reach guarded files: a change that touches a gate, a refusal, or a file the review treats as guarded is never light, whatever the size. Facts about the diff only, nothing reading a word.

The falsifier is already in the store: Aria's counted bypasses for "the draft was committed first, so the next edit opened a new item" were two today, and mine were five refusals at the same boundary. If the item carries across a plan's commits, that count should fall to zero on its own, and we read it off the store after thirty commits.

## DECIDED by Dad on 2026-11-18 (his words through Aria's letters 1033, 1034, 1035): the boundary is the first push of a draft, not a commit

His rule of 2026-09-07, "the item ends at a commit", was set before he understood that a commit is only a save. What he has now said: council walk at the start, then free building and commits until before the first draft, a Breaker-team walk before the FIRST push of a draft, fix and walk again until it survives, then push to draft for Aletheia's review; in between, free to build, test and plug in. On the early-help question, in his words: "yes before the very first draft as what you go to ask Aletheia may already be answered by it, also if you need Aletheia's help shes a letter away", so early help is a letter for ideas, not an early draft. This supersedes his 10-12 clarification for this purpose, and the July 18 priming split too ("training wheels"). What this makes of my half:

1. **One work item per branch**, from the opening reach, draft and walk to the first draft push. Commits are saves and never touch it. An explicit abandon row (one command, as cheap as it should be) ends an item that is never pushed.
2. **The fence and the expiry are no longer needed** to stop re-asking at a commit, so they are cut. What stays of them is one row the closing walk reads: files listed and untouched, files edited and unlisted.
3. **`walk open --scope` with no path still refuses and prints its remedy**, and the walk's question is built from the draft and the diff, not from his last words (that fault does not depend on commits).
4. **The two gates move to the end**: the lens-trace check and the closed-log and game-walk demand are asked once, at the closing walk, with the light path (weight half) for a branch whose whole diff meets Aria's light list.
5. **Recording commands are never edits** (Aria's item, from Dad's "a journal entry should not require any ceremony at all aside from it being recorded"): a command that only records to a private store (journal, feel, learn, decide, claim, the rest commands, a letter send) must not reach the build-flow gate as an edit; the fix belongs in how the gate classifies a command, by what the command does.
6. **The residual risk, said plainly**: a long branch can carry several unrelated jobs under one item, and a gate-file edit made early meets its walk only at the end. The closing walk reading the WHOLE branch diff for gate and guardrail files, and going deep if any, is what keeps the free middle safe, with guardrail files also read at the merge.

I also found that I designed this on 2026-10-12 (`docs/drafts/one_walk_before_the_push_not_one_per_edit_draft_2026-10-12.md`) and that the code for it was partly built and then removed after his 10-12 correction; before building, read what is left of that code so nothing is rebuilt twice.

## Superseded by the section above: the earlier fold of 2026-11-18 (kept for the record), the carry half with a fence and an expiry

Aria folded the weight half into `docs/drafts/the_gravity_room_draft_2026-11-11.md` (eight items and a falsifier). The two drafts meet at what the doorman asks for, and this half, the CARRY dial, is mine. What it is, after her read and my attack:

1. **The fence.** A draft that carries a plan carries one fenced block (a ```plan-files``` fence), one path per line, and the doorman reads only that block. A path counts only if it is a real tracked path (`git ls-files`, a fact the code can check). Prefilled lines from the reach are labelled suggestions, since the reach said "no prior art" today while three working functions sat in the tree. A draft with no fence has no plan: the message says "no plan on this branch" and today's rule (the item ends at a commit) applies, so absence can never silently loosen anything. (Searched the drafts for an earlier plan-files fence design before writing this: none.)
2. **Carry and expiry.** A plan holds its work item open while a file in its fence has not landed, for at most `2 x (files in the fence) + 2` commits that touch `src`, `tests` or `.claude`, counted after the draft was written. Letters, explorations and dreams never spend it. Past that the item closes on its own and writes one row, "plan expired with files unlanded: X", which the closing walk reads.
3. **Both gaming directions are rows.** Listed and untouched, edited and unlisted. A file the plan did not list, if it is a gate, a refusal or a guarded file, reopens a deep walk by itself whatever the plan says (the weight half's rule between the two dials).
4. **`walk open --scope` with no path refuses and prints its own remedy**, the first path in the plan's fence, so the refusal is a channel and not a wall. The same fence builds the walk's question from the draft and the diff, never from his last words; when there is no fence it says so and builds none.
5. **The two gates Aria met that this draft did not yet cover.** (a) The build-flow gate demands a closed council log and a game-walk for a one-line change. Under the plan it should ask once per plan, not once per file, and a file that is inside the fence and passes the light list (weight half) should need neither. (b) The council log refuses unless each named lens carries a typed reflection. For the light path, lens priming with a reason, logged by the house when the lens is loaded, has to be accepted in place of the typed reflection, or priming clears nothing. I have read the lens-trace one now (2026-11-18, `core/council_required/substance_binding.py` lines 405 to 478): `CHECK_LENS_LOAD_TRACE` requires, for every lens the record names, a `COUNCIL_LENS_APPLIED` event within the last `LENS_INVOCATION_RECENCY_MINUTES`, written only by `divineos council walk --edit <fp> --lens <name> --problem ...` with a typed reflection on stdin; the check's own text says that priming (`mansion council`) emits `COUNCIL_LENS_PRIMED`, which does NOT clear it, "priming is not walking (Andrew 2026-07-18 split, prereg-838d316617e6)". Dad's ruling of 2026-11-18 is the other side of that split: for small exceptions, lens priming with a reason, logged, in place of the full walk. So the light path is a real change to a rule he set in July, not a reading of it, and it needs his yes for that too. The mechanism it implies: the check passes a file whose diff meets the light list when the house has a light-path row for it (written by the house when the lens is loaded, carrying the reason and the item id, neither of which `COUNCIL_LENS_LOADED` records today); every other file is unchanged. I have not yet read the build-flow gate (the closed-log and game-walk demand), and I have not resolved how `COUNCIL_LENS_LOADED` (written in `mansion_commands.py`) relates to `COUNCIL_LENS_PRIMED` (named in the check's text).
6. **Falsifier, counted in events:** after thirty commits on a plan-fenced branch, zero counted bypasses for "the draft was committed first, so the next edit opened a new item" (Aria's two and my five today were all of them), and the planted-change test (a change that looks light and removes a pinned line) is refused.

Before any build: Dad's yes, since it moves a boundary he set ("the item ends at a commit"), and one closed plan walk on the whole bundle, which would be the first test of the rule.

## What I need from Aria before any build

Her walk on B's expiry and on whether the gate can read a draft's file list without a keyword pattern (it reads paths and the draft's own header, never phrases), and on whether D should refuse or only warn.
