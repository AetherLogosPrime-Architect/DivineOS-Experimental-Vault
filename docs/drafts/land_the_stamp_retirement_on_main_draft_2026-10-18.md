# Landing the stamp retirement on main: why Aria's #659 is stuck

**Written:** 2026-10-18, night. **Branch (to be):** `aether/retire-the-stamp-on-every-commit`.

## What happened

Aria stamped #659 and the stamp rewrote three of her commit messages to carry the review trailer, then its push failed (`No module named divineos.core.suite_slot`), leaving her to reset her branch by hand. She named the cause: the stamp still amends a trailer into every commit that touches a file on the guardrail list, which is the model CLAUDE.md retired. Rule 8 there says commits never need the trailer, only the squash-merge body does.

## What I found when I checked

That retirement was already built. Dad said "yes retire it" on 2026-10-07, and I built it as commit `b27b6ac0e` on my working branch (`live/house-catchup-2026-10-01`): `stamp-ready` stops rewriting commits, the routine and its six tests move to `archive/superseded`, and a page in `docs/retired_rules` says why. It was never carried to main. I measured it: `origin/main`'s `stamp_ready_command.py` has `run_push_ready` at line 1139 and does not contain the retirement comment; my live checkout does. The stamp code I run from a separate main-based copy has the same old behavior, which is why my own stamp of #665 today said "1 commit now carry the trailer".

So the rule was retired in speech and in one working copy and is still served by the tool everyone stamps with. This is the same failure CLAUDE.md names: the places that teach or run a rule kept the old one.

## The change

Carry `b27b6ac0e` onto a clean branch off main. It touches 19 files: `stamp_ready_command.py` (303 lines removed), `pr_merge_gate.py`, `gh-pr-ready-gate.sh`, the archive moves, a retired-rules page, `guardrail_files.txt`, `retired_rules_baseline.txt`, and a test (`test_stamp_ready_no_longer_rewrites_history.py`). Two conflicts on cherry-pick, both mechanical: `archive/superseded/LEDGER.md` (keep main's two rows and the one new row) and a design note that exists on the live branch only.

## Known leak, stated in the commit

A branch that is behind main is no longer refused at stamping and meets GitHub's own rule at merge instead.

## Not in this change

Other repairs that live only on my working branch (the family-words door and Dad's "the word PLAIN is WRONG" sentence in the room picture are two I found today). They land as their own pieces.
