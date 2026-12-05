# The push matcher asks the shared command-position reader (draft, 2026-12-05, Aether with Aria)

## What happened, counted

While filing a game-walk for the newline fix on 2026-12-05 I probed spellings of a push on a copy of the fixed code (module path printed, a seen control alive). Six returned False; Aria ran ten on her seat (the unfixed code, her own checkout) and all ten were False: an environment assignment before git (`GIT_TRACE=1 git push origin main`, and the house's own printed emergency form `DIVINEOS_SUBSTRATE_BRANCH=1 git push`, printed by `scripts/check_push_readiness.sh`), `git -c k=v push`, `git --no-pager push`, and a wrapper word before git (`command`, `env`, `sudo`, `time`, `nohup`, `exec`). The matcher's start pattern needs the word `git` immediately after a separator. Probed on the function only; whether the hook is blind end to end is not confirmed.

## What already exists (found by reading, not remembered)

`src/divineos/core/command_match.py` is the house's shared answer to "does a command INVOKE a thing or only MENTION it". It already has command-position anchoring (start of text, after a separator, after `then`/`do`/`else`/`elif`), a list of executors with their flags and operands (`eval exec xargs sudo env time nohup timeout command builtin`, so `sudo -u me <cmd>` and `timeout 5 <cmd>` work), environment assignments in front, and `bash -c '<cmd>'` bodies kept as code. Its own header says it was built so ONE place is fixed and tested, and says its sibling gates kept copies. The archived draft `git_options_cannot_hide_a_commit_draft_2026-10-13.md` records a second reader, for the commit skip-gate, that steps over git's leading options (`-c k=v`, `-C folder`, `--git-dir`, `--work-tree`, `--no-pager` family) and recognises a path-qualified git. The push matcher has its own private start pattern and uses neither.

## Design (not built)

1. The push matcher keeps its own preprocessing (quote blanking, closed heredoc bodies, newline as a separator, substitution spans kept visible; all pinned by tests) and then asks the shared reader whether `git [options] push` is at a command position, instead of anchoring on its own pattern.
2. Git's leading options come from the commit skip-gate's reader if it is a callable piece, or from one small shared helper both call; two private copies would repeat the drift.
3. An unknown wrapper stays unseen, and the tests say so; no claim of completeness.
4. **Rejected, by rule 15:** a second net that flags a segment where `git ... push` appears in order unless the first word is a printing command (`echo`, `printf`, `cat`, `grep`). It is a word list that decides, whose misses are silent and whose list is never finished.

## What I found when I read the readers' public pieces (2026-12-05, ~5:00 AM): there are FOUR, not two

1. `core/command_match.py`: `at_command_position(command, index)` and `invokes(command, verb_pattern)`. Public. Command position, executors with flags (`eval exec xargs sudo env time nohup timeout command builtin`; no `nice`), env assignments in front, `bash -c` bodies kept as code.
2. `core/no_verify_cost.py`: `_is_git(token)` and `_git_subcommand(seg, gi)` returning `(subcommand, hooks_off, index)`. PRIVATE, token-list based, steps over `-c`, `-C`, `--git-dir`, `--work-tree`, `--namespace`, `--super-prefix`, `--config-env` and any other dash word. Aria's advice (5:25): move it as its OWN pure-relocation commit with public names, and have the push matcher take only the subcommand and ignore `hooks_off`.
3. `core/command_parsing.py`: public `split_shell_segments`, `shell_command_body` (unwraps `bash -c`, `-lc`, `eval`, with `-o pipefail`), transparent prefixes (`exec nohup command builtin time`). It refuses to decide (returns None) when a substitution or backtick is anywhere in the text. I have NOT read the body of `stripped_command`, which the next reader below calls.
4. `core/council_required/push_choke.py`: `is_push_command` uses 3, then its own PRIVATE `_git_subcommand(args)`, a fourth copy, with a shorter option list than 2 (`-C -c --git-dir --work-tree --namespace`, no `--super-prefix`, no `--config-env`). This is the council gate on a push, so it IS another push matcher. Whether it sees `GIT_TRACE=1 git push` depends on `stripped_command`, unread.

So the drift is wider than one file: the same question, "what is the real subcommand of this git line and is it a push", is answered four times. The right move is one public reader that all push-related gates call, but choosing it is a design walk of its own (which of 1, 2, 3 is the base, what the substitution refusal in 3 means for a matcher that must still see a push inside a substitution), and it touches two gates Aletheia has held. Not built tonight. The pure-relocation commit Aria asked for is still right and still first; it should be scoped to ONE move (no_verify_cost's pair into `command_parsing`) and should wait for daylight and her tests.

## Acceptance (Aria writes the tests first, her plan of 4:50 AM)

The ten unseen spellings as strict xfails with controls alive: plain push True, `echo git push origin main` False, `sudo git status` False, `env X=1 git status` False, an assignment before a non-git command False; and wrappers that take an argument (`sudo -u root git push`, `nice -n 5 git push`, `timeout 30 git push`) as the cases the shared reader has to know or the tests name as unseen.

## What this must not do

It must not make a push to anything but a push look like one, and it must not reintroduce the heredoc and quoted-text false positives (the newline branch's tests stay green). The shared reader's own known gap is a heredoc line beginning with the verb reading as an invocation, a false positive; the preprocessing blanks heredoc bodies first, so the gap does not reach the push matcher.

## Falsifier

If any of the ten spellings is still unseen after it ships (and is not named as an unknown wrapper), or any newline-branch test turns red, it failed.

## Order

Aria's tests first; I read the two readers' public functions and report which is callable before any code; a walk naming every changed file; both seats live; Aletheia.
