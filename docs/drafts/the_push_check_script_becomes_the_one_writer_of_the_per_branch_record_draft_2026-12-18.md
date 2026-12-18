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

## Falsifier

A record exists for a push that did not land; or a wrapper push and a hook push of the same branch and sha leave records that differ; or the hook, once it calls the script, writes nothing on a push that the old embedded writer would have recorded.

## Not decided, and who decides

How the gate USES the record is Aether's step 2b and the two sealed rounds we ran tonight. The joint rule so far (not yet built): when the meaning reader cannot tell which push, the house runs the stretch's checks; all verified frees the sentence; anything else refuses, naming the branches and asking the next sentence to say which branch and sha. Open and measurable: whether running those checks fits the Stop path's time.

## Honest limits

Written, not built, not plugged in. The old script's tests use mocks and I have not yet decided whether to keep them or replace them with real-remote ones (leaning replace once the new ones pass). The 10-second harness limit on the hook is a fact I have not measured against Python start-up on either seat.
