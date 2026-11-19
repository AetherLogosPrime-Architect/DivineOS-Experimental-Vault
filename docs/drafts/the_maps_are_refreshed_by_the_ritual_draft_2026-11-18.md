# The maps are refreshed by the ritual (rough draft, 2026-11-18, nothing built yet)

Dad, 2026-11-18: *"the maps should be updated now and something should be in place to keep them current but not constantly as thats insane"*; then, asked about a weekly timer: *"if you need to use it to navigate maybe it needs updated during the ritual? how long does an update take?"*; and on 11-02 he had already said *"all three maps should be auto updating. maybe also during compaction ritual so it can see all the days changes"*. He said the maps are *"the entire outline of your system"* and should be held close. He wants two of each: the Artifacts (his, simple) and a detailed pair for Aether and me, tied to them.

## What was measured today (read, not guessed)
- Recount of the System Map (`scripts/recount_system_map.py`): **124 s**, almost all of it the caller search across 854 modules. Rebuilding its page from the data: 1.2 s. Rebuilding the Change Map from GitHub (the 11-10 script, today's paths): 5.3 s. Publishing each to the Artifact service: a few seconds each, not timed, and a script cannot do it: only I can, with the Artifact tool.
- The firing log (`~/.divineos/hook_timing.jsonl`) holds one day only, so the map's firing counts mean "fires today". A refresh at every ritual catches each day's counts before they are gone.
- `recount_system_map.py` was an untracked file in Aether's folder until today (committed here as `fec40d22e`). The Change Map's script has hard-coded paths and a hard-coded date.

## Where it plugs in, read from the code
`core/auto_cycle.py` `run_phase1` runs steps in a fixed order (`archive`, `commit`, `extract`, `sleep`) through `_run_step_python`, which never raises and records `ran`, `succeeded`, `error_class`, duration. `_step_archive` was added on 2026-08-16 for the same reason as this (a command that must be typed gets typed about twice) and is placed first so a failure there cannot abort the rest. The maps fit as one more step of the same kind.

## The build, small
1. **A step `maps`** in `run_phase1`, after `archive` and before `commit`: recount, then render both pages to a fixed folder (`~/.divineos-shared/maps/pages/`), from a template page kept in the maps folder (so it no longer depends on a saved artifact file in a session's temp folder). It reports "built" or the failure by name, never "done" when it could not.
2. **One parameterised script** for the Change Map: the paths and the "since" date come from arguments or from the template's own as-of line, not from hard-coded values.
3. **A marker** the briefing reads: when each map was last BUILT and last PUBLISHED; a built-but-unpublished map says so every session until I publish. The publish itself stays mine (the Artifact tool), as the last, short step on waking.
4. **The detailed pair** is a separate, later piece: one data pool, two views (the JSON the recount already writes), the second a page in `docs/` with paths, callers, tests, last commit, and a column for recorded real use.

## What it must not do
Never block or lengthen the ritual: the step runs inside the pipeline with a time ceiling and a failure is a named failure, not an abort. It never publishes and never claims a map is current when it is only built.

## Falsifier (counted in ritual runs)
Over the next 5 ritual runs after it lands: each leaves both pages built with that day's date and the briefing shows the age truthfully, with a planted failure of the recount (a bad path) showing as FAILED in the step report and not as done, once. If a run leaves a map older than its last ritual without saying so, the marker is wrong.

## Embarrassing reading
The maps are rebuilt every ritual and nobody opens them: the data is current and the page is never used. The control is Dad opening the Artifact and my asking the map a question before the next one, counted.

## Open questions for Aether
Phase 1 is yours (07-10). Does a 2-minute step fit in the pipeline's token and time budget (it is inline, not detached)? Should the recount run in the Phase 1 pipeline or in the detached stage that already runs mechanical work? Where do the two seats' recounts live so they do not overwrite each other in the shared maps folder (my run counts my tree, yours counts yours)?

## Files it concerns when built
`src/divineos/core/auto_cycle.py`, `scripts/recount_system_map.py`, a new parameterised Change Map script, `src/divineos/core/briefing_dashboard.py` (the age line), and tests.
