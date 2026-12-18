# The push marker goes to the right seat's folder, one per branch, and a quoted push cannot overwrite it (draft, 2026-12-17, Aria with Aether)

**Why now.** Dad, 8:56 PM: *just plug it in already.* This is step 2a of the landed-claim plan (the shape is in `the_house_reads_the_remote_and_the_landed_claim_gate_stops_judging_words_draft_2026-12-05.md`, amended today): the house already has a hook that asks the remote after every push and writes the answer down, and nothing reads the answer, and the answer is not safe to read. Aether takes 2b (the gate reads it); this is the hook.

## What I found, read from the code and not remembered

`.claude/hooks/verify-push-landed.sh` (PostToolUse on Bash; built 2026-06-04 after three slips at the push boundary) writes `last_push_verified.json`. Nothing in the repo reads the file; Aether grepped it and so did I.

1. **It writes to a folder with Aether's name hard-coded** (`STATE_DIR="$HOME/.divineos-aether"`, line 75). All three copies I read carry it (this seat, my router worktree, his tree). So both seats' pushes land on one sticky note in the one folder nothing else reads. The house wrote this lesson down on 2026-08-18 (`core/paths.py`, `member_home`): three shell hooks had built `~/.divineos-aether` by hand, six weeks of writes went into a home nothing reads, and those hooks were to ask the resolver. This one was not converted. `_lib.sh` already offers `divineos_home()` (the shell mirror, same resolution order), and this hook already sources `_lib.sh` on line 34.
2. **A command that only names a push overwrites a real result.** The marker on this machine now says `skipped`, "SKIP no push verb", written by `divineos reach open "…git push…"`. The cheap relevance check is a substring test (`*"git push"*`), and every parse failure writes `skipped` over whatever was there.
3. **A redirection becomes the branch.** `git push > /tmp/p1.log` was read as remote `>` and branch `/tmp/p1.log`; the stale marker in `~/.divineos-aria/` shows it. The parser strips flags but not redirections or anything after `&&`, `;` or `|`.
4. **The existing test pins the wrong folder on purpose.** `tests/test_verify_push_checks_the_ref_that_was_pushed.py` reads `home/.divineos-aether/last_push_verified.json`. It has to change with the path, deliberately.
5. **One file means two pushes overwrite each other.** The write is `cat > "$MARKER"`, not atomic and not per branch.
6. **A push through `divineos push` or `divineos_push.sh` has no literal `git push` in the command**, so this hook never fires for it. Those pushes write PUSH_QUEUED, PUSH_RUNNING, PUSH_DONE and PUSH_FAILED to the ledger (read from `divineos push --help` and the 12-05 commit that made the wrapper verify its own remote), so for them the gate reads the ledger, and for anything with neither it says could-not-check.

## The change (2a), all in the hook

- **Path.** `STATE_DIR` comes from `divineos_home()`. If that function cannot be called, the hook prints `[verify-push] could not find this seat's folder` and writes nothing: never a guessed folder.
- **One record per branch and remote** in `$STATE_DIR/push_verified/<remote>__<branch>.json`, and NO second "latest" file (walk Carmack: two records of one fact is comfort, not a constraint; the five existing tests move to read the per-branch file). The branch is encoded in the filename (`/` becomes `%2F`; my real branches look like `aria/doorman-lets-a-look-through`, and a raw slash makes a subfolder that does not exist and the write fails quietly: walk Schneier). Each record carries `status`, `branch`, `remote`, `sha` (the sha it describes), `checked_at`, and `reason`.
- **Three states, not two** (walk Tannen): `verified`; `not_on_remote` (ls-remote answered and the tip is absent or differs); `could_not_check` (ls-remote failed or timed out, or the push was not understood). Today `unverified` means both of the last two, and a reader that treats it one way refuses a true claim after a network blip, the other way passes a claim the remote contradicted.
- **A record is a statement about its own sha** (walk Lamport): a reader trusts it only for that sha, never as "the latest", so the last-writer-wins race between two hook runs can cost a lookup and can never produce a false `verified`. Hooks wait up to three retries, so a late old verdict can land after a newer one; the sha makes that harmless.
- **A skip writes nothing.** `skipped` is printed to stderr and never replaces `verified` or `unverified`; a quoted mention of a push cannot clobber a result. A missing record is could-not-check to any reader, which is the honest state.
- **Parse the push, not the line, with the house's own reader** (walk Hofstadter): the hook asks `core/command_match` whether `push` is in command position, through the interpreter `find_divineos_python` returns, instead of running its own shlex rules (the sixth private reader of where a command starts). The arguments end at the first control operator; redirection tokens and their targets are dropped before positionals are read.
- **`HEAD` resolves to the current branch** (walk Yudkowsky): `git push -u origin HEAD` is an ordinary form and today is read as a detached head and skipped, which satisfies the spec by understanding almost no pushes. A `remote` that is not a configured remote (a URL) is `could_not_check` and never a network call to whatever host the command names.
- **Atomic write**: temp file in the same folder, then rename, so a reader never sees half a record.
- **What stays the same on purpose:** the retry loop, the `ls-remote` timeout, the fail-loud rule (an error or timeout never writes verified), `--tags`/`--delete` out of scope.

