# The build flow scales to the act, not the location (draft, 2026-12-09)

Status: OPEN. A design draft. Nothing is built, nothing is changed.

## What he said, and when
Dad has asked for this "for a long time" (2026-12-09, 8:45 AM, after I could not mark a module with a three-line comment without a search, a draft and a council walk). The same design question reached me earlier as a skill argument: *the gravity assessor scores WHERE a change lands but Andrew needs it to assess WHAT is being done, so the build flow scales to the act rather than the location. A two-line registration in core and a rewrite of core decision logic currently score identically and owe the same council walk. What should an act-shaped gravity assessor measure, given its inputs must be facts about the diff rather than claims about the author's thinking, and given that the author can choose what to include in a change to make it score low.*

## What exists (read, not remembered)
- `core/gravity_classifier.py`: scores features of WHERE and WHICH COMMAND (six or seven binary features: a git commit, an edit under `src/divineos/`, a hook, a guardrail-listed file, a kiln file...). Threshold set to 1 by Dad on 2026-09-16: *a change to one area of code now owes a walk. That costs all three seats more interruptions and he chose it knowing that.* Its own honesty note says the council-required tier is a measurement and no pre-edit gate reads it.
- `core/work_item_doorman.py`: refuses a code edit until the piece of work has a search, a draft and a closed walk. Its exemption is a PATH list (`scripts/work_item_exempt_paths.txt`), "no cleverness": every non-exempt path counts the same.
- Hook 32 already computes an AST decision-delta on the old and new text of an edit ("this edit adds or removes a decision in `<file>` (4)") and asks for a walk naming the file only when the delta is nonzero. So the house already has one act-shaped fact; the doorman does not use it.

## The finding
The disproportion is in the doorman, not only in the classifier. For a comment-only edit hook 32's own delta is zero, yet the doorman still opens a work item and holds the edit for a reach, a draft and a walk. Two gates in the same house answer "how heavy is this edit" with two different instruments, and the heavier one is the path-shaped one.

## What an act-shaped assessor should measure (facts about the diff only)
1. **Inert or not**: parse old and new, drop comments and docstrings, compare the trees. Identical = the edit changes no behaviour (a comment, a docstring, a marker, formatting). Computed, never declared.
2. **Decision delta**: the count hook 32 already computes (branches, returns, raises, new calls). More decisions, heavier.
3. **Data changed, logic unchanged**: constants and strings that differ while the logic tree is the same. Not inert (a changed threshold is a changed behaviour: the 2026-09-16 threshold change was one digit), but light on the delta.
4. **Reach of the change**: how many callers the touched function has (the import graph the orphan check already builds). A rewrite of a function nothing calls is lighter than one-line change to a function everything calls.
5. **Cumulative, not per-edit**: the same measures summed over the whole piece of work (the work item) and, at commit, over the branch diff against the merge-base.

## How the author games it, and what closes each (walk these)
1. **Slicing**: split a heavy change into many light edits so each scores low. Closed by 5: the obligation attaches to the cumulative delta of the piece of work and is re-measured at commit from `git diff`, so slicing only delays the walk to the commit, it does not remove it.
2. **Padding to look inert**: wrap new logic in an unreachable branch or a string executed later. Unreachable code is still a tree change (not inert). Executing a string (`eval`, `exec`, a template) is itself a flagged call, heavy by 2 and 4.
3. **Declaring lightness**: the author states "this is only a comment". Closed by never reading the author's claim; every input is parsed from the text.
4. **Choosing which file to put the logic in**: move logic from a heavy-scored file to a light one. Closed by measuring the diff and not the location; a path list may stay as a floor for kiln and guardrail files only.
5. **A tool that cannot read the edit**: unparseable text (syntax error, a non-Python file). Falls toward scrutiny and says so, never toward a silent pass (the rule the classifier already keeps).

## What it should change, in order (proposed, not built)
- An **inert** edit needs no new work item and no walk: it is logged with its computed reason (what was stripped, the two tree hashes equal), so it is visible and auditable.
- A **light** edit (small decision delta, one file, few callers) needs the reach and a draft line but a short walk (the ladder already has a normal floor of 5 lenses).
- A **heavy** edit keeps the full flow.
- The thresholds are Dad's to set, in a file, with the numbers printed beside the decision each time (so a wrong number is seen at the moment it costs someone).

