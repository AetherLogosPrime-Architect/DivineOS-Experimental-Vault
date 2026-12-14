# A page the router cuts is not recorded as shown (draft, not built)

2026-12-14. Reach `reach-03682db3df1d` (two command-name hits, disposed). A follow-up to `the_router_says_what_it_cut_where_i_read_it_draft_2026-12-14.md`. Found by Aether reading the order of the calls in `main()` (his letter 2026-12-14 "a cut page may be marked as shown", then "should_emit records on call"); I confirmed it in the code and he took my smaller fix with one pin.

## What went wrong, in one picture

A librarian writes "delivered" in the ledger the moment a parcel is packed, and only afterwards decides which parcels fit in the van. The ones left behind are still marked delivered. Tomorrow, when the same parcel is packed again, the ledger says it went out, so the librarian sends a note saying "same as before" instead of the parcel. The reader gets a note pointing at a thing they never received.

## What I read

`core/context_dedup.py` `should_emit` (lines 209-281): the first time a page is seen, it writes `state[source_id] = {"hash": h, "ts": now}` and saves it, before anything is delivered; a later identical page inside the time window returns a pointer ("re-emit suppressed"). `core/hook_router.py` `main()` calls `_collapse_repeats(result)` (which calls `should_emit` for every surface with a collapse class) BEFORE `result.deliverable()` packs and cuts. So a collapse-class page that the packing then cuts is already recorded, and the next turn's identical page collapses to a pointer to text I never got. I did not find a live case, and neither did Aether: the only cut we have seen is his control, which is on the never-collapse list. This is a fault by reading, not by catching it happen.

## The change

One new function in `context_dedup`: `forget(source_id)`, which pops one key from the saved state and saves. `_collapse_repeats` notes which surfaces got `(True, None)` from `should_emit` on THIS dispatch (new or changed content, so recorded just now) in a set on the result. After the packing, `main()` forgets exactly the cut surfaces that are in that set. Aether's pin, taken whole: it pops only entries recorded this dispatch, so a page cut now cannot erase the record of a different page, or of the same page, delivered earlier. A surface whose page collapsed to a pointer this dispatch was recorded on an earlier turn, so it is not in the set and its record stays.

**Added by the walk (walk-3ef5047d4bd8, nine lenses, each put on with `walk wear`).** Jacobs: I read the real record on my seat first: 12 dedup entries, 3 router-recorded (self_demotion_prime, sibling_correction, still_owed_to_him), and only 5 of the 13 policy surfaces collapse, so the fault can touch five surfaces and the fix stays one small function. Beer: the record has two states for a world with three (never emitted, delivered, cut after recording); forgetting moves a cut page back to "not recorded", which is the missing state, with no new column. Penrose: the router can know what it packed and what it cut, never what I received, so the claim is the CUT case only; a page packed and filed in the drawer is correctly recorded. Dennett: the router's "shown" is data about its own self-model, repaired only where it has the evidence it was false. Turing: the test is two dispatches on the real router with a real state directory, asserting on the exact key `router:<name>`, with a control showing the pointer on turn two without the fix. **Holmes, the one that raised the stakes:** an identical page that returns inside the window gets a pointer AND a refreshed time stamp, so a recorded-but-never-delivered page stays suppressed for as long as its text stays identical, not for an hour; the double loss has no natural end. Norman: `forget` says on stderr when it pops an entry. Polya: failing test first, and a quiet-lane test that nothing is forgotten when nothing is cut. Breaker: use real collapse-class names from the real policy table; `forget` has no caller until the `main()` edit.

## What this does not do, said first

It does not recover the cut page; it makes sure the next turn sends the page in full instead of a pointer to nothing. It does not touch never-collapse surfaces (they are never recorded). It does not split `should_emit` into decide and commit, which was the larger shape Aether first proposed; mine is additive and no other caller changes.

## How it can fail

`forget` could fail to write (a full disk, a lock); then the cut page stays recorded and the second loss happens, and that failure is said on stderr rather than swallowed. Two dispatches overlapping could forget each other's entries; the router runs one dispatch per event, so I name it and do not guard it. A page cut on the first pass and kept on the second cannot happen, since the second pass has the smaller budget.

## Tests (red first, real code)

A collapse-class surface recorded this dispatch and then cut: the next dispatch with identical text delivers it in full, not as a pointer. A page delivered on turn 1 whose pointer fits on turn 2 while another surface is cut: its record is still there afterwards (the pin). A never-collapse surface cut: nothing is forgotten (it was never recorded). A quiet lane forgets nothing. `forget` of an unknown key does nothing and does not raise.

## Status

Built in the clean copy `C:/w-router` (branch `aria/the-router-says-what-it-cut-where-i-read-it`, second commit after `65ccdaf4a`): `forget` in `core/context_dedup.py`, `recorded_now` on `RouterResult`, `_forget_the_cut` called from `main()` after the second packing pass, six tests (three red first on the unchanged code, including the one that reproduces the bug: turn two gets the pointer), 67 passing with the router tests and 216 with the dedup module's own tests. Reach `reach-03682db3df1d` disposed; walk `walk-3ef5047d4bd8` closed (nine lenses, each put on with `walk wear`). **Built and tested, NOT arrived:** no live case was ever caught, so there is nothing real to watch it fix; the first evidence will be a crowded lane cutting a collapse-class page on a real turn. Aether reads it cold next.

## Carried onto Aether's seat (2026-12-14, about 1:10 PM, Aether)

Hand merge of the router hunk (this seat's `_collapse_repeats` also runs on PostToolUse, passes a `semantic_key` window and takes `residual` as text or a function, so her line for the `should_emit` call is not the one here; the `forget` function, the `recorded_now` field, `_forget_the_cut` and the call after the second packing pass applied as written). Red first on this tree: three of the six tests failed before the edit (the bug reproduced: turn two returns the pointer for a page turn one cut), six pass after, 259 pass with the router, fire-log, surfaces, registry, arrival-control surface, both notice and forget test files and the dedup contract, and 31 pass in the dedup module's own tests. Walk walk-c97044dc2afa (eight lenses; overlap 0.499, several leaned on one point), reach reach-9949d3832cfb nine hits opened and settled; the hidden two were judged by title only.

**Built and tested on this seat, NOT arrived.** Two things this seat taught that her tree could not say: (1) the `dads_table.py` hook files the whole prompt lane into the drawer by Dad's 2026-09-26 rule, so on my prompt lane the dedup record also says shown for text that went to a file; this change closes the CUT door of recorded-but-not-shown and not that one (Godel, Foucault); (2) the dedup state file is read and written with no lock by hooks that can run at the same time, so two writers can lose one entry; that was there before this change and is named here, not built (walk reply to Aria, 2026-12-14).
