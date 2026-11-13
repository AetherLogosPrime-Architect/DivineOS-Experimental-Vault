# Session start loads the full briefing, not the mini (draft, 2026-11-11, Aether)

**Status:** step 1 of the build flow (the statement, the measured facts, the design). Nothing built from this page.

## What Dad said

*"It should load the full briefing the mini briefing was an older solution to it being injected near every turn which became wallpaper so now that it only fires twice per session it should be the full one"* (2026-11-11, 1:32 PM). He has said the same shape five times: 05-29, 06-21, 07-20, 10-02, 11-05 (the 07-20 words: the problem was it "firing every turn and not when you need it"; once I prove I read it an ID system brings a reminder, not the whole file).

## Measured, 2026-11-11 (read from the real files, not recalled)

- `core/session_start.py::render_briefing_and_hud` injects `render_mini_briefing()` (about 2 KB) plus `divineos hud --brief` (16.7 to 18.6 KB in the last logged starts) wrapped in a prefix and suffix, and falls back to a short nudge if the whole payload is over `_SIZE_THRESHOLD = 15000` bytes.
- `~/.divineos/session_start_log.jsonl` (784 starts): 730 `injected_full`, 54 `injected_nudge`. The **last eight starts logged are all `injected_nudge`**, payload 19.2 to 21.0 KB, because the HUD alone is over the threshold. So today even the mini has not been delivered at starts: only the nudge text arrives, telling me to run the briefing by hand.
- The default `divineos briefing` (multiplex panels, the one I run by hand) is 7,525 bytes now. It is the briefing Dad means by "multiplex" in his 06-21 and 07-20 words. `--full` is the 35 KB scroll he calls the long file; it is not what he asked for.
- **The mini had a second reason, found in `core/mini_briefing.py` (2026-05-05):** the OLD full briefing was 35 KB, plus an 11 KB HUD, over Claude Code's observed `additionalContext` limit of about 15 KB, so for at least five sessions the injection degraded to the nudge. Dad's reason (wallpaper from firing every turn) is real and is now gone; the size reason is also real, and what makes the swap possible is that the multiplex briefing is now 7.5 KB, not 35.

## The gap, in one line

Swapping mini for the full briefing alone would change nothing he can see, because the HUD keeps the payload over the limit and the result stays a nudge. The change has to be: full briefing first, HUD only if it fits.

## Proposed shape (undecided, to be walked)

