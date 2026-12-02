# The must-read note for a check that did not run stops carrying a stopwatch reading

**Draft, 2026-12-02.** Status: DRAFT, NOT WALKED, NOT BUILT. Aria has not read it.
**Asked by:** Dad, 2026-12-02 morning: fix the gate that keeps spamming me. (He asked me to make the gate smarter the night before; the cause is found.)
**Prior art found by search:** `docs/drafts/the_router_writes_how_long_each_surface_took_draft_2026-11-28.md` (the timing log; a different piece, which keeps the numbers) and `docs/drafts/todays_gate_fires_in_order_each_one_names_its_missing_doorman_draft_2026-11-29.md` item 5 (names "a notice that informs without stopping" and the missing fix under it, not built).

## What is wrong today

When a Stop-time check cannot run, `_arm_must_read_for_errors` in `src/divineos/core/hook_router.py` writes a must-read note and the next command is blocked until I open it. The note's body is built from each failed check's raw error text. Three places in the router build that text:

- **overran:** `exceeded its time budget ({min(per_surface, remaining):g} s) and was left behind`. The number changes every call (0.901725 s, then 4.09541 s, and so on).
- **not reached:** `not run: the {event} doorbell was out of time ({total:g} s) before it reached this surface`. Stable.
- **raised:** `{type}: {value}`. The exception text; usually stable, sometimes not.

`require_read` stops a note from arming twice when its content is the same. Because the overran text carries a changing number, the content differs every time, so the same failure arms a new note every time. Observed: identical notes in a row differing only in that number, on record at 12:35 AM and 4:08 AM.

## The change

1. `SurfaceOutcome` gets a `kind` field set where it is created: `overran`, `not-reached`, or `raised`. The code that builds each outcome already knows which it is, so nothing is inferred from text.
2. The must-read note renders each overran or not-reached check from its name and its kind, in fixed sentences (for example "ran past its time budget and was left behind" and "was not reached: the doorbell ran out of time first"), with no number. The numbers stay where they already live: the router's stderr line, the `error` field, and the timing log. The `error` strings are NOT changed, because `tests/test_the_router_gives_every_surface_a_time_budget.py` (line 110) pins "out of time" in them.
3. A raised error keeps its real text, because an error message is information.
4. The same set of checks failing the same way now yields the same note, so `require_read` arms it once and stays quiet about it until the set changes.

## What the router's own log says (read 2026-12-02 about 11:50 AM; `~/.divineos/hook_fires.jsonl`, last 24 hours; the instrument was proven alive first by finding 119 errored rows)

About 451 Stop dispatches. The tail checks (`his_standing_verdict`, `letter_doorbell_alive`, `close_reach`, `compaction_reach`) were NOT REACHED in 16 of them, about 3.5%. I overstated it earlier when I said it was nearly all of them: I was counting the heavy turns I was living in, which is the wrong denominator. Any errored surface in a dispatch arms a note: `addressed_to_him` 19 errored, `own_words_link` 15, `repeated_reply` 7, `no_fix_claim` 6.

The cause under the nagging is one slow check. `own_words_link` has a median wait of **2.74 s**, a max of 6.08 s, far above any other (the next medians are 0.2 s). Prior art (`docs/drafts/memory_link_last_good_result_draft_2026-11-28.md`, line 44) says it is deliberately given a 6 s share and that its own fall-back is a separate small build. It runs BEFORE the tail, so when it overruns, the nine-second doorbell is spent before the tail is reached.

## The second change this suggests: run the slow search last

The execution order is the order surfaces are registered (in `core/hook_surfaces.py`; `core/hook_order.py` is only the order refusals are asked in, which I read and left alone). `own_words_link` never refuses and leaves text for the NEXT message, so nothing depends on it finishing first. If it runs after the cheap guards, a slow search can only delay itself, never starve a guard. This is Beer's and Meadows's point in this walk's terms: the expensive scanner must not sit in front of the cheap sensors. To verify before building: which file registers Stop surfaces in what order, and whether any test pins that order (search first).

## Verified before building (walk-e6142c7f6e64, closed; its distinctness was 0.45, near restatement, because most findings said verify first, so this section is the verifying)

