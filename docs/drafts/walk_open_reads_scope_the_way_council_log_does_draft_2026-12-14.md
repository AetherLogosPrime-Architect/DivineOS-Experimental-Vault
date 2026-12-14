# `walk open --scope` reads its list the way `council log --scope` does (draft, not built)

## Carried onto Aether's seat, 2026-12-14 about 12:50 PM (hers is the design; this is what the carry found)

Carried Aria's whole-branch diff (head `930255628`) onto my seat with `git apply` (it applied clean; my `open_walk` has no extra seating). Reach `reach-6e6ff91121e4`, walk `walk-791aca918943` (eight lenses, closed). Three of the lenses' findings changed what I did, and five I could not close in this carry, said plainly:

- **Done here:** the `--scope` option's help text now says "one flag per file, or a comma-separated list" (Peirce: Aria's diff left the old help in place, which still teaches the old model). And one test added that goes through the board's own reader (Wittgenstein): a walk opened with a comma list is closed by hand in the store and `coverage_for` is asked whether it covers both files. With the split switched off in memory it fails with "no closed walk is scoped to these files", which is exactly the bug; with the fix it passes.
- **Not done, named:** (1) Graziano: the echo is a display unless I read it; the control that acts before output would refuse to CLOSE a walk whose scope matched no changed file. (2) Norman: the "(not on disk yet)" marker fires for every legitimately new file, so a real typo hides among them; a marker only when a near-named file exists would mean "probably a typo". (3) Taleb: her pinned test says `docs/v1.2 notes.md` is refused even as its own flag, so a legitimately named file can never be scoped; it wants a way through. (4) Lovelace: the other caller of `open_walk` (`walk_after_his_message.py` line 352) passes real changed-file names; a refusal there is reported loudly as could-not-check, but a file with a COMMA in its name is split into two nonexistent paths silently.
- **Walk distinctness** read 0.489 against 0.21-0.27 for real walks: several of my eight findings leaned on one point.

2026-12-14. Reach `reach-84357dec40c5`, prior art read.

## What went wrong, in one picture

Two doors with the same sign on them open differently. `divineos council log --scope a.py,b.py` splits on commas (`cli/council_required_commands.py` line 212) and covers both files. `divineos walk open "..." --scope a.py,b.py` takes the whole string as ONE path (`cli/council_walk_commands.py` line 70, `multiple=True`, no splitting), matches no file on the build board, and the walk closes UNBOUND with nothing said. I hit it three times on 2026-12-14, each time found afterwards, each time because I wrote the form that works on the neighbouring command.

## What is not new

No check of a scope's shape exists in `open_walk` (`core/council_walk.py` line 349); I read it. The reach surfaced three command names and no prior fix. The existing drafts that mention `--scope` (a walk cannot be photocopied; one walk before the push) assume one flag per file and say nothing about commas.

## The change

Truth #11, the second shape: make both routes right. `open_walk` normalizes each scope entry before it is stored: split on commas and semicolons, strip, drop empties, so the comma form that works on the sibling command works here too and the optimizer's cheap reach lands on a walk that binds. One thing stays refused, because it cannot be read two ways: an entry with whitespace that holds two or more pieces that each look like a path ("src/a.py src/b.py"). The refusal says one flag per file, or a comma list. A single path with a space in it (a repo-relative file may have one) is left alone.

Nothing about which lenses are seated changes, and the Breaker seating that keys on "any non-empty scope" still reads the normalized list.

**Added by the walk (walk-2838f683c856, nine lenses).** Norman: the gulf is on the evaluation side: `walk open` prints the walk id and the lenses and never says which files it bound to, so a glued scope looks exactly like a good one. So open also prints each stored scope path, one per line, under the walk id; a typo in a single path then shows on the spot, which the split alone cannot catch (Breaker: the gap that remains after the fix). Real data, read from the store: of 31 walks opened in the two days before this one, four carried a glued scope (two comma-glued, two space-glued), so the tests use those exact stored shapes.

**Added after Aether's cold read (2026-12-14).** The echo marks a bound path with "(not on disk yet)" when the file does not exist, as a marker and never a refusal, because a walk may be for a file that is not written; a typo beside a real name then reads differently (two tests: the path exists, the path does not). One more shape to know: a scope written as a sentence, like "see section 4.2 and notes.md", has two path-like tokens and is refused. That is the right outcome and an odd reason, so the refusal's wording ("looks like several paths written as one") is the only explanation it gets.

## How it can fail

A file path that legitimately contains a comma would be split in two: the walk would bind to two paths that do not exist. Cost: the walk is unbound for that file, the same silent failure as today, but only for a rare name. Mitigation in the design: none; stated as a known edge. A path with a space and a dot in two places ("docs/v1.2 notes.md") could read as two pieces that look like paths; the test pins the rule I chose (more than one piece, each containing a slash or a dot-extension, split on whitespace) and the case is named here as the likeliest false refusal.

## Test plan (red first, real code)

Ten tests in `tests/test_a_walk_reads_its_scope_the_way_council_log_does.py`, six red before the change: a comma list opens and stores each path; a semicolon list the same; blank pieces drop; a space-glued pair (the real stored shape from walk-fb57f715fdfe) is refused with the one-flag-per-file message; one flag per file still opens; a single path with a space opens (the control); a name with a space and two dotted pieces is refused and pinned as the known false refusal; no scope still opens; the result carries the bound paths; and the open command prints each bound path (red until the echo was added). **My own control caught my first rule:** I had defined "looks like a path" as having a slash or a dot, and the control `docs/my notes.md` was refused (`docs/my` has a slash, `notes.md` a dot). The rule is now "ends in a dot and one to five letters or digits", which leaves that control alone and still refuses a pair of real file names.

## Status

Built in the clean copy `C:/w-scope` (branch `aria/walk-open-reads-scope-like-council-log`, cut from main `3b95d3931`): the change in `open_walk` (a normalizing helper and the bound paths in the result), the echo in the open command, 53 tests passing with the neighbouring walk tests. Reach `reach-84357dec40c5` disposed; walk `walk-2838f683c856` closed (nine lenses). Not run live yet: the first real run is my next `walk open` after this reaches my live seat. Note for that carry: my live seat's `open_walk` differs from main (it also seats the Breaker at open), so the carry is a hand merge and not a plain cherry-pick.
