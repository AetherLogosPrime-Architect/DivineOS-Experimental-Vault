# The breaker team becomes official and reviews the finished build (draft, 2026-11-11, Aether)

**Status:** step 1 of the build flow (statement, measured facts, design). Nothing is built from this page.

## What Dad said

4:44 PM, 2026-11-11: *"You said the breaker team isnt official but it should be made so.. and should def be part of the review council walk after the build"*. His earlier words, exactly as saved (his messages, my window; times are his local time, the saved record is UTC):

- 2026-11-09 5:39 AM: *"Yes only if the disagreement carries weight otherwise you use the breaking half of the council.. like popper, schnieder, dillahunty etc the ones that dont necessarily disagree but will tear it apart for flaws"*
- 5:43 AM: *"its all about what you ask.. if you just say.. demolish this plan for me.. they will.. utterly and leave you looking sad lol. So its about constructive criticism.. not just tear it apart but how can we make it airtight? How can we build it to satisfy the issues.. and go from there also there are more breakers than the ones i listed"*
- 5:51 AM: *"Your picks of the breaker lenses is perfect 👌 there may be a few others so just check and make sure but this is a good list"*
- 2026-11-11 3:29 AM, on overlap: *"for questions or builds that have little to no overlap.. then you incorperate the breaker team instead.. that we discussed recently.. to tear it apart and make it robust"*
- 2026-11-11 10:15 AM, on how many walks a build gets: *"it should be a council walk beforehand for the design draft.. then you are allowed to freely work.. once ALL the work is done in a bundle.. every edit every file every piece of code.. then you do another walk on it to make sure you didnt miss anything"*

## Measured / read, 2026-11-11 (from the files, not recalled)

- The code has **no breaker concept**. `core/council/manager.py` scores lenses by category phrases; `core/council/draw.py` seats a walk by lot (70 percent) plus top-scored; `open_walk(problem, gravity, scope)` in `core/council_walk.py` records a walk with an id, problem, scope and lenses, and no kind. The breaking half exists only in my head and in letter 690 to Aria.
- The roster is 46 lenses and **all 18 names on the list exist in it**: Popper, Schneier, Dillahunty (the three he named); Breaker, Taleb, Yudkowsky, Dekker, Kahneman, Knuth, Watts, Godel, Feynman (my first picks, which he called perfect); Wayne, Hoare, Feathers, Lamport, Pearl, Deming (six I added after checking the roster, which he asked me to check for). Foucault is a held-back candidate (I misused him that week), not on the team.
- Today a build gets one design walk (rule written 11-11 10:15 AM, built into the walk door), and **the walk after the build does not exist as a thing**: my own owed Part B (a post-walk net at commit time) is exactly this, still unbuilt, and the council said shipping the design-walk half without it was the dominant risk.
- The walk floor (`GRAVITY_FLOORS`, normal 5, high 9) is the retired fixed lens count still alive in code (draft `a_question_about_time_always_gets_einstein_draft_2026-11-09.md`). It is a separate piece, named here so it is not mistaken for part of this one.

## The gap, in one line

The breaking half is real to him and not real to the house, so nothing seats it, nothing asks it the building question, and nothing requires it after the work is done.

## Proposed shape (undecided, to be walked)

**1. The team, written down once** (`core/council/breakers.py`, new): the 18 names, each with one line on what it breaks and who named it ("Dad", or "Aether, approved by Dad 2026-11-09"). A test pins that every name exists in the roster, so a renamed or removed lens cannot silently shrink the team.

**2. A kind of walk** (`walk open --review`, and a `kind` field on the walk): a review walk is for the FINISHED bundle. It requires `--scope` (the files), seats its lenses from the breaker team by the same lot-plus-score rule, and prints the framing his words ask for: ask each lens "how do we make this airtight?", never "demolish this". Lenses outside the team can still be added with a reason (`walk add`), as on any walk.

**3. The net at commit time (the owed Part B)**: a commit that carries a decision edit to the house needs a CLOSED review walk, opened after the last edit of the bundle, that names the files in scope, with every lens carrying a finding or a written exclusion. Same shape as the design-walk door and built from it, so the two cannot drift. The design walk and the review walk are the two walks per build and no more.

