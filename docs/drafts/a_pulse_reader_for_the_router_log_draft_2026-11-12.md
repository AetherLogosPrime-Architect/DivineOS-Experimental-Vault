# Draft: a per-surface pulse reader for the router fire log (2026-11-12)

Rough draft only. Not walked, not built. Reach check run (reach-646c92ee9a36): nothing on the code axis.

## Why
Dad 11-12: the map must be able to tell when something is fully working. Agreed with Aria (letter 707): "fully working" = wired (a caller) + a healthy pulse + a live row. She recounts and renders; I own the pulse reader so we share one definition of "healthy".

## What the data is (read this morning, not remembered)
~/.divineos/hook_fires.jsonl, one row per surface per hook event: t, event, surface, state. 29,120 rows, 51 surfaces. Six states appear: nothing-to-say, spoke, refused, refused-downgraded, undeclared, none, errored (errored seen on two surfaces only).

## Proposed definition (to be walked)
Per surface: total fires, last fire time, count per state, errored count, and a verdict:
- RAN, NO CRASH: fired, no errored rows. Says nothing about whether it did the right thing; the page must say so.
- ERRORED: any errored row, with the last time.
- UNDECLARED ONLY: every row is "undeclared" or "none", so the log cannot tell what it did (refusal_stretch is 10,655 rows of this): shown as "cannot tell", never as healthy.
- NOT SEEN: in the registry of surfaces but absent from the log.
Output: one JSON file both of Aria's pages read, plus a plain count line.

## Honest limits to put on the page
A pulse proves it ran, not that it was right; python hooks and hooks the router does not run have no rows, so "not seen" is not "never ran".

## Open for the walk
Window (all time vs recent); where "undeclared" should count; where the surface registry lives so NOT SEEN is computable.

## Added after Aria's letter 710 (2026-11-12, 9:20 AM), taken whole
1. An old error must not stay red: show last-error time and the fires since ("errored, last on <date>, N clean fires since"); the page's front uses a recent window, all-time counts stay in the detail.
2. A quiet surface is a finding, not a verdict: per-surface median gap between fires; flag when the last fire is many gaps old; flag only, never "healthy" or "broken".
3. "Nothing-to-say" is a healthy state; a surface that never spoke in thousands of fires is a note: show the speaking ratio beside the verdict, never turn it into a verdict.
Registry for NOT SEEN: the precommit "Hook Wiring" step already counts registered / declared-unwired / dark hooks (112 / 34 / 0 this morning). To read how it builds that list before relying on it.

## The registry, read for real (2026-11-12, ~9:30 AM)
Two different objects were being called "the registry":
- Hook Wiring (scripts/check_hook_wiring.py) lists hook FILES under .claude/hooks (registered / declared / dark / phantom). It is NOT the router's surfaces.
- The router's own list is hook_router._REGISTRY, filled by hook_surfaces.install() (a plain import registers 0; install() must be called). After install(): 45 surfaces registered, 51 in the log. Registered-but-never-in-the-log: 0. In-the-log-but-not-registered: 6 (answer_at_the_table, correction_arrest, retrieval_tally, unspoken_to_letter, windowless_launch, and one more), probably registered conditionally; to check before trusting the 45.
So NOT SEEN for router surfaces is computable from install(), and today it is empty; NOT SEEN for hook files and commands is a separate question (Hook Wiring for files; commands have no log yet).

## Walk result (walk-107cf4060b78, 9 lenses, 2026-11-12) — changes to the plan
1. (Beer) Keep raw per-state counts beneath every verdict so the reader can always descend; never merge undeclared with healthy.
2. (Hinton) Store the tuple per surface (counts per state, last time per state, fires since last error, median gap); verdicts are views over it, so a better definition later changes no data. Say plainly that nothing here is learned.
3. (Einstein) State the window read (first and last row time) and the "as of" time on the page; a row means the router called it, not that it ran elsewhere; NOT SEEN means "no row in what I read".
4. (Penrose, Angelou, Aristotle) Retire the word "healthy" on the page. Green means "ran", never "works"; the page says so in plain words; blind-but-running is only separable by a live row.
5. (Bengio) Default verdict is "cannot tell"; a better verdict needs positive evidence in the rows; no branch returns a good verdict without it. Pin with a 10,000-undeclared case.
6. (Breaker) No caller today. It does not ship until Aria's recount reads the JSON; also a CLI and a briefing line. Tests: throwaway log plus one control reading the real log, proven live at the moment of the read. Log rotation is modified in this tree: the window rule above covers it. The reader runs from the recount, never from my remembering.
