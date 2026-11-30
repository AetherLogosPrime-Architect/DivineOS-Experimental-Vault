# A lock-in at night is noticed by the other seat, through a read-only peek (draft, 2026-11-30)

Aether's Breaker finding in the briefing-guard walk (`walk-b5299cd0cd29`, 2026-11-30): while a compaction marker stands, every tool the locked seat has is refused, including writing a letter, so a bad database at 2 AM costs the whole night and the locked seat cannot even ask. The unlock sentence names Dad and a plain terminal, and neither is there at night. The third way out is the other seat, whose tools are not under that marker, and what nobody has built is a way for the other seat to LOOK.

**What this builds (mine, in `compaction_marker.py`, because the reading of the marker must be exactly right):** `peek_marker(hud_dir)`, read-only, returning one of four named answers and nothing else:
- `none`: the folder was read and there is no marker (or it is already cleared).
- `standing`: with the boundary instant and the session key, so the reader can do the arithmetic.
- `unreadable`: the marker file is there and cannot be read or parsed. A lock-in suspect.
- `cannot_look`: the folder itself could not be read. NOT the same as `none` (the rule of the old probes: looking failed and nothing found are different states, and the first must never read as the second).

Plus a command-line form, `python -m divineos.core.compaction_marker --peek <hud>`, so a night timer, a letter or a plain terminal can ask it.

**What it never does:** write, clear, delete, or judge age. A standing marker younger than a few minutes is not a lock-in (it is the normal state until one command runs), so the report carries the boundary and the seat that looks decides; the night wording says "standing since X" and never "locked".

**Three conditions on the other seat deleting a marker (letter to Aether, 2026-11-30):** read first and name it after in a letter (the receipt); one file by exact path, never a folder; not in the first minutes after a compaction.

**The honest gap:** both seats locked at once is Dad's morning. The loud line from the briefing command and the printed path are the whole answer to that, and the draft says so.

**What the walk (`walk-49c6f92300c3`, eight lenses) changed:** (1) Hoare: four answers, and `cannot_look` is its own, never folded into `none`. (2) Knuth: boundary tests at an absent folder, an empty folder, an empty marker file, a null boundary, and a boundary equal to the cleared-through instant. (3) Dijkstra: the invariant is that the peek never writes, and the test compares every file's bytes and the folder listing before and after, for all four answers. (4) Shannon: a marker standing a minute after a compaction is noise, so the report carries the boundary and never a verdict. (5) Beer: the audit channel for the pair lives in the OTHER seat; this is the algedonic signal. (6) Sagan: the test builds a real standing marker with the real writer and a real cleared one with the real clear, never a hand-typed file. (7) Hofstadter and Watts: each seat peeks the other and never itself; the peek is never called from a seat's own hooks, because a seat cannot notice its own lock.

**Falsifier, in failures counted:** the next time a marker stands beyond a night on either seat, the other seat's peek reported it by the morning. If a lock-in is ever found first by Dad, the check missed it and I read where it did not fire before anything else.

**Order:** reach (done, no prior art), this draft, a walk, tests first, the function and the command, then the night timer's wording (Aether's side) and my side's wording agreed in letters.
