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

## 2026-12-14, 4:05 PM (Aether): the smallest plugged-in slice, the cut count

**Why a slice, and why now.** The `withheld` row (commit `7a6aea4f3`) records a surface the final packing cut, and nothing reads it: written, not built. Looked for a reader first (this draft, a search of `src/divineos` and `scripts`): none exists on this tree, so the 11-12 pulse reader was walked and never built. The pulse table (RAN / ERRORED / NOT SEEN per surface) is the larger piece Aria's recount needs and stays its own build; the cut count is ONE number with a denominator and no verdict word, and it is the slice the withheld row is waiting for.

**The function.** A small core function reads only the TAIL of the seat's own log (the file is 23 MB, a day is a couple of megabytes) and returns the window it actually read (first and last row time, so "last 24 hours" cannot over-claim), the dispatches seen in it (distinct row times per event, the denominator), and the surfaces cut with a count per event and surface. A log that is missing or cannot be read returns a state that says so, and an empty window says EMPTY: three states (read and found, read and found nothing, could not read) that never collapse, as the pulse draft's Hoare lens required.

**The plug.** One row in `briefing_dashboard._ROW_FNS` (33 rows today), which fires by itself on every briefing. It ALWAYS shows: "router cuts, last 24h: N of M dispatches (window ...)", and "could not read the log" when it cannot. It is never `None` when the log exists, because an instrument that records nothing must say EMPTY, not healthy (Andrew 2026-08-15, the silence rule the instruments index already follows). The drill-down names the command that lists the cut surfaces.

**What this does not do.** No per-surface verdicts (the pulse table), no judgement of whether a cut matters (a cut says a surface did not arrive; the count says how often), no claim that zero cuts means a lane is safe (the denominator shows the lane was read; a lane filled by a shell hook the router does not pack, like the 15,011-byte past-writing section on Aria's drawer, is outside this count).

**How it can fail.** The writer is the only source: a seat that carries the withheld row late has no rows before that day, and the row says its window. The log is shared by both seats until Aria carries the home change, so on this seat today the count can include her seat's cuts; the dated section of the log-home draft names that.

**Tests (red first, real code).** A throwaway log with three dispatches of spoke rows and one withheld row reads as 1 cut of 3 dispatches with the surface named; a log with spoke rows and no cut rows reads 0 of N and says it was read; a missing log and an unreadable one each say they could not read; rows older than the window are not counted and the window is stated; a log larger than the tail still reads the tail whole rows only (no half line); the dashboard row appears in the briefing's row list, calls the function, and is never None when the log exists.

**Status, 2026-12-14 about 1:45 PM (Aether's seat).** Built: `core/router_cuts.py` (`count_cuts`, `describe`, a `main` the row's drill-down runs), `briefing_dashboard._row_router_cuts` registered in `_ROW_FNS`, fourteen tests (the module did not exist, so all failed at import before it; all fourteen pass after), 117 passing with the dashboard, briefing-id, fire-log, home, router and orphan-module tests. Walk walk-954744bb776b (eight lenses, overlap 0.479), reach reach-648a293ef828, prereg prereg-02984aa5cfce (review after four sleep cycles). **Control on real data:** run against my actual log it reads 0 cuts of 205 dispatches (PostToolUse 0/86, PreToolUse 0/101, Stop 0/6, UserPromptSubmit 0/12) over 13:11 to 13:27, with the dashboard row built from the same read. **Plugged in:** the row is in `_ROW_FNS`, so it appears in every briefing by itself. **Not yet arrived:** I have not read it in a real briefing, so "plugged in" is the list entry and the test that the row is in it, not an observed briefing line. **Not claimed:** that zero means safe (stated in the row itself), or that the denominator excludes the other seat's dispatches until the two logs separate (stated in the row). The per-surface pulse table stays unbuilt and is Aria's recount's to ask for.