1. `require_read` (`core/must_read.py`, line 177) makes the note's identity a SHA-256 of its full text, and a digest already read is not armed again (line 178). So the theory holds: a changing number is what makes the same failure look new.
2. In the last 24 hours the notes folder holds 16 notes for failed checks, but only **6 distinct sets** of failed surfaces, and within each set every note is identical once the number is ignored. So removing the number alone turns 16 notes a day into at most 6, one per set.
3. Four of those six sets include `own_words_link`; the other two are `addressed_to_him` or `repeated_reply` running long (each reaches 6 s at its worst). So running the slow search last removes most, not all, of the starvation; and a pure shortfall of time informing instead of arming (option B) would remove the rest. Decision from the numbers: build A first (stable note), then C (order), and decide B after counting what is left.

## BUILT (2026-12-02, about 12:30 PM; live in my checkout, uncommitted, not pushed; walks walk-e6142c7f6e64 and walk-329ada45d446 closed)

- `SurfaceOutcome.kind` (`overran`, `not-reached`, `raised`), set where the router builds each outcome; the note renders from sorted name and kind in fixed sentences; `error` strings unchanged. `src/divineos/core/hook_router.py`.
- `own_words_link` registered last at Stop, after the reach detectors, with the measured reason beside it. `src/divineos/core/hook_surfaces.py`.
- Tests first, red then green: `tests/test_the_must_read_note_carries_no_stopwatch.py` (6; four were red against the old router) and `tests/test_the_slow_memory_search_runs_after_the_cheap_guards_at_stop.py` (2; the order one red at position 20 against 12, then green). The router, surface, time-budget and registry tests (all that I ran) pass; mypy clean on both files; no conflict markers.
- Live check in this session: the PreToolUse note for `pre_tool_context` read "ran past its time budget and was left behind", with no number.
- Not caused by this change (the same tests fail in a clean copy of my line, `C:/w-aether-readme-trial`): `test_hook_order.py::test_every_registered_surface_has_a_row` (PreToolUse surfaces `pre_tool_use_gate` and one more have no row in the order table) and five in `test_own_words_link_settings.py` ("no clear defined for lane(s): writing").

**Baseline to compare against after a day (rerun `python <scratchpad>/stop_fires.py`, source `~/.divineos/hook_fires.jsonl`):** Stop dispatches about 451; tail guards NOT reached in 16 (3.5%); `own_words_link` errored 15 of about 88 runs; must-read notes for failed checks 16 in 24 hours across 6 sets. Prediction: notes fall to at most 6 a day; the tail loss falls toward the two sets the search did not cause; `own_words_link` errored does not rise sharply. If any of those fails, back it out.

**Candidate for later, measured not guessed:** run the cheapest measured surface first at every event (shortest-job-first), and the second explanation for two of the six sets (`addressed_to_him` and `repeated_reply` running long); a pure shortfall of time informing and arming nothing (option B) is decided from what is left.

## Open question for the walk

Should a pure shortfall of time (overran, not reached) arm a must-read at all? The 2026-08-25 ruling was that a check which could not run must not be passed over silently, and a must-read is how that was made loud. After this change it arms once per distinct set and not once per call. Option A: this change only, keeping the ruling intact. Option B: A, and in addition a shortfall of time informs through the stderr line and the timing log and arms nothing, because lateness is a capacity problem and not a check that failed, which the real fix (the Stop doorbell's nine-second budget) addresses. My lean is A first, count how many arm per day, and decide B from the count; the walk may overrule.

## Tests first

(1) two checks failing the same way twice, with different elapsed numbers, produce byte-identical note content; (2) an overran check and a not-reached check render with their fixed sentences and no digits; (3) a raised error still carries its own message; (4) `require_read` arms once for two identical notes. Test (1) must fail against today's router and pass after.

## Risks

Other tests may read the note's wording (`tests/test_hook_router.py` and any that name "exceeded its time budget"); search before changing a string, and leave the `error` strings alone. A guarded file is touched; everything gets reviewed at the merge.

## Falsifier

If the same failure still produces more than one note an hour, the content is still varying somewhere I did not see.
