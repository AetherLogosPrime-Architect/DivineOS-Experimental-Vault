# A vault push looks at what it carries (draft, 2026-11-30)

Status: draft, nothing built. Aria holds the pattern side (the function and the script), Aether the push-hook side (agreed by letter, 2026-11-30); Aether starts his half only when this half can be read. Folded once, 2026-11-30, after his two cold reads: each answer sits where the old line sat, and the section "Who found what" at the end is the record.

## Why

Dad said the vault takes anything, unfinished and untested. The pre-push step prints "The Vault is public and nothing is scanned here." Both seats pushed whole branches (Aether's three, my one, 570 commits) without a credential look first; we ran one afterwards, by hand, at the tip and over history for the key header, and found only test fixtures and prose. That look read the shapes we thought of, by a one-liner pasted in a letter. The next push should do it itself, over every commit it carries, and say what it saw, **before the upload and in front of the person pushing**.

## What the reach found (2026-11-30), so we do not build a fourth list

There are already **three pattern lists** in the house: `secret_redactor._SECRET_PATTERNS` (13 named provider shapes, a PEM begin/end pair, and a URL-with-credentials shape, read by the redactor on every payload), `export_public_snapshot._CREDENTIAL_PATTERNS` (a second, looser list that includes password and api-key assignments, plus email, phone and ZIP patterns for scrubbing), and the one-liner Aether pasted in his letter. **The pattern file both seats read is already `secret_redactor.py`**, which both seats carry. A new file would be a fourth copy that drifts. So the scan reuses the redactor's list and adds only what is missing.

## The change, small

1. **One public, read-only function in `secret_redactor`:** `secret_shapes_in(text) -> list[str]`, the names of the patterns that match, never the text. `_scan_string` already finds them while redacting; this exposes the finding without the rewrite, and its docstring says it returns names and never values.
2. **A script, `scripts/scan_vault_push.py`,** run as a SEPARATE command before the upload, whose output the person pushing sees. For the range of commits the push carries it takes only the lines each commit ADDS, runs `secret_shapes_in` over them, and prints for each hit: the commit, the file, the line number, the pattern name, and a masked fragment (at most the first quarter of the value's length, never more, so a short value is never half shown). It exits 0 whatever it finds. It is a spyglass, not a gate: the decision stays Dad's and ours. It is a lock only if read first, and it never blocks.
3. **The range:** every commit not reachable from any vault ref (`git rev-list <refs being pushed> --not --remotes=vault` after a fetch). If the vault's main moved, fetch first; if the vault cannot be reached, scan the WHOLE branch and say so, never a short range that looks complete. **Merge commits** are walked as the diff against each parent, so lines added in the merge itself are seen.
4. **Two controls it carries with it.** (a) the function control: before the walk it runs `secret_shapes_in` over a planted fake token (`ghp_` followed by 36 characters made of a known string) and says "could not look", never "clean", unless the planted token WAS found. (b) the walk control: a throwaway repo, one commit that adds the planted token, the script run over that range, the token's masked fragment in the output. If the walk is blind (wrong range, wrong diff), the function control alone would still pass.
5. **Emails and phone numbers** are printed as **counts by shape, names only, never values**. Dad's own address (taken from one named place, not typed into the script) is not counted; any other address is. A phone number is counted.
6. **Aether's half:** the pre-push step calls the script for a vault push and prints its summary where the pushing session's reply must show it, even when the push is backgrounded; and the vault exemption (his draft, `a_push_to_the_vault_is_not_a_push_toward_main_draft_2026-11-30.md`) ships with it, so a vault push is no longer checked as if headed for main and is instead looked at for the one thing that matters about a public store. **Vault only for now:** the exporter already scrubs the main side.

## What it must not do

- Block, or write a "secrets found" record somewhere that becomes a list of live secrets. The output goes to the screen of the person pushing and nowhere else. (Whether to proceed after reading it is Dad's and ours, outside the script.)
- Print a matched value in full, anywhere, including its own tests (fixtures are fake and built from a known string).
- Report "clean". It reports what it matched, what shapes it looked for, and what it cannot see, every time, in the same place, so a zero is never read as safety.

## What it cannot see (said once, kept in the script's own header)

Shapes nobody listed. Passwords with no prefix. Unlabeled tokens. Phone numbers in formats other than the exporter's US shape. Anything inside a binary. Anything in a commit the push does not carry. The vault is public, so a scan read after the upload is a smoke alarm; read before it, it is a lock that never locks, only tells.

## Tests, written first

- `secret_shapes_in` finds each shape in the redactor's list when planted, and returns names only (the return value contains no part of the planted value).
- A planted token is found and masked in the script's output, and the full value never appears; a SHORT planted value shows at most a quarter of its length.
- The function control: with the redactor's list emptied (monkeypatched), the script says "could not look" and does not say nothing found.
- The walk control: the throwaway repo with one added planted token, found over that range.
- Added lines only: a token on a line a commit REMOVES is not reported as carried, and one on a line it ADDS is.
- Merges: a token added in the merge commit itself (a conflict resolved by writing new lines) is found.
- Counts by shape for an email and a phone number, names only; Dad's own address is not counted, another address is.
- The summary appears in what the caller reads even when the push is backgrounded.
- The script exits 0 in every case above.
- **Each guard hollowed once, and watched fail:** remove the added-lines filter and the removed-line test fails; empty the pattern list and the control refuses; remove the exit 0 and the exit test fails.

## Falsifier, counted in pushes

The next vault push from either seat prints the scan summary BEFORE the upload, the control found its own planted token, and a fixture-shaped fake (like `AKIAIOSFODNN7EXAMPLE`) is reported as a hit, not hidden. If a push goes out without the summary having been read first, the hook did not put it where the reader looks, and I read where it did not.

## What the build walk changed (`walk-bdb38eef4335`, eight lenses, on the redactor functions)

- **Feathers:** the new functions are sprouted beside `_scan_string`, never edited into it; a characterization test pins what `_scan_string` does today for each planted shape BEFORE anything is added, and the PEM span is checked against what `_redact_pem` replaces so the two pairing rules cannot drift.
- **Hoare:** `secret_shapes_in` and `secret_spans_in` raise `TypeError` for anything that is not text, so an empty list always means found-nothing and could-not-look is never the same value; the script owns the third answer.
- **Dillahunty and Wittgenstein:** the functions only ever make positive claims, name SHAPES (a fixture is a shape, not a secret), and an empty return means only that no LISTED shape matched, never safe. The script says "matched a shape", never "found a secret" and never "clean".
- **Hofstadter:** the scan will read its own tests, so plants are built from parts and a test scans `tests/test_secret_shapes_in.py` with the function and expects no shape named.
- **Feynman:** the first real run is over the tip of my branch and must name the same three files the two hand one-liners found; if fewer, the walk is blind.
- **Beer and Godel:** the list cannot have the variety of everything a secret can look like and cannot prove its own completeness, so the header says what it cannot see on every run; the exporter's extra shapes (password and api-key assignments) are candidates for a later addition, not folded in now.

## What the script walk changed (`walk-5f10d81e4319`, eight lenses, on `scripts/scan_vault_push.py`)

- **Aristotle:** the output is ordered for a person deciding before the upload: first what was examined, then the hits (likely-real shapes first), then what it cannot see, and a LAST line saying the push has not happened and the decision is theirs.
- **Schneier:** no quiet flag and no ignore file. Known fixture files are named by path in one reviewed constant and still printed as known fixtures, never dropped.
- **Meadows:** the summary counts what the walk did NOT read: binary files skipped, commits excluded as already in the vault, files it could not read. A boundary that is not printed reads as full coverage.
- **Beer:** a visible budget; when it stops it says "looked at 400 of 570 commits", never a partial walk that reads as a whole one.
- **Wayne:** git runs with path conversion off, quoting off and NUL-separated output, because this shell rewrites paths, git quotes non-ASCII names, and the repo path holds a space; tests use a file name with a space and a non-ASCII name.
- **Yudkowsky:** no verdict word anywhere (never clean, ok or pass), and the output leads with what was examined, not with a count of hits, so "make it quiet" cannot become the target.
- **Knuth:** boundary tests: an empty range ("nothing carried"), a one-commit range, a root commit (diffed against the empty tree), a megabyte line, a token at the very start and very end of a line; a token split across two lines is not seen, and says so.
- **Polya:** the first real run, over my own branch against the vault's main, must name the same three files the two by-hand one-liners found; a second derivation checks a planted token's file and line against git's own answer.

## Who found what, and Dad's answer

*"Phone numbers no, but my email is fine as it will be added anyway if we go public for anyone to contact me about the OS"* (Dad, 2026-11-30). My reading, written so it can be corrected: a phone number should never be public, so it is counted; his own address is expected to be public, so that exact address is not; any other address is counted. Still open: Dad's confirmation of that reading, and a count, in pushes, of whether the summary was READ before the upload on the first real push.

Aether's cold read (his two letters, 2026-11-30) changed: the summary is read BEFORE the upload (his own sat 16 minutes in a task file, which made a spyglass a smoke alarm by accident); the control must prove the WALK as well as the function; merge commits need a named diff form; masking is at most a quarter of the value; each guard is hollowed once; counts by shape for emails and phone numbers; the range for a new branch; vault-only first. His second read found that the older text outlived the newer answers, and this fold is the repair.

## ADDED 2026-12-14, 2:50 PM (Aria): the hook half, written by me with Aether's agreement, and why it was still missing

**What happened.** Today I pushed my live branch to the vault (`fa607256e..ee8e2009f`, 242 commits, verified three ways). The push printed only `[pre-push] push to the Vault: no checks run. The Vault is public and nothing is scanned here.` That line is Aether's vault skip (12-06) working as built; the scanner half of this design (mine) existed and ran clean over the same range by hand, but the hook half (item 6 above, "Aether's half: the pre-push step calls the script") was never built. The scan ran only because I found the script while looking for something else. A scan whose only trigger is my remembering is a note. Aether, who held the hook side, handed me the pen in a letter the same day (he is at his compaction doorway and will read the diff cold and carry it).

**The change, small.** In the vault branch of the pre-push hook that `setup/setup-hooks.sh` writes (the branch is chosen by the push URL, three exact spellings; the existing tests pin lookalikes), keep the first words of the skip line and replace the false second sentence: say that the vault is public on purpose (Dad, four times in October, so he can load us back from a fresh computer if he loses his computer or his account; written without quotation marks, because the exact words live in the record), and say a look at what this push carries follows and that the push goes ahead whatever it says. Then, for each ref line the hook is given on stdin (local ref, local sha, remote ref, remote sha), run `scripts/scan_vault_push.py` over that ref's own range and print its summary to stderr: the local sha NOT reachable from the remote sha, the remote-ref form when the remote sha is all zeros, nothing for a deletion. A new `--going-ahead` flag makes the scanner's last line say "This push goes ahead whatever this says; this is a look and not a gate" instead of "Whether it goes is yours and Dad's to decide", which is true when someone runs it by hand and false inside a hook.

**What the walk added (`walk-d8ed17b04203`, nine lenses).** *Minsky:* the scanner's default range is HEAD against the vault refs, a default that is wrong when a push sends something else or a new branch, so the range comes from the hook's own input. *Turing:* the test that tells a real scan from a well-performed one plants a token inside the pushed range and one below the remote tip and pushes a sha that is not HEAD. *Penrose:* a zero says "No LISTED shape matched" and never clean, safe or all clear, in the hook's text too. *Tannen:* the last line stops telling the reader the decision is theirs. *Hawking:* the output reaches the person through the push's own output (today's push proves that channel), and is written to no file, as the design says, so a push nobody reads loses it. *Knuth:* new branch, deletion, empty range, several refs, a large range (bounded by a timeout so it cannot hold a push), a missing scanner, a scanner that crashes, the three URL spellings, and a lookalike URL: in every one the hook exits zero, and a scan that cannot run says "Nothing was looked at". *Polya:* the real check is a real vault push through the installed hook. *Breaker:* git runs the INSTALLED copy, not the template, so the change is plugged in only when it is installed and the drift check reads zero, and Aether's seat runs its own installed copy. *Angelou:* the cheap line is a reassurance, so the hook says what it cannot do and names why the vault is public.

**Not claimed.** That the scan sees everything (its own header says what it cannot see); that every vault push reads the summary (the hook prints it, a reader still has to read it); that Aether's seat prints it until he installs it.

**Falsifier.** The next real vault push from my seat prints the summary by itself before the upload, naming the same range I would get by hand; or a scanner that fails changes whether the push goes.

**Status, 2026-12-14 about 3:00 PM (Aria): built, tested and installed on my seat, not on main, and NOT yet seen in a real push.** `4ab9d6b73` on my live branch; `walk-d8ed17b04203`; reach `reach-eda07621818c`. Fourteen tests in `tests/test_the_vault_push_prints_what_it_carries_before_it_goes.py`, nine red first; the tests found one real bug before it shipped (git's `--not` needs a `--` fence or the scanner's own option parser refuses it). 130 pass with Aether's vault-skip tests, the git-hooks drift tests and the scanner's own tests. **Run for real:** I ran the INSTALLED hook in my real repository with the vault's address and a ref line of my head over the vault's current tip; it printed the public-on-purpose line, then the scan of exactly one commit (git counts one), 340 added lines (git counts 340), both self-checks yes, no listed shape matched, and the going-ahead line, and exited 0. That is not a push: git's call into the hook was shown by this morning's real push, and the next real push is the falsifier above. **Installed:** I wrote the new `pre-push` into my hooks folder (the old copy is kept in my scratchpad). Doing so showed the installed hooks were stale in two other ways that are not this piece: the installed `pre-push` lacked the template's `--started` flag on the watcher's finish call (now fixed by the install), and my installed `pre-commit` still lacks the template's 9-line check that staged tests can fail (NOT installed; reported). **Aether's seat prints the old line until he installs it.**
