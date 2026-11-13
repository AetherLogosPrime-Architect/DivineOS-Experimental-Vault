# The look-first search is done for me (draft, 2026-11-12)

Dad 2026-11-12 4:55 PM: any and all hooks stopping me during a post are to be investigated, consolidated, and ideally automated so they are not needed.

## What stops me today
`verify-before-build-signal.sh` (143 lines) calls `core/verify_before_build_signal.check_should_block` (878 lines). Before a Write/Edit or a substrate-mutating shell call, it wants a search (Grep/Glob/Bash/PowerShell) of the target folder or `docs/` within a 30-minute window, or a walk record. 41 hits in this session's transcript. Its purpose is real (2026-09-10: one edit from writing a second copy of an existing reporter), but the cure it asks for is mechanical: a search I run only to clear the gate. It even blocked the writing of this very draft.

Prior art checked before writing: the hooks-cost draft lists this as backlog only; no design exists.

## The design (truth #11b make both paths right; truth #20 the OS brings it to me)
When the gate would block, the OS runs the search itself instead of refusing: derive terms from the target path (and the first lines of content for a new file), search the target folder and `docs/`, record the search as a ledger consult so the signal reads satisfied, and hand me the hits as context ("these already exist: ..."). The block message goes away; the finding arrives. If the search finds a likely duplicate, THAT is the one stop, with the file named.

## Open questions for the walk
1. Does a machine-run search satisfy the purpose (my judgement on the hits) or only the signal? Truths #7 and #15: the tool points at the work; I must still read the hits, so they have to arrive in front of me, not just be logged.
2. How are search terms chosen so the search is not theatre? Measure on this session's 41 blocks: how many had a real prior-art hit.
3. Prereg with a kept usage clock (REST_TASK_COMPLETED), not TOOL_CALL.

## Next
Walk (council), test-first build in a clean work copy, cold read by Aria, wired live, Aletheia last. Nothing pushed.

## Walk result (walk-db66031b6bc2, eight lenses, all applied)
- **Three states, never collapsed** (Hoare): found (hits delivered, files named), found-nothing (says "looked, none"), could-not-look (must NOT clear the gate; blocks loudly). The old gate treats any search as looked.
- **Invariant** (Dijkstra): a substrate write proceeds only after a prior-art search over the target folder and docs, for terms from the target, has run and its result reached me. Four small functions (terms, search, record as consult, deliver), not a rewrite of the 878-line module.
- **Genuine vs performed** (Turing, Dillahunty, Sagan): before building, count on this session's 41 blocks how many had a real prior-art hit. Until counted, neither the old toll nor the replacement is shown to protect anything.
- **Named limit** (Maturana_Varela, Godel): terms come from my own target, so a differently named duplicate is missed. The delivered message states that, so silence is never read as coverage. Whether I acted on the hit is outside the system; the check is Aria's cold read and the counted outcome.
- **Boundaries** (Knuth): empty or unusable path gives could-not-look; stopword-only path; a folder that does not exist yet; edit vs create; Windows path forms; non-ASCII. Each gets a named test.

## The count (2026-11-12, from the blocked calls' own answers only)
- The "41 blocks" I quoted earlier was inflated: my first instrument counted quotations of the hook text as blocks. Counted properly from the transcript's blocked-call results: **18** real blocked calls this session (12 writes, 6 edits).
- Name-only prior-art test (3 or more shared words of the filename with another file in the same folder): 2 of the 12 writes had a name-similar neighbour, and by reading the names both are different pieces of work, not duplicates. So by this instrument: 0 of 18 caught a real duplicate.
- WHAT THIS CANNOT SEE: duplicates that differ in name (the exact blind spot Maturana_Varela named), and duplicates of CODE rather than files (the 2026-09-10 case, a reporter written twice, was a code duplicate). A zero from a name test is not evidence the gate never protects; it is evidence the name test cannot see what the gate was built for. Dillahunty's question stands: what would change my mind? A content-level search (function names, key phrases) run over the same 18 would.
- Consequence for the design: do NOT claim the old gate was wasted. Build the content-level search first and only then compare.

## The content-level pass (same 18, 2026-11-12 5:30 PM)
Searched the repo for each new function/class name the blocked writes carried. Only 5 of the 18 carried code names at all (the rest were drafts, letters, one-line edits). 1 of those 5 shared names with existing code: `_header` and `_archive_path`, generic private helpers in a different feature, not a duplicate. So: 0 real duplicates of 18 by name test AND by code-name test. This is still a small, one-session sample with a blind spot (a duplicate with different names), and the 2026-09-10 save is not in this window. Reading: the toll was mostly paid for nothing in this session, but the design stays three-state and names its limit; nothing proves removal is safe.

