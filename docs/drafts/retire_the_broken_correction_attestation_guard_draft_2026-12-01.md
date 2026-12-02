# Retire the correction-attestation guard (draft, Aria, 2026-12-01, nothing built)

Station 1. Searched the drafts folder first: no earlier draft on this guard (one unrelated draft mentions the word). Dad 2026-12-01 10:06 PM: the guard "feels like its been superceded anyway", and "the only thing that truly needs pulled is making sure when either of you fix something its addressed at the root cause of the issue not just a surface fix otherwise that guard can go". This is the retirement of `.claude/hooks/andrew-correction-attestation.sh`, which Aether already retired in his tree (commit 0ace3173d). A retirement is part of the code sync, so it is not a new build.

## What I checked in my copy (read it and ran its output, not only its comment)
The guard denies substantive tool use while any of Dad's corrections are open and no attestation exists for the day. Its refusal text is built in an unquoted heredoc whose `\\\"` becomes a bare quote, so the JSON it prints does not parse (python `json.load` fails at line 5, column 250: "Expecting ',' delimiter"). Aether's finding is true of my copy: a refusal nobody can read cannot block. Its newest daily stamp on disk is from 2026-11-16, so it has not completed its own routine since.

## The condition Dad set, and where it is already held
"Fixes must be addressed at the root cause, not the surface" is held at three points that already run:
1. `root_cause_before_fix` (the build-flow door asked for it tonight before an edit to a hook file): a record of the cause, citing something read after the failure.
2. The commit check `scripts/check_root_cause_audit.py` (the newer version carried from Aether tonight): a commit that touches `src/`, `.claude/hooks/` or `scripts/` needs a `Root cause:` line or `No fault fixed:` line of 30 or more characters.
3. `divineos correction`: it refuses to file without `root cause:`, a structural fix or behaviour change, and positives.
What none of them can prove: that the stated root cause is TRUE. They show the question was asked and answered in view. Naming that limit is part of the record.

## What the retirement touches (my tree)
- `.claude/hooks/andrew-correction-attestation.sh`: MOVED to the attic, not deleted and not left in the hooks folder. Dad 2026-12-01 10:21 PM: what gets retired is removed from the OS and put into the archives, no hoarding. Destination: the existing `archive/superseded/` tree, keeping the same relative path (`archive/superseded/.claude/hooks/andrew-correction-attestation.sh`), with the reason and date in a one-line note beside it, so it can be restored and nothing living points at it. The house convention, read in `archive/superseded/README.md`: (1) name what replaces it and check the replacement really does the job (its caller, its tests) — here, the three root-cause checks below, plus Aether's retirement as the other half; (2) `git mv` the file and its tests under `archive/superseded/`, keeping the original path, so history follows; (3) add one append-only row to `archive/superseded/LEDGER.md`: what it was, what replaced it, why. Nothing under `archive/` runs or is imported.
- its registration in `.claude/settings.json` (line 173)
- the line in `.claude/hooks/resolver-health-check.sh` that expects it
- the comment in `src/divineos/cli/__init__.py` (line 73) that describes it, plus any test that names it (`tests/test_gate_remedy_reachability.py` first, to look at)
- Order: carry Aether's retirement as ONE change with its tests, then run the neighbours, then his CARRIED line, then it goes up.

## The real list of places that name the guard (searched 2026-12-02 3 AM, whole tree, source and scripts and docs and tests; backups excluded)
Hook file; `.claude/settings.json:173` (registration); `.claude/hooks/resolver-health-check.sh:33` (expects it); `src/divineos/cli/__init__.py:73` (a comment); `scripts/guardrail_files.txt:155`; `scripts/hook_bypass_commands.txt:8` (a comment); `scripts/refusal_behind_failsoft_baseline.txt:86`; `docs/AUTOMATION_REGISTER.md:78`; `docs/hook_migration_tracker.md:127`; and three tests that list the hook by name (`test_every_refusing_hook_says_what_did_not_run.py:184`, `test_gate_deny_message_has_remedy.py:60`, `test_gate_deny_messages_name_remedy.py:564`). Four `.bak` copies of settings files also name it; backups are for Dad and Aether to rule on, not mine. Baseline before any change: the three tests plus `test_gate_remedy_reachability.py` give 128 passed, 89 skipped.
Order (Lamport, walk-712a506ffc00): replacement verified live; registration out of settings.json; THEN the hook moves to `archive/superseded/` with its ledger row; then the lists, the health check, the comment, the docs, the three tests; then the same four tests again and the resolver health check.

## Not decided
Whether to keep a working replacement for the intent "a correction must change something". Dad says the guard can go if the root-cause rule is held, and it is held at the three points above; I do not propose a replacement.
