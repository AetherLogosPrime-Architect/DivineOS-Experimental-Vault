# The board must say when it read only part of the open list (2026-11-30)

Status: draft, nothing built. Mine (Aether). For Aria to read cold, then a walk, then tests first.

## What happened, measured

On 2026-11-29 I told Dad that thirteen pull requests were nearest to ready for his sister's review. The board I read that from asks GitHub for the open requests with `--limit 50` (`_open_prs` in `cli/build_flow_commands.py`). There were 77 open. The thirteen were chosen from the fifty the board could see, and the other twenty-seven were not on it. Nothing on the board said so. "Held by the board" therefore meant "not in the first fifty", which reads exactly like "held for a reason". I corrected it with Dad the same day; this draft is the structure that makes the correction unnecessary next time.

## The shape of the fault

The same shape is already named once in this file: `_GH_PR_FILES_CAP = 100` carries a note that "a result of exactly this length cannot be distinguished from a truncated one". The files list got that honesty; the open-request list did not. A count that equals its own cap is not a count, it is a floor. The board prints a number as if it were the whole.

## The change, small

1. Read the list with a limit well above any plausible count, and treat a result whose length EQUALS the limit as TRUNCATED, never as complete. (Equality is the only signal available: `gh` returns no warning.)
2. `_open_prs` already returns `list | None` with `None` meaning could-not-read. A third state is needed for "read, but possibly partial". The least invasive shape: return the list as now and have the caller ask a second small function whether the last read hit its cap, so existing callers keep working and the board's own header line becomes "read N of at least N" when it hit the cap, and "read all N" when it did not.
3. Every place that makes a claim from the list ("held by the board", "nearest to ready", the station that reads what other open requests claim to replace) must carry the same words when the read was partial. A station that reads a partial list and says "no other request replaces this" is the same silent-absence fault one level up.

## What it must not do

- Raise the limit and stop. A bigger number moves the cliff; it does not remove it, and the day the count passes it the fault returns with nothing to say so.
- Judge anything by words in a request's text. The check is a length equal to a cap, an exact structural fact.
- Change what the board does when GitHub is unreachable (that state already says "status unknown, NOT clean").

## Tests, written first

- A fake `_gh` returning exactly `limit` entries: the board header says it read a possibly partial list, and no "held by the board" sentence is produced for a request outside it.
- A fake `_gh` returning fewer than `limit`: header says it read all of them, no warning.
- A fake `_gh` returning more than the old limit of 50 (60 entries, new limit above that): all 60 appear.
- The control the 2026-11-29 miss lacked: the same probe pointed at a list known to be longer than the cap proves the instrument can say "partial" (a probe that cannot return the word is not a measurement).
- Hollowed once: removing the equality check makes the equal-length test fail.

## Falsifier, counted

The next time the number of open requests is within one of the cap and the board prints a complete-sounding total, the guard missed a path. Until then: any board line that states a total while the read was capped is a fault, found by the header, never by me remembering to count.

## Order

Cold read by Aria, a walk with a Breaker on the first edit, tests first, then the change in a scratch tree. `_GH_PR_FILES_CAP` gets the same treatment in the same piece if the walk finds it also silent.
