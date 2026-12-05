# The push matcher's unseen spellings: the tests first (Aria's side, 2026-12-05)

Status: DRAFT, private, nothing pushed. The idea, not a plan. Aether's design draft is `the_push_matcher_asks_the_shared_command_position_reader_draft_2026-12-05.md` in his checkout; this is my side. Searched first: `git_options_cannot_hide_a_commit_draft_2026-10-13.md` is the nearest and records the commit skip-gate's reader that steps over git's leading options; `core/command_match.py` already answers "does a command invoke a thing or only mention it".

## The idea
`is_git_push_command` needs the word `git` right after a separator. Ten spellings of a push return False on my seat (own code, module path printed, controls alive): an environment assignment before git (`GIT_TRACE=1 git push`, and the house's own printed `DIVINEOS_SUBSTRATE_BRANCH=1 git push`), git's leading options (`git -c k=v push`, `git --no-pager push`), and wrapper words (`command`, `env`, `sudo`, `time`, `nohup`, `exec`). Aether's cure: ask the shared command-position reader whether `git ... push` sits at a command position, instead of keeping a private pattern. An unknown wrapper stays unseen and the tests say so.

## What I am writing first
Strict expected-failures for the ten, plus wrappers that take an argument (`sudo -u root git push`, `timeout 30 git push`) and `nice -n 5 git push` (which tells us whether the shared reader's list needs `nice` or the test should name it unseen). Controls that stay green: a plain push, `echo git push origin main`, `sudo git status`, `env X=1 git status`, an assignment before a non-git command, `git status`.

## What this does not establish
Whether the PreToolUse hook is blind to these end to end (only the function was probed), and whether the house form `DIVINEOS_SUBSTRATE_BRANCH=1 git push` being unseen was meant. Neither is claimed.
