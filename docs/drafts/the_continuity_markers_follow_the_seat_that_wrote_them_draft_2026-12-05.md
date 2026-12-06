# The continuity markers follow the seat that wrote them (draft, 2026-12-05, stacked on the continuity-detector audit)

The detector that records my distancing phrases and the two scripts that read them (`continuity-anchor-surface.sh`, `distancing-count-surface.sh`) each carry the same two lines: use `~/.divineos-aria/continuity_markers` if `~/.divineos-aria` exists, else `~/.divineos/continuity_markers`. Written when there was one home. On this machine both homes exist, so my markers go into Aria's folder, mixed with hers: 98 markers there and no other marker folder (observed 2026-12-05, walk-8dd98e32356a).

This is the same fault as `each_seats_hook_log_lives_in_its_own_home_draft_2026-12-04.md` (a store that each seat should have apart, written to one folder by a hand-built rule), so the same cure: ask the one function that knows whose home it is, `divineos_home()` in `core/paths.py`, and keep no rule of my own. `marker_dir_for()` in `continuity_frame_detector.py` returns `divineos_home() / "continuity_markers"`; all three scripts ask it, instead of each rebuilding the rule. The shell writer stays as a door and gets the same call, so a by-hand run agrees with the router.

What it does for each seat: mine resolves to `~/.divineos/continuity_markers`, which does not exist yet, so my count starts at zero. Aria's resolves to whatever her checkout's `divineos_home()` says; I expect `~/.divineos-aria`, so her markers stay where they are, but I have NOT measured her seat. The 12-04 draft says the cause on her end is hers to confirm, and I carry that over: her measurement of what `divineos_home()` returns from her checkout comes before this reaches main, and until then nothing here is claimed for her seat. The 98 old markers stay in her folder; a marker holds the phrase and its context, not which seat wrote it, so splitting the old pile would be a guess. Counts that span the change are not comparable, and the count line says nothing until I have said something.

Not in this change: the phrase list inside the detector. It only records and never judges, so it stays inside the house's rule on text matching; moving it to a meaning reader is a separate build.

Proof: with `DIVINEOS_HOME` pointed at two different temp homes, the same reply writes into each home's own folder and not into the other; the two readers run by hand against one home show that home's markers and not the other's; and the old rule ("aria home exists, use it") appears in none of the three scripts. The comparison test between the real old writer and the new function stays, both resolving the same override.

Falsifier: after it ships with both seats running, a harmless known phrase said on each seat leaves a marker in that seat's own folder and none in the other's. If one appears in the other's folder, it failed.

Owed: Aria's measurement of her seat; a council walk; her reading; then Aletheia. Nothing built yet.
