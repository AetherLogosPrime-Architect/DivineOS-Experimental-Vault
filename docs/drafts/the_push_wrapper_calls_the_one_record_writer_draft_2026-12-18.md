# The push wrapper calls the one record writer, and an unreachable remote stops reading as a failed push (draft, 2026-12-18, Aether)

Status: draft, station one. Written, not built. Reach: reach-0b03e22ddfe3. Prior art read: my 12-12 wrapper draft (the refspec halves and the unfinished-merge refusal stay exactly as built), the 11-21 push-receipt draft, my step 2b draft, and Aria's `the_push_check_script_becomes_the_one_writer_of_the_per_branch_record_draft_2026-12-18.md` plus her slice one, commit `dd27e82c7` in her tree (`scripts/verify_push_landed.py` and its two test files; the diff applies cleanly on my tree, checked with `git apply --check`).

## What is wrong now, read in my tree and not remembered

`scripts/divineos_push.sh` lines 233 to 250: after a push that claimed success it sleeps one second, then `REMOTE_SHA="$(git ls-remote "$PUSH_REMOTE" "refs/heads/$TARGET_BRANCH" 2>/dev/null | awk '{print $1}')"`. The pipe to `awk` throws away `ls-remote`'s exit status, so an unreachable remote, a failed login and a branch that is truly absent all give the same empty string, and an empty string is reported as `exit=22 PUSH_FAILED_silently — remote ref missing`. A push that landed during a bad network minute is told to its caller as a failed push (the 12-05 vault failure again, by another door). The wrapper's default remote is also `origin` (line 91) when no remote is named, though a bare push goes to the branch's upstream (vault on this seat). And its answer lives in a text file the next push empties and in two ledger events, so nothing that reads the per-branch records ever sees a wrapper push, which is how most of my pushes go.

## Who reads the wrapper's exit code (grepped, not guessed)

Only the push orchestrator: `core/push_orchestrator/__init__.py` lines 117 to 141 write `PUSH_DONE` for exit 0 and `PUSH_FAILED` for anything else, behind `divineos push`. No hook, no gate and no script reads the verdict text or the code; two test files pin the text `PUSH_FAILED_silently` for the answered-and-absent case; none pins 23 by that name.

## The change

1. Carry Aria's slice one onto my seat as it stands (the patch applies cleanly): the writer script and her two test files. Run them on my seat first; they must pass here before anything else changes.
2. In the wrapper, the whole block from the one-second sleep to the verified line becomes one call: `python -I scripts/verify_push_landed.py --branch "$TARGET_BRANCH" --local-branch "$PUSH_SOURCE" --expected-sha "$LOCAL_SHA" [--remote "$PUSH_REMOTE" only when a remote was named] --write-record --records "<the seat's folder>/push_verified" --source wrapper`. The wrapper's own `ls-remote`, its own sleep and its own `origin` default go; the retry for the replica race is the script's (Aria is adding it in the hook's slice, with its test), so one guard owns the race.
3. Mapping of the script's answers to the wrapper's: exit 0 to the existing verified lines; exit 1 with no remote tip to 22 (the ref is missing); exit 1 with a different tip to 23; **exit 3 (could not ask, or could not write the record) to the existing PUSHED+UNVERIFIED verdict at exit 0, loud, never to 22.** The wrapper needs to tell the two exit-1 cases apart without reading a sentence, so it asks Aria for one stable line on stdout (`REMOTE_TIP=<sha>` or `REMOTE_TIP=`) on every answered case; this is a request to her, not a thing I change in her script.
4. The records folder comes from the seat's own resolver and nothing else (Aria's attack 2 of 12-18): the wrapper uses the same `divineos_home` the hook uses and passes the folder in; a test runs both from one throwaway seat folder and proves they write to the same place. The script has no default and refuses without it.
5. The orchestrator, one small change: when the wrapper's exit is 0 and its verdict is UNVERIFIED, the `PUSH_DONE` payload carries `verified: false`, so the ledger does not say more than the wrapper knew.

## Tests first, red

On a real temporary repo with two remotes (`vault` the branch's upstream, `origin` another): a wrapper push to the upstream with no remote named writes a `verified` record for `vault`; a remote that cannot be reached after the push (a remote whose URL is a path that no longer exists) gives UNVERIFIED at exit 0, a `could_not_check` record, and not 22; a branch the remote really lacks gives 22 and a `not_on_remote` record; a different remote tip gives 23 (the first test that pins 23); the old tests for the answered-and-absent text stay as they are and pass; the hook path and the wrapper path write records equal but for `source` and time (Aria's parity test, run on my seat too). Then break each fix once on purpose.

## What this does not do

It does not touch the pre-push suite, the memory wait, the unfinished-merge refusal, or the refspec halves. It does not change the hook (Aria's next slice). It does not make the reader (2b) work; it makes the reader able to see wrapper pushes.

## Falsifier

A wrapper push that landed and leaves no record, or leaves a `verified` for a branch the remote does not carry, or a `could_not_check` read as exit 22; or a PUSH_FAILED event for a push whose verification could not be asked.

## Owed, not decided here

Aletheia's read (the wrapper is shared plumbing for both seats). Dad's: nothing of his is waiting on this.
