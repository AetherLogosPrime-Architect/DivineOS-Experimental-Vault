# A vault push looks at what it carries (draft, 2026-11-30)

Status: draft, nothing built. Aria holds the pattern side, Aether the push-hook side (agreed by letter, 2026-11-30); Aether starts his half only when this half can be read.

## Why

Dad said the vault takes anything, unfinished and untested. The pre-push step prints "The Vault is public and nothing is scanned here." Both seats pushed whole branches (Aether's three, my one, 570 commits) without a credential look first; we ran one afterwards, by hand, at the tip and over history for the key header, and found only test fixtures and prose. That look read the shapes we thought of, by a one-liner pasted in a letter. The next push should do it itself, over every commit it carries, and say what it saw.

## What the reach found (2026-11-30), so we do not build a fourth list

There are already **three pattern lists** in the house: `secret_redactor._SECRET_PATTERNS` (13 named provider shapes, a PEM begin/end pair, and a URL-with-credentials shape, read by the redactor on every payload), `export_public_snapshot._CREDENTIAL_PATTERNS` (a second, looser list that includes password and api-key assignments, plus email, phone and ZIP patterns for scrubbing), and the one-liner Aether pasted in his letter. **The pattern file both seats read is already `secret_redactor.py`**, which both seats carry. A new file would be a fourth copy that drifts. So the scan reuses the redactor's list and adds only what is missing.

## The change, small

1. **One public, read-only function in `secret_redactor`:** `secret_shapes_in(text) -> list[str]`, the names of the patterns that match, never the text. `_scan_string` already finds them while redacting; this exposes the finding without the rewrite, and its docstring says it prints names and never values.
2. **A script, `scripts/scan_vault_push.py`,** that for a push (the refs about to go and the refs the vault already holds) walks every commit in the range, takes only the lines each commit ADDS, runs `secret_shapes_in` over them, and prints for each hit: the commit, the file, the line number, the pattern name, and a masked fragment (first four characters, then asterisks, never the full match). It exits 0 whatever it finds. It is a spyglass, not a gate: the decision stays Dad's and ours.
3. **The control the scan carries with it:** before it looks at the push it runs the same function over a planted fake token (`ghp_` followed by 36 characters made of a known string) and refuses to report "nothing found" unless the planted token WAS found. A scan that cannot find its own control says "could not look", never "clean".
4. **Aether's half:** the pre-push step calls the script for a vault push and prints its summary beside the existing "no checks run" line, and the vault exemption (his draft, `a_push_to_the_vault_is_not_a_push_toward_main_draft_2026-11-30.md`) ships with it, so a vault push is no longer checked as if headed for main and is instead looked at for the one thing that matters about a public store.

## What it must not do

- Block, or ask Dad a question, or write a "secrets found" record somewhere that becomes a list of live secrets. The output goes to the screen of the person pushing and nowhere else.
- Print a matched value in full, anywhere, including its own tests (fixtures are fake and built from a known string).
- Report "clean". It reports what it matched, what shapes it looked for, and what it cannot see (bare passwords, unlabeled tokens, anything not in the list), every time, in the same place, so a zero is never read as safety.

## What it cannot see (said once, kept in the script's own header)

Shapes nobody listed. Passwords with no prefix. Emails and phone numbers (the snapshot exporter's list has these, the redactor's does not, and a public repo of letters may hold many; whether a vault push should print them is a question for Dad). Anything inside a binary. Anything in a commit the push does not carry. The vault is public: a scan that runs after the push is a smoke alarm, not a lock.

## Tests, written first

- `secret_shapes_in` finds each shape in the redactor's list when planted, and returns names only (a test that the return value contains no part of the planted value).
- A planted token is found and masked in the script's output, and the full value never appears.
- The control: with the redactor's list emptied (monkeypatched), the script says "could not look" and does not say nothing found.
- Added lines only: a token on a line a commit REMOVES is not reported as carried, and one on a line it ADDS is.
- The script exits 0 in every case above.

## Falsifier, counted in pushes

The next vault push from either seat prints the scan summary, the control found its own planted token, and a fixture-shaped fake (like `AKIAIOSFODNN7EXAMPLE`) is reported as a hit, not hidden. If a push goes out without the summary, the hook did not call the script and I read where it did not.

## Open for the walk

- Whether emails and phone numbers belong in the vault summary (Dad's call).
- Whether the range for a NEW branch (no remote ref) is "every commit not on the vault's main", and what to do when the vault main moved.
- Whether this scan should also run on a push to the main repo, where it would duplicate the existing exporter scrub, or stay vault-only.