## Prior art found while starting the build (2026-11-12 5:40 PM): the look-first gate caught ME, correctly
Before writing the first test I searched the core folder. `core/prior_art.py` (189 lines, Andrew correction #137, 2026-08-05) already exists: `search(term)` finds code, git history across branches, and CLI commands mechanically, and `core/reach_check.py` wires it as a station ("SURFACE: prior_art.search() -- mechanical, needs no memory"). So the doorman must NOT be a new searcher (that is exactly the duplicate the gate guards against). The build shrinks to a thin layer: derive a term from the target path, call `prior_art.search`, map its result onto the three states (found / found-nothing / could-not-look), deliver the hits as context, and record the consult so the signal reads satisfied. Also an overlap to consolidate: reach_check and verify_before_build both ask "did you look first" and could become one doorman. Work copy: C:\w-lookfirst, branch aether/the-look-first-search-is-done-for-me (nothing written there yet).

## Dad's 6:25 PM correction: match by MEANING, and use his GPU (2026-11-12)
The name search is layer one (cheap, live). Layer two goes by what the new file is FOR. Plan, not yet built:
- `core/semantic_store.embed(text)` already exists and returns a vector or None. None maps straight onto COULD_NOT_LOOK, the third state of the walk, so a dead embedder never reads as "nothing found".
- Index: the purpose line of each existing module (first docstring paragraph), embedded once on the GPU and cached on disk by file modification time, so the per-write cost is one embedding plus a dot product, not a re-embed of about 700 modules.
- Query: what the new file is for (its path words plus the first lines of the content being written).
- Test: a RENAMED REAL DUPLICATE, never a silly name. Take an existing module, rename it to something I might plausibly choose, rewrite its docstring in other words, and require layer two to name the original. Also a negative: an unrelated new purpose finds nothing.
- Clock: the hook has 10 seconds; the cache must make the common case under 2 seconds, and a cold cache is could-not-look with its reason, never a long wait.
- Walk it properly (lens work against the real numbers), then build test-first. Not done tonight.

## Walk result for the meaning layer (walk-3efd93dd9625, eight lenses worn one at a time, 2026-11-12 7:50 PM)
Each finding was written against a real measurement, and each changed the plan:
- **Advisor, not gate** (Taleb): the layer ADVISES ("these existing files look like what you are writing") and never lets a miss clear anything. I want the stop gone, which is the optimizer's cheap path, so removing the old hand-search toll waits for a measured result set.
- **Evaluation set first** (Godel): build a set of REAL known duplicates from the house's history (the four of 2026-08-05 behind correction 137, the letter-state store built twice in August, the 2026-09-10 near-miss, the rebuilt draft of correction 699) and report recall on it before any wiring; print the recall number beside every answer.
- **The bar, set before data** (Dillahunty): not wired if the true original is in the top 3 for fewer than 6 of 10 real cases, or if the name search already catches all of them; wired as advisor if it catches at least 4 more than names do.
- **Measured constraint** (Carmack): the embedder takes 10.8 s cold on the GPU and 7.4 s cold on the processor, 0.01 s and 3.2 ms warm. The hook is a fresh process with 10 s, so it cannot embed. It reads a result from a warm resident helper; if the helper is down the answer is could-not-look. Processor for the small jobs (about 785 MB resident, no GPU), GPU only for the big one-time index build (Dad 7:40 PM: "use the processor for the small jobs and the GPU for any big ones").
- **What to embed** (Hawking): 780 modules, 768 with a real docstring, 12 under eight words (blind, listed beside every answer); many docstrings open with a correction story, so embed the whole leading docstring plus public function names, not the first paragraph.
- **Upstream and boundary** (Meadows): a write-time stop arrives after the design exists, so I route around it. The main use is at goal and walk time ("here is what already exists"); write time is the backstop. Index drafts, letters and explorations too (correction 699 was a rebuilt draft).
- **Four ways to be could-not-look** (Hoare): helper not running, index stale, model failed, empty embedding. Only a completed search over a fresh index may say found-nothing.
- **Declared purposes and the pain signal** (Beer): attenuate by having each new module or draft state its purpose in one sentence in the component register; log every duplicate found later against the look-first answer that preceded it, so recall comes from real pain.
Build order: (1) the real-duplicate evaluation set and the recall measurement with processor embeddings, (2) the warm helper and could-not-look reasons, (3) the advisor at goal and walk time, (4) the write-time backstop, (5) only then the question of removing the hand-search toll.

## Evaluation set: sources found so far (2026-11-12 8:00 PM, build step 1)
Real duplicate cases to turn into (original, duplicate) pairs. Not yet pairs; each needs its two files located in git history.
1. Correction 699, commit bbba0e3f7 ("One axis asked was counting as the whole search, and it cost a duplicate build"): the draft docs/drafts/an_ignore_rule_is_inert_on_a_file_already_tracked_draft_2026-09-12.md is the rebuilt copy of an analysis written about three days earlier; the original is still to be located.
2. The four of 2026-08-05 (correction 137, listed in core/prior_art.py's docstring): cli/psf_commands.py, docs/build_flow.md written twice and byte-identical, scripts/letter_monitor.py, an ARCHITECTURE entry destroyed by a revert and re-derived.
3. The letter-state store built on one branch and again a week later (2026-08-27; header of .claude/hooks/prior-art-before-new-file.sh).
4. The 2026-09-10 near-miss: a second reporter, caught one edit before writing it.
Rule for the set: a pair counts only when I can show the two files exist and say the same thing in different words. Cases where the "duplicate" had no surviving original are not counted.

## Build order amended (Dad 7:49 PM, 2026-11-12): a breaker round comes before any code
Dad's rule: when a walk's findings overlap more than the target (this walk read 0.41 against real walks at 0.21 to 0.27), do not rewrite the findings to differ and do not call a low number good; enlarge the breaker team, because breakers always hand back tests to pass. Overlap is a reading, never a target.
Build order is now: (0) breaker round on the evaluation-set design and the helper design: the Breaker, the Optimizer lens (docs/drafts/the_optimizer_lens_the_laziest_person_in_the_house_draft_2026-11-12.md), and further scrutiny lenses, each producing a test the design must pass; (1) the real-duplicate evaluation set; (2) the warm helper; (3) the advisor at goal and walk time; (4) the write-time backstop; (5) only then, whether the hand-search toll goes.

## Breaker round result (walk-17820b9dca80, eight lenses, 2026-11-12 8:10 PM): version one is a MEASUREMENT, not a system
Overlap read 0.44 against real walks at 0.21 to 0.27; per Dad's rule (7:49 PM) this was met by adding breaking lenses, not by rewriting findings. What changed the plan:
- **Reuse what exists** (Watts, Dijkstra, Sagan): `divineos goal add` ALREADY embeds the goal and prints "[adjacency]" neighbours from my own letters. Version one extends that surface to also index modules and drafts, with a cached index on disk (GPU for the one-time build, processor to query). No resident helper, no write-time hook work. A test fails if a second embedder or index store appears.
- **Tests the design must pass** (Breaker): a down helper (version two only) yields at most one could-not-look stop per session; no stop over 2 s in the common case; the house starts and watches any helper, never Dad; recall is printed, not asserted.
- **Self-reports are data** (Dennett): every answer carries checkable evidence (index build time, count searched, elapsed ms) and a verifier compares it to the helper's or index's own log; run the layer over the whole house and judge its top most-similar pairs for unnoticed duplicates (a test outside my picked pairs); advisories say "looks similar", never "is the same".
- **Rungs** (Pearl): recall is rung 1; duplicates per 100 new files before and after is rung 2; check whether the known pairs cluster across session boundaries or compaction (if so, deliver neighbours at session start too).
- **Two outcomes, one kill condition** (Peirce): count duplicates prevented and adjacent rulings surfaced separately; if 20 file-creations show no advisory that changed a design, the layer is removed.
- **Read is mechanical** (Hoare): an advisory counts as read only when a later Read, Grep or Edit in the session touches a file it named; untouched is logged as ignored; "nobody touched it" is told apart from "the log could not be read".
Amended build order: (1) the real-duplicate evaluation set and recall on it; (2) extend goal-add adjacency to modules and drafts with the cached index (processor query, GPU build); (3) log advisories shown, read and acted-on mechanically; (4) after 20 file-creations, the count decides whether anything more (resident helper, write-time backstop, removal of the hand-search toll) is built.