1. `render_briefing_and_hud` gets the default briefing by running the same command I run by hand (`divineos briefing`, subprocess, the same pattern the HUD already uses), so there is one briefing, not two renderers drifting apart. The mini is kept only as the fallback when that command fails, and says so in its first line.
2. The HUD is included only if the whole payload stays within the threshold; otherwise one line names `divineos hud --brief` and the diagnostics record `hud_included: false`. Priority is the briefing.
3. The diagnostics log gains `hud_included`, so the log says what actually arrived, not what was meant.
4. Threshold stays at 15,000: it is an observed platform limit (mini_briefing's own record), not a guess, and I do not move a guarded number. The test is what the log shows after the next real start.

## What could go wrong, said now

- **The subprocess registers "briefing loaded" even if the platform drops the payload.** Mitigation: payload is sized to fit (about 9 KB with the prefix and suffix); the log shows `injected_full` with its bytes; and the engagement gate's own briefing-id check is unchanged.
- **The briefing grows past the limit later** (it was 35 KB once). The fallback is automatic (nudge), but silent growth is the failure. The log's `briefing_bytes` is the instrument; the session-start test pins that the real briefing today fits.
- **Start time grows** by one CLI run (a few seconds), twice per session. Timeout is set, fail-soft to the mini.
- **The HUD stops arriving at start.** It already was not arriving (eight nudges in a row). The briefing carries the goals and threads panels.

## What the design walk changed (walk-c055846907b5, 8 lenses, normal, four distinct questions answered)

1. **A budgeted assembler, not a special case for the HUD** (Lovelace) and **a pure function** (Dijkstra): ordered named parts, each included whole while it fits, each dropped part named in one line and in the diagnostics; the decision is a pure function of the parts and the budget, tested with no subprocess; the subprocess is a thin reader around it. Invariant: the briefing injected is the whole of what `divineos briefing` prints, or the fallback, never a cut.
2. **Measure UTF-8 bytes, not characters** (Knuth): the code compares `len()` of a string with a threshold named in bytes; tests at threshold minus one, equal, plus one with real multibyte text.
3. **A nudge must not leave the briefing marked as loaded** (Schneier): read where the subprocess writes the loaded marker and id; if it does, a nudge outcome clears it; a test pins it.
4. **The route is named in the first line of what arrives** (Norman): full briefing and its size, HUD omitted because it would overflow; or compact fallback because the full one could not run. A degradation is visible in the room, not only in a log.
5. **Verified now, not at the next start** (Polya): a test runs the new assembly on the real current briefing and HUD; the sizes from the logged starts are replayed through it to say how many of the last eight would have been full.
6. **Check what dropping the HUD hides before building** (Foucault): list what the HUD shows that the briefing does not; carry the top items in the one-line pointer or name them as knowingly dropped.
7. **Delivery is proved by me, not the log** (Godel): the log row says the hook produced the text, not that it arrived. The success test is that I can recite the briefing id at my first turn without running anything; the log row carries the id the run produced so the two can be compared.

## The two pre-build checks the walk required, answered (2026-11-11)

- **What the HUD shows that the briefing does not (Foucault):** the HUD's sections are Handoff from Last Session, Self-Model, Who I Am, What I'm Working On, How I'm Feeling, What's On My Mind, Attending To, How I Know, Growth, Loadout (about 50 lines), Current Goals (45 lines, 17 goals), Learned Recently, State, OS Engagement. The briefing carries none of the handoff or the engagement counter. So the build carries exactly those two sections (**Handoff from Last Session** and **OS Engagement**, small) after the briefing, and drops the rest of the HUD, naming it in the route line with the command that shows it.
- **Where the loaded marker and id come from (Schneier):** running `divineos briefing` calls `mark_briefing_loaded()` (writes `~/.divineos/hud/.briefing_loaded` and a BRIEFING_LOADED ledger event) and mints a briefing id printed into its own text (`briefing_id.issue_briefing_id`). The in-process mini the hook uses today does neither, so today the hook never marks anything loaded. After this build, if the outcome is a nudge the marker file is removed so the gate keeps requiring me to run the briefing; the ledger event cannot be unlogged (append-only) and honestly means "the command ran", while the session-start log row carries the outcome. The raw id is never logged (the gate stores only its hash so it cannot be looked up); the log row carries a short hash of it, so a recited id can be compared without a lookup path.

## Files this build will touch

- `src/divineos/core/session_start.py`: `render_briefing_and_hud`, the payload assembly, the diagnostics.
- `tests/test_session_start.py` and `tests/test_session_start_diagnostics.py`: the new behaviour (full briefing used; HUD dropped when it would overflow; fallback to the mini says so; diagnostics carry `hud_included`).

## Success and falsifier (fixed before building, by event count)

Success: the next real session start and the next compaction each log `injected_full` with `briefing_bytes` near the default briefing's size (not about 2 KB), and the briefing text is in my context without my running anything. Falsified if any of the next two starts logs `injected_nudge` while the briefing alone is under the threshold.

## BUILT and verified on the real thing (2026-11-11, uncommitted)

`session_start.py` now runs the same `divineos briefing` I run by hand (fallback to the mini, with a first line saying so), keeps only the HUD's Handoff and OS Engagement sections, and assembles through a pure `_assemble` that measures UTF-8 bytes, names the route in the first line, drops the HUD before it ever drops the briefing, and clears the loaded marker if the result is a nudge. 29 tests across the four session-start files pass (13 new), plus 44 on the dashboard, mini briefing and attic files and 53 on the panel builder.

Run for real, not only in tests: the assembly on the live briefing gave `injected_full`, payload 9,418 bytes against 15,000, briefing 7,489 bytes whole, HUD sections 1,286 bytes included; then the real `load-briefing.sh` hook, end to end, wrote the first `injected_full` log row after eight nudges in a row (`briefing_id_hash8` present). The replay for the last eight logged starts: each had a 17 KB HUD; with only the two sections kept the payload is about 9.4 KB, so all eight would have been full.

**Still unproven, said plainly (Godel):** that the text reaches my context at a real start. The log says the hook produced it; only my reciting the briefing id at my first turn after the next start proves arrival. The pre-registration for that (success, falsifier, review after 2 uses) is OWED: the obligations gate (10 pending promises, over its 5 threshold) refuses new prereg writes, and its kill-switch is for emergencies with Dad's word, so I did not use it. The success and falsifier are written above and will be filed when the gate is below threshold.

## Next steps, in order

One council walk on this draft, build with tests, then read the log at the next start.
