# The old push-check script becomes the one writer of the per-branch push record (draft, Aria, 2026-12-18, 1:15 AM)

Status: draft for Aether to attack and Aletheia to audit. Written, not built.

## What exists, read from the files and not remembered

`scripts/verify_push_landed.py` (June 2026, Aletheia's slip of 06-04). One branch, one `git ls-remote`, compared with local HEAD or a given sha. Exit 0 only on a match. It writes nothing. Its only mention outside its own test is a comment line in `scripts/ready_pr.sh` listing it among the push tools, so it has no real caller; the landed-claim gate's refusal text names it as the remedy and nothing else does.

What is wrong with it, all things the repaired hook already fixed:
- A failed ask returns nothing and prints "does not exist on remote, the push likely did not land": could-not-look and did-not-land are one message.
- The remote defaults to `origin`.
- A match is accepted on a prefix in either direction (`rsha.startswith(expected) or expected.startswith(rsha)`), so a one-character `--expected-sha` passes.
- No `remote_tip`, no `source`, no record.
- Its tests (`tests/test_verify_push_landed.py`) mock `subprocess.run` and never touch a real remote; one of them, `test_main_accepts_short_sha_prefix`, pins the prefix match on purpose.

## The change

One writer. The script keeps its command line and gains a mode that writes the per-branch record the hook already writes (`<divineos_home>/push_verified/<remote>__<branch>.json`, the same fields, `remote_tip` included) plus Aether's `source` (`hook`, `wrapper`, `hand`).

- Three exit codes: 0 the remote's tip is the pushed sha; 1 the remote answered and it is not (absent or another tip); 3 the question could not be asked. The existing 2 (print-only, ref missing) stays.
- Remote resolved in git's own order (`branch.<name>.pushRemote`, `remote.pushDefault`, `branch.<name>.remote`, the only remote), and could-not-check when nothing picks one. The same logic as the hook; written once.
- A short `--expected-sha` is accepted ONLY for the explicit argument, only when 7 or more hex characters, and only as a prefix of the remote's tip. The record writer always uses the full local tip, so no prefix ever lands in a record.
- Atomic write, short file names with the whole remote and branch inside the record, exactly as in the hook.

The hook and Aether's wrapper both call it: one writer, one format, and the gate's remedy text finally names a check that leaves a record behind (Aether's attack-1 shape).

## Order of build (nothing here is built)

1. Real-git tests first, red: a bare remote, the script run for each state (match, miss, absent, remote not configured, could-not-check, vault-style upstream, `HEAD:name`), writing and reading the record. The old mocked tests stay as they are until the new ones pass; then the prefix test is updated deliberately.
2. Move the logic out of the hook's embedded python into the script; the hook calls the script and keeps nothing of its own except reading the command.
3. Measure the cold start on both seats before the hook calls it (Aether's point 2); if it is slow the hook writes a thin `could_not_check` record ("started") first and the script replaces it, so a timeout leaves an honest note.
4. Aether takes the wrapper: calls the script, fixes the `origin` default at his line 91.
5. Break each fix once on purpose, as with the hook.

## Changes after Aether's cold read (1:16 AM, all four taken)

1. **The wrapper's own `ls-remote` block goes; it does not call the script in addition.** `divineos_push.sh` (lines ~223 to 253) has its own check and its own exit codes (22 missing ref, 23 sha mismatch). Two verifiers of one push bring back the two-truths bug the first time they disagree. The wrapper makes ONE call to the script and maps its three exit codes to its verdict lines; the tests that pin 22 and 23 tell us if that broke. (Aether builds it on his seat.)
2. **One resolver of the seat's folder.** The caller passes `--records <dir>`, resolved once where the seat is known (the hook and the wrapper already know it), and the script refuses to guess. A test that the shell resolver and the Python resolver return the same path on each seat. This is the 2026-08-18 lesson: the records that went to a folder nothing read.
3. **Two more checks on the test side.** (a) The writer is never given a prefix and never records one: a test that tries and fails. (b) The remedy text the gate prints names a command that, run exactly as printed in a throwaway repo, writes a record: a test that executes the printed command, so the text and the script cannot drift apart again.
4. **Standard library only on the writer path.** It must not import `divineos`, so it does not reopen the two-environments question (the cpu and the cuda interpreters on my seat, a system Python on his). Tested by running it with `python -I` from a folder with no install.
5. **A `pr_state` field** (`merged`, `open`, `none`, `unknown`), filled only when the check is run by hand or by the gate's remedy for a branch absent from the remote, and left `unknown` on the hook path (ten seconds, no business calling `gh`). A `not_on_remote` record for a branch with a merged PR is then readable as "landed by merge", not as a miss. This keeps the merge case in the record and out of the gate's logic.
6. **A record speaks only for its own sha** (both our refinements, written here so the writer's tests cover it): the writer records the pushed sha; a reader compares it with the local tip at claim time.

Measured, by Aether, on his seat, one run per remote and three of the start: Python plus the one import the hook's parser needs about 0.2 s; one `ls-remote` 0.8 to 1.1 s. So about 1.3 s for one check; the bad case (up to 15 s on a slow network) stays could_not_check. Not repeated on a bad network yet.

## What the closed walk changed (walk-b3119705dee1, ten lenses, 3 AM)

- **Step 0, before anything is built: I read the wrapper's own check block and the tests that pin its exit codes 22 and 23, myself** (Polya: I had taken Aether's description of it). The mapping from the script's three exit codes to the wrapper's verdict lines is written from what is there.
- **Define "verified" narrowly** (Aristotle): the remote's tip equals the pushed full sha, nothing else. A descendant tip is read from `remote_tip` with an ancestor test; a merged branch from `pr_state`. Three separate named facts, not one word.
- **No default for the records folder** (Breaker): without `--records` the script refuses with exit 3 and a reason, and a test runs it with the argument missing and with a folder that is not the seat's and fails if either writes. Until a test proves the hook's record comes from the script (make the script absent, watch the hook fail loudly), the hook keeps its embedded writer.
- **No prefix mode at all** (Carmack): flexibility is a wish, not a constraint. Any short input is resolved to a full sha locally with `git rev-parse` before comparing, so the comparison and the record are always full length. The old prefix test is changed deliberately.
- **A failure to write must be loud where it is read** (Beer, Taleb): exit 3 with a reason, and the caller records the failure as an event, so a gate that finds no record can tell never-checked from could-not-write.
- **An invariant inside the writer** (Popper): it refuses to write `verified` unless the remote tip it just read equals the sha; a test that tries to force a false `verified` must fail.
- **A cross-path test before the wrapper changes** (Peirce): push one branch through the hook path and through the wrapper to a throwaway bare remote and compare the two records field by field; they may differ only in `source` and the time.
- **Keep the wrapper's contract** (Jacobs): its exit codes 22 and 23 are what the people who built around the old script rely on; map them, do not change them.
- **Close the unobserved routes** (Meadows): the hook reads the `git -C <dir> push` form too, and a count of "a push the ledger knows happened but no record exists" becomes the signal that pushes are relocating.
- **A late older write cannot produce a false verified** (Taleb): a record speaks only for its own sha and the reader compares it with the local tip. Robust, not antifragile; said so.

## The first slice, as tests (written 3:20 AM; the build is not started)

The script gains one mode and keeps its old one. `--write-record` (which requires `--records <dir>`) writes the per-branch record; without it the script is the old check that prints and writes nothing. Options added: `--local-branch` (the local branch whose tip is the pushed sha, default the same name as `--branch`, for `HEAD:other`), `--source hook|wrapper|hand` (default `hand`), `--pr-state merged|open|none|unknown` (default `unknown`, supplied by the caller for now; looking it up is a later slice). `--remote` is no longer defaulted to origin: omitted, it is resolved in git's own order and, when nothing picks one, the answer is could-not-check. Exit 0 verified, 1 the remote answered and it is not, 3 could not be asked or could not write; the existing 2 (print-only, ref missing) stays.

Tests (all real git and real bare remotes, the script run with `python -I`, in `tests/test_the_push_check_script_writes_the_record_and_never_a_false_verified.py`): each of the three answers; the sha is the branch's own tip and not HEAD; a differing remote tip is named in the record; an unreachable remote is exit 3 and never described as a failed push; an unconfigured but reachable remote is never contacted; git's remote order (a vault-style upstream); no way to pick a remote is could-not-check; no default records folder; an unwritable records folder is loud; a short sha is resolved to the full sha and never recorded short; a one-character sha never passes; a wrong sha is not verified; the writer function refuses to write `verified` when the tips differ; standard library only; runs from a folder with no install; `source` and `pr_state` carried with honest defaults; file names short and the whole remote inside the record; no temporary file left; check-only mode writes nothing; and the script and the hook write the same record for the same push.

The old mocked tests (`tests/test_verify_push_landed.py`) are not touched until the new ones pass; then the prefix test is changed on purpose.

## Slice one is built (commit dd27e82c7); slice two, written 3:35 AM

Slice one: the script, 33 tests, ten breaks caught. Not called by anything. Slice two is what plugs it in:

1. **The script owns the retry for the replica race, once.** `--retries N` (default 1) and `--retry-sleep S` (default 0). It asks again only when the answer is "the branch is absent" or "the tip differs" (a lagging copy can say that for a push that did land); it never asks again after a FAILED ask, because a network failure will not clear in two seconds and a retry loop would hide it. `not_on_remote` is only recorded after the last try, never earlier. The hook passes its three tries and two seconds; the wrapper passes its own numbers in place of its `sleep 1`, which goes. Tested without faking lag: the test starts the script with several tries and pushes the branch from the test partway through, and expects `verified`; and the reverse, no push at all, expects `not_on_remote` and that the elapsed time is at least the sleeps (not earlier).
2. **One stable stdout line for the wrapper (Aether's request):** in every ANSWERED case the script prints `REMOTE_TIP=<sha>` (`REMOTE_TIP=` when the branch is absent); in a could-not-check case it prints none, so no line means it could not ask. The wrapper reads a value, not a sentence.
3. **The hook calls the script and loses its embedded checker and writer.** It keeps what only it can do (read the command with the house's command reader, resolve `HEAD` to the checked-out branch, keep the name in `HEAD:name`), and passes `--write-record --records <seat folder> --source hook --retries --retry-sleep` to the script, found next to the hook's own folder. If the script is missing the hook says so loudly on stderr and writes nothing; it never falls back to a second writer, which would be two truths again.
4. **Tests that already exist are the proof:** the thirty-odd hook tests (every row of what the hook may and may not record) must pass unchanged, which is the strongest evidence the swap changed no behaviour; the new ones are the missing-script test, the retry pair, the stdout line in four cases, and a race of several writers on one record file (valid JSON always, last writer wins, no temp file left). The Windows rename-over-an-open-file case is exactly what such a race can show.
5. **Not done in this slice:** the wrapper (Aether's), the reader (his 2b), the first real push seen firing.

## Falsifier

A record exists for a push that did not land; or a wrapper push and a hook push of the same branch and sha leave records that differ; or the hook, once it calls the script, writes nothing on a push that the old embedded writer would have recorded.

## Not decided, and who decides

How the gate USES the record is Aether's step 2b and the two sealed rounds we ran tonight. The joint rule so far (not yet built): when the meaning reader cannot tell which push, the house runs the stretch's checks; all verified frees the sentence; anything else refuses, naming the branches and asking the next sentence to say which branch and sha. Open and measurable: whether running those checks fits the Stop path's time.

## Honest limits

Written, not built, not plugged in. The old script's tests use mocks and I have not yet decided whether to keep them or replace them with real-remote ones (leaning replace once the new ones pass). The 10-second harness limit on the hook is a fact I have not measured against Python start-up on either seat.