## Policy for the reader (2b's job, written here so the two halves agree)

A `verified` record is a fact about a sha at a time and does not expire; the gate compares it with the branch tip it is asked about. `unverified` and `skipped` go stale fast. A deleted or squash-merged branch is could-not-check, never contradiction. The remote name comes from the record.

## Tests first, red, with controls

1. The record lands in the seat's own folder (`DIVINEOS_HOME` set to a temp seat), and NOT in `$HOME/.divineos-aether`.
2. `echo "git push origin feature"` and `divineos reach open "…git push…"` write nothing and leave a prior `verified` untouched (the control: a real push still writes).
3. `git push origin feature > /tmp/out.log` reads `feature`, not the redirect target.
4. `git push origin main && echo done` and `git push origin main; echo done` read `main`.
5. An unparseable push line never overwrites a prior `verified`.
6. Two branches pushed in turn each keep their own record.
7. After a run no temp file is left and the record parses as JSON.
8. The existing five tests, with the path changed on purpose and the `main:other` and `-o ci.skip` cases untouched.
Sabotage after green: revert each fix in turn; exactly the test that names it must die.

## Falsifier

A real push's verdict can still be replaced by a command that only mentions a push; a record lands anywhere but the pushing seat's own folder; or a redirect becomes a branch.

## Also found by the walk, named and not fixed here

`auto-push-letter.sh` (line 217) and `auto-push-finished-work.sh` (line 371) pipe their OWN trigger's input into this verifier after a push they ran themselves. That input is a letter write, which holds no push command, so the verifier exits at its first case: the "verify-landing chain" Aletheia asked for in 2026-06 verifies nothing on those paths. A second unplugged wire, for its own walk. Also: my count of how many of my real pushes this hook would understand was too crude to trust (it counted whole scripts), so no share is reported.

## What building it found (2026-12-18, after the walk), so the next reader is not working from my plan

- **A file name is only a handle.** A remote can be a URL or a path, and encoded into a file name it outgrows what Windows will create; the write then fails with one line on stderr and the record silently does not exist. Found because a test with a long path failed on the real hook. A part longer than 80 encoded characters is now `h-` plus a 24-character fingerprint, and the whole remote and branch live INSIDE the record. **The reader (2b) must match on the record's own `remote` and `branch` fields and never compute a file name.**
- **The hook was blind to a backslash in its own path.** Started as `bash C:\...\verify-push-landed.sh` it could not find its library and gave up with one line. The old hook found the library through git, so it never met this. Now fixed once at the top (`HOOK_DIR`).
- **My first tests passed for the wrong reasons**, found by breaking each fix once on purpose (eight breaks, each now caught by the tests built for it; the hook was restored byte for byte after each). A quoted mention always ends in a stray quote and was given up on as unreadable, so it never tested the command-position reader; every tail and redirect test put `origin main` before the operator and only the first two words are read, so the stop-at-the-operator and drop-the-redirect fixes could be removed unseen; and a made-up web address fails to answer either way, so it could not tell "never contacted" from "asked and failed" (the honest test is a reachable repository that is not a configured remote).
- **Named, not fixed:** `git -C <dir> push ...` is not read as a push (the old hook had the same blind spot, so this is not a regression); the harness gives this hook 10 seconds and a slow answer from the remote can take longer (up to 15 seconds for one ask), so on a slow network the record may not be written at all.

## Not done, and said so

Nothing reads the record yet: that is 2b, Aether's, and until it is plugged in this is written and tested, not built. The hook is registered on every Bash command and starts correctly the way the harness starts it; I have NOT yet seen it fire from a real push in the session, because a real push is not mine to make tonight (Dad's order) and a throwaway push is stopped by the push gate; the first real push will show it, and I will check the record then. Pushes through the wrapper are not covered by the hook. Aletheia's round is owed (hook plumbing, gate-code area).
