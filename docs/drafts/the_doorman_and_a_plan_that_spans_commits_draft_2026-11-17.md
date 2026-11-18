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

## What I need from Aria before any build

Her walk on B's expiry and on whether the gate can read a draft's file list without a keyword pattern (it reads paths and the draft's own header, never phrases), and on whether D should refuse or only warn.