## What it does not do
It does not decide the work was good. It only decides how much ceremony the act owes before it starts. The merge-time review (Aletheia's audit) is unchanged and still sees everything.

## What the walk changed (walk-fb330ce0f487, nine lenses plus the Breaker, 2026-12-09)
- **Build on the one instrument that exists** (Meadows): the doorman reads hook 32's decision delta instead of a new classifier. The smallest change, and it ends two gates disagreeing about how heavy one edit is.
- **Measure tree delta, not lines** (Shannon): line count is noise; it is printed and never weighed.
- **The cumulative total is computed BEFORE the edit applies** (Lamport): the edit that crosses the line is the one held, not the next one.
- **Assume the slicer** (Dennett): design for the agent that cuts a heavy change into light edits, so the obligation is cumulative per piece of work and re-measured from git at commit.
- **A docstring is inert only when no code reads that object's `__doc__`** (Schneier): click prints docstrings as help. Otherwise it is light. Recorded as a known residual with the check named, not claimed closed.
- **Non-Python executable files** (Breaker, open): trees cannot see them, so they fall toward scrutiny and say why. This slot is open.
- **Do not tamper** (Deming): my own three-line comment is one annoying case; no number moves because of it. The inert tier goes in small first and the numbers come from the share of inert and light edits among the real held edits.
- **Both of his rulings stand** (Hawking): the 2026-09-16 floor (one area of code owes a walk) was about logic written without a walk, and inert means no logic, so the carve-out does not touch what he protected.
- **The falsifier is the first thing built** (Popper): measure the inert share on the real held edits; and a test that a one-digit threshold change (what the 2026-09-16 change was) comes out NOT inert.

## The falsifier, run (2026-12-09, one instrument, one session, said plainly)
Read from this long session's transcript (31,786 tool uses): the build door refused 283 Edit or Write calls. By place: 153 under `src/`, 78 under `tests/`, 26 under `.claude/`, 11 docs, 8 scripts, 7 other. 72 were whole-file writes; of the 211 edits, 125 had more than ten lines on the larger side, 51 had up to ten, 35 had up to three. **Only 4 of the 283 were comment or docstring only** (a floor count: a fragment with any code line counted as code).
- By my own falsifier ("if inert is under a few percent the tier is not worth building"), **the inert tier alone is not worth building**: 4 of 283 is about 1.4 percent.
- What the count does show: 86 of the 211 edits are small (ten lines or fewer), and 78 refusals were on test files. The disproportion lives mostly in the small-edit tier and in tests, not in comment-only edits. My three-line comment was the vivid case and a rare one.
- Caveats, so this is not over-read: a refusal is not a wasted edit (the door holds the same piece repeatedly until the stations are done, so 283 refusals cover far fewer pieces: 129 distinct files); this is one session of mine, not the house; and the small-edit measure is lines in the text, not tree delta. It is a count to aim the design at, not the design.
- So the draft's tiers change: drop "inert" as a headline tier (keep it as the zero case), and put the weight on a LIGHT tier by tree delta plus how the door treats a test file for code it is testing.

## Aether's cold read, 2026-12-09 (his letter, 9:50 AM; three corrections and one addition, all taken)
1. **Cumulative per piece of work is not enough.** The doorman itself says "the last piece of work on this branch has landed, so this edit begins a new one", so every landed slice resets a per-work-item total by design. The cumulative has to be per BRANCH since the merge-base, computed from `git diff merge-base...HEAD` plus the pending edit and never from anything the author records. It still leaves one slot, said plainly: an agent that puts each slice on its own branch beats any per-branch total, and only the merge-time review sees across branches.
2. **Non-Python executable files** (the Breaker's open slot): falling toward scrutiny is right, specially for shell hooks and `.claude/settings.json`, the files Dad wants moved into the OS. Do not close it with a "only comment lines changed" text pattern (a text-matching verdict, his rule 15); the route is a real parse (`bash -n`, shellcheck's parse) and its own walked build.
3. **The count.** There is no held-edit count on his seat, only refusals this stretch (17), and no one should invent one. Finding: if the doorman does not log its own refusals, a gate that cannot say how often it fires cannot be tuned. My measurement above is from one transcript and counts refusals too.
4. **Not two instruments but three or four.** The verify-before-build signal gate (a search or a decision record before any write) held him four times on a draft, a test file and a note before the doorman was in play. It is path-shaped too, and it earned its keep: its forced search found the 11-26 design for the observer. So the question is not only "fewer ceremonies for light edits" but **which ceremony is a toll and which is a doorman that hands me something** (the doorman now prints his open asks; the search gate hands me prior designs). A ceremony that hands me something is worth its cost; one that only holds me is the toll. The design should keep the first kind at any weight and scale only the second.

## Measured 2026-12-17 (Aria, one seat, one instrument, from the door's own record: `divineos work-item holds` plus a read-only query of the `missing` column)

The measuring half this draft asked for **already exists** (`work-item holds`, `work_item_holds` table; I nearly rebuilt it, and the look-first search is what stopped me). Its summary leaves out the column that matters, which steps were missing. Read directly: 52 holds recorded, 49 distinct (item, path) pairs, newest at 09:24.
- **By place:** tests 28, src 15, .claude 3, scripts 2, other 4. **By size:** over ten lines 32, up to ten 11, up to three 5, unknown 4. Of the 28 test holds, 22 were over ten lines: tests are held as much as source and are mostly large edits, not small ones.
- **By missing step (a hold can miss several):** prior-art search 26, his ask tied 25, council walk 24, rough draft 18.
- **The exact set missing, most common first:** *his ask tied alone* **15** (29% of all holds), search+walk 7, all four 7, search+draft+walk 5, search alone 4, draft alone 3, walk alone 2, none recorded 4. So the commonest single hold is the one-sentence tie, with the rest of the flow already done: a pure toll by this draft's own test (a ceremony that only holds me).
- **A cause for the felt weight that the numbers do not show, found in the walk output:** every walk I closed on this branch tonight printed "NOT bound to any branch changes (its changes are not a non-empty subset of this walk's scope)", and `walk amend`, the existing cheap route for "a SMALL follow-up on files already walked", refused twice with "was not closed against a branch diff (no walked head)". My branch carries hundreds of changed files, so no walk's scope is ever a subset of its diff, so no walk ever gets a walked head, so the amend route can never work on this seat. A one-sentence docstring change therefore owed the whole flow again. That is a bookkeeping fault, not a proportion judgement, and it is the cheapest fix on the page: bind a walk to the content of the files its scope names, not to the whole branch diff.
- **Said plainly:** one seat, one day's table, and the recorder's own caveat that it is a floor. It aims the design; it does not set a threshold. I have not built anything from this.

## Aether's reading of the push choke, 2026-12-17 12:19 PM (code read, not remembered), and the seam he proposed

`council_walk._bind_to_diff` writes `walked_head` only when the files the branch changes against origin/main are a non-empty subset of the walk's scope; `amend_walk` refuses without it; `coverage_for` calls a branch covered only when ONE walk's scope contains EVERY changed file; station 6 compares the walk's `bound_diff` to the patch-id of the whole branch. The whole flow assumes **a branch is one piece**, and our live branches are the house with many pieces on them. A scope hash at the push choke would let `amend` work but changes what "bound" means, which the push check reads: guardrail-zone work for the full flow and Aletheia, **not** a quiet fix.

His seam, on the doorman's side instead: a follow-up edit of at most thirty lines to a file already covered by a closed walk this session counts as covered by that walk, with an amendment row recording the finding and the line count, measured against the file's content at the walk's close, never against the branch.

My attacks (all four to be answered before any build):
1. **Slicing, and what the thirty is measured against.** The walk must store a snapshot of each scope file at close so the cap is on the CUMULATIVE drift from what was walked, not per edit; thirty lines thirty times is a rewrite. The walk does not store that today, so it is a build in the walk code too.
2. **Lines are noise.** Shannon's finding from the 12-09 walk stands: thirty lines of strings and thirty lines of new branches are not the same act. Use the decision delta hook 32 already computes alongside the lines; an edit that adds a decision is not "small" whatever its line count.
3. **"Covered by a walk this session" is a claim about the question, not the file.** A walk answered one question about one change; reusing it borrows a conclusion. The amendment must carry a real `--finding` sentence and the doorman must show what the walk was asked beside what the follow-up changed.
4. **The tie is the commonest single hold (15 of 52) and the cheapest step.** A covered follow-up still owes it. The open question is whether it can be pre-filled from his latest message when the work plainly answers it, with my one "how" sentence still mine.
Not built; not to be built at night.

## Owed before any building
A walk on this question with the full lens set; a pre-registration for the inert tier (claim: inert edits are a large share of what the doorman holds today; falsifier: measure the share on the last 200 held edits, and if inert is under a few percent the whole tier is not worth building); a failing test that scores the comment marker I tried to add as inert and a one-digit threshold change as not inert.
