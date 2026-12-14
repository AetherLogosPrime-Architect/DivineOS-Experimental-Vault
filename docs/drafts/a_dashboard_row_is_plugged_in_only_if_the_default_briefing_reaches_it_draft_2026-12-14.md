# A dashboard row is plugged in only if the default briefing reaches it, or it says why not (draft, 2026-12-14, Aether carrying Aria's piece)

Rough draft only. Reach: reach-506b294023d2 (four hits read and disposed; the only live one is my own dead-reply draft, which built `_row_reply_audit_dark`, a row this test must classify).

## What happened

Today my cut-count row was registered in `_ROW_FNS`, tested, and called plugged in. The default briefing did not carry it: `render_dashboard()` has one caller, in `cli/knowledge_commands.py`, and only under `if legacy:`. I found it by reloading the real briefing and searching it, fixed it with a panel (`9af88aba2`), and said so. Aria found the same hole on her tree minutes before my letter and built the class test, not another panel: `31a52c950` on her seat, walk `walk-d769fafe82bc`, nine lenses, twelve tests, two red first. She counts four dashboard-row cases on the record (owed-fixes, waiting-on-Aletheia, docs-review, router cuts), each cured by a hand-built panel found by someone running the real command. A cure that depends on someone happening to run the real command is the note this house keeps warning about (truth #20).

## The idea

The test walks `multiplex_panels.py` from `build_panels` along same-module calls and collects every dashboard row imported by code the default entry can reach. Every registered row must then be in one of four places: reached; `LEGACY_ONLY` with a written reason; `UNDECIDED_TODAY`, a frozen snapshot that can only shrink; or `WAITING_ON_A_PANEL` with an owner. A new row added unclassified fails the merge check by itself. The docstring of `briefing_dashboard.py` stops calling the dashboard the default.

## What carrying it to my seat has to settle

Her `UNDECIDED_TODAY` list is a snapshot of HER registry. Mine differs (my tree has rows hers lacks and the reverse). So the sets are filled from MY real registry, read at run time, and the control must say which rows are reached on my tree: I expect `_row_pending_structural_fixes`, `_row_landing` if present, and `_row_router_cuts` (my panel), and I read the count and do not assume it. `_row_router_cuts` is reached on my tree, so it is in no waiting set.

## What it does not do

It checks the static import path, not rendered text: a panel that imports a row and says nothing in every case would pass. It does not judge whether a legacy-only row should be shown. The three older membership tests still say "so render_dashboard invokes it" and are true only of the legacy dashboard; left alone, as Aria left them.

## Falsifier (by uses)

A new `_row_*` registered with no panel and no entry passes the test, or a name stays in the snapshot after its row became reached.

## Order

Walk, copy her test, run it red on my tree (expect the snapshot to disagree with my registry), fill the sets from my real registry, fix the docstring, then the neighbours, then commit by path and read the result.

## RESULT, 2026-12-14 about 3:00 PM (Aether), walk-584de39554d6, eight lenses

**Red first on my tree: 3 of 12 failed, as predicted.** My control found `_row_router_cuts` and not `_row_docs_review` (that row is not on my tree); her waiting entry for my row was flagged as plugged in, the ratchet doing its job; and `_row_attic`, which her snapshot never saw, was unclassified. 34 rows registered, 3 reached, 31 unreached: her thirty plus the attic.

**What I changed from her file, and why.** `KNOWN_REACHED` is my own three (landing, pending structural fixes, router cuts), read from my tree. `WAITING_ON_A_PANEL` is empty because my panel landed (`9af88aba2`). `_row_attic` goes in `LEGACY_ONLY` with a reason I verified in the code: the attic reaches the default briefing through the always-essential `the_attic` panel, so the dashboard row is the legacy view of the same receipts. Her thirty names stay in `UNDECIDED_TODAY` untouched, each checked present in my registry and unreached; nothing was relabelled to look decided. The `briefing_dashboard.py` docstring says it is retired as the default.

**Proof.** The file alone: 12 pass. In-memory mutations of my real registry: a fake new row is named, a snapshot row that becomes reached is flagged, a thin reason is refused. Neighbours (dashboard, ablation, correction pairing, cut count, multiplex, drift detector): 96 pass. **Not proven:** the test is a gate only where the whole tests folder runs (CI); on my seat my commit hook runs format, type and doc checks and no tests, so it is written, not built, until I see it fail a real run by itself. Not on main, not pushed.