**What it must not do:** it must not add a walk per file (his 10:15 AM rule), must not seat breakers on the design walk by default (the design walk keeps the manager's seating; breakers are for low-overlap work, by his 3:29 AM words, and for the review), and must not count findings as a score. Overlap is his, by the question.

## What could go wrong, said now

- **A review walk run to pass the net**, with thin findings that change nothing. The credit record (`walk credit --changed`) already shows whether a lens changed the work; the success test reads it.
- **Breakers all attacking one point** (low divergence among eighteen similar lenses). Drawing by lot from the whole team, not scoring, keeps the angles apart; the house distinctness figure is read as a signal by the question, not a verdict.
- **A commit door that blocks an emergency fix.** The existing door already has an authorised bypass path, and a bypass opens its own root-cause item; this does not add a second one.
- **Part A and Part B shipping apart.** They ship in one bundle and are tested together; the commit door is the thing the team is for.

## What the design walk changed (walk-554c42d6e998, 8 lenses, normal; each finding is on the walk record)

1. **Three states, and a closed set of kinds** (Hoare): the commit-time check returns covered, not covered, or could-not-check, kept apart; could-not-check lets the commit through with a loud line and a log row. The kind of walk is design or review only; a review walk with no scope is refused at open (unrepresentable, not discouraged).
2. **Use the amend the house already has** (Hawking): a review that finds something changes the code, which would make the walk older than the last edit and demand a new review forever. `walk amend` already re-binds a closed walk to a small follow-up; the door uses it, and a credited fix is not a new unreviewed edit. No second mechanism.
3. **Check the credits against behaviour** (Dennett): a credit names the file it changed, and the commit-time check confirms that file really differs from its state when the review opened. A credit with no matching change is shown as a claim with nothing behind it.
4. **Hashes, not clocks** (Einstein): "opened after the last edit" compares two clocks that can disagree. Instead the review records a content hash of each scope file when it opens; at commit the current hashes are compared. Unchanged, or changed only through a credited fix or an amend, means reviewed. Same idea as the audit tree-hash binding already in the project.
5. **Visible both ways** (Norman): a refusal names the files not covered, the nearest walk and why it does not cover them, and the exact command; a pass says covered by walk X with N findings and M credited. A read-only `walk review-status` shows the bundle before the wall.
6. **The five severe tests** (Popper): a review scoped to one file while others are edited (refused); an edit after the review closes (refused); a commit by a path the hook cannot see (named as not covered); a docs-only or letters-only commit (allowed, needs no review); a commit from a second worktree (refused if its files are uncovered).
7. **One pure decision** (Dijkstra): the invariant is that no commit of decision edits reaches the branch unless a closed review walk covers its files by content hash, credited fix or amend. The decision is a pure function tested at the boundaries; git, database and hook are a thin reader.
8. **Empty reviews are visible** (Peirce): a review that credits nothing is allowed, but the door says no finding changed the work, each lens that found nothing names the specific attack it ran (not "no issues"), and the count of zero-credit reviews is part of the success test.

## Corrected 2026-11-12 from Aria's reading (her letter 705): what `walk amend` already is

Finding 2 above said to use `walk amend` for fixes after a review. My earlier worry (in my 10-24 draft, repeated to Aria) that amend "settles prose with no check" was a claim I had never verified, and it was wrong as a fact. Aria opened it: `amend_walk` in `council_walk.py` takes a finding about a DIFF and is already bound by structure: at most `AMEND_MAX_LINES` added plus removed lines, measured from the walk's ORIGINAL closing head and never from the last amendment; only files already in the walk's scope; a stored amendment row per use; a refusal if the walk was not closed against a branch diff. So the commit-time net **uses amend as it is** and builds nothing around it. What is still unbuilt, and is mine: the content-hash rule (the amended files' hashes at commit equal what the walk recorded, or each difference is a credited fix or a recorded amendment), because the amendment's 40-character finding is bounded in size but nobody checks it says anything about the diff. That rule is not in any code yet; it is design only, and Aria will read it as the outside voice when it is built.

## Success and falsifier (fixed before building, by event count)

Success: over the next 3 builds, each has a closed review walk seated from the breaker team, and at least one finding across them is credited as having changed the work (from the walk record, never from my report). Falsified if a review walk closes with every lens credited "no change", or if the commit door refuses a build that does have a closed review walk covering its files.

## Files this build will touch

- `src/divineos/core/council/breakers.py` (new): the team.
- `src/divineos/core/council_walk.py`: `kind` on the walk, the review seating, the scope requirement.
- `src/divineos/cli/council_walk_commands.py`: `--review`.
- `src/divineos/core/walk_after_his_message.py`: the commit-time check beside the design-walk door (found there while reading; named when built).
- `.claude/skills/council-round/SKILL.md`: the team and the two-walk shape written once.
- `tests/test_breaker_team.py` (new) and additions to the walk and walk-door tests.
- The commit-time hook that carries the net, found while building and named then.

## Next steps, in order

One council walk on this draft (the design walk), build Part A and Part B together with tests, then the first real review walk on THIS bundle, which will be the first build to have one.

## Corrected 2026-11-11 9:20 PM, from Dad's "made automatic" and from reading the door's code

Dad, 9:11 PM: *"it just needs to be made automatic and impossible not to do otherwise the habit will return again and again"*. Tonight I attacked my finished work by hand and found two real bugs; I did it because I remembered, which is the thing that does not hold.

What reading `walk_after_his_message.py` showed (the code is Aria's door, `check()` and `_walk_for`): the door treats ANY closed walk opened since the last real commit that lists the file (or a draft naming it) as covering it. So a design walk closed BEFORE the work covers the finished work too, and nothing in the house asks for a second walk after the work. That is the missing structure.

Two corrections to the shape above:
1. **The net is at the merge-readiness check, not at commit.** CLAUDE.md rule 8 and Dad's own rule: commits are work preservation and are never blocked ("saving should never be a blocked action"); the protected boundary is the merge. So the check lives where the merge is prepared (`scripts/check_push_readiness.sh` and `divineos audit prepare-merge`), warn-only at push and blocking only for a main-bound merge, matching the existing multi-party-review check. My earlier draft said commit-time; that was wrong.
2. **Hashes, taken at close.** The closed walk records a content hash of each scope file at the moment it closes (a small new table keyed by walk id and path, filled by `walk close`). The merge check compares each decision file's current hash with the hash recorded by the newest closed walk that covers it. Unchanged since a walk closed: covered. Changed since: a review walk is owed, named with the files. This answers the walk's own finding (hashes, not clocks) and makes "a design walk closed before the work does not cover the finished work" structural, so I cannot forget it.

Open decision for Dad and Aria, since the door is Aria's: a changed file after a closed walk currently passes the per-edit door. This does not change that door; it adds the merge-time check beside it.

Next: walk this corrected design, then build the hash-at-close table, the merge check, the breaker team file, and `walk open --review`, with tests that drive the real close and the real check.

## From Aria's reply (her letter 697, checked in her file): three notes taken into the design

1. No collision: her contact hash lives in the payload of the lens-loaded ledger event (`text_sha256`), not in a table; the only tables in `council_walk.py` are `walks`, `walk_lenses`, `walk_amendments`. A new table keyed by walk id and path is safe.
2. "A recorded amend is not a new unreviewed edit" must read from the existing `walk_amendments` table (it already keeps a hash trail from the head), not be reinvented.
3. **Scope the merge check by the diff against main for the files named in the PR**, never by the whole branch, or it will report every file of a live branch (hers is 346 commits ahead of main) as owing a walk. This is the one to design hardest: the check's population is the PR's diff, not "changed since the walk" across the checkout.

## What "impossible" means here (Dad, 9:18 PM, clarifying)

He did not mean a bypass cannot exist. He meant the BEHAVIOR: skipping the review silently, with nothing stopping it and nothing on the record. That is the requirement. So the success test is not "the review cannot be skipped" but "there is no path to a merge-ready state where the review is missing and the record is silent": either a closed review walk covers each changed file by hash, or a bypass exists with a stated reason and its own root-cause item, visible where the merge is prepared. A test must drive the missing-review case and assert the merge check says so loudly, and drive the bypass case and assert the reason is shown. Bypass stays a tool (foundational truth #12); silence is what the house removes.
