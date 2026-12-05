# The push check does not see a push on a second line (draft, 2026-12-05, Aria found it, Aether reproduced it)

## What happened, counted

Aria, reading my quote-scanner design at 4:40 AM, probed `is_git_push_command` and found it does not treat a newline as a command separator. I reproduced it with controls alive, against the INSTALLED module (the live checkout's, not a copy cut from main; my first wording said otherwise and was wrong; both lack newline handling, so the finding stands, and the fix branch later passed the same cases from its own source with the module path printed):

- `echo a && git push origin main` True; `echo a; git push origin main` True; a bare `git push origin main` True (controls alive).
- `echo a` newline `git push origin main` **False**; `cd x` newline `git push origin main` **False**; a blank line between **False**.
- A heredoc whose body is the words `git push origin main` is correctly False (that must stay).

So a push on the second line of a multi-line command is not seen by the matcher.

## What hangs on it (measured by search, one door)

`is_git_push_command` and its neighbours are read by `.claude/hooks/check-branch-on-push.sh` (the branch-freshness and deletion-shape check) and `scripts/sibling_sweep.py`. Other push gates (the council push choke, the one-walk-before-push doorman, the wrapper) have their own matchers and I have NOT read whether they have the same gap. The git pre-push hook runs inside git whatever the command text was, so a second-line push still meets the test gate there. This is a finding, not a proven exploit.

## Why the matcher has no newline boundary

`push_detection.py` says a heredoc's text must not match. A newline separator in the regex would make a heredoc body that contains the words of a push look like a push. So the fix is not a regex change: the heredoc-aware path is needed (`strip_quoted_heredocs` exists in `command_parsing.py` and walks a command line by line), then newline can be a separator for what is left.

## Design (not built)

1. Remove quoted heredoc bodies first, then treat a newline as a separator the same as `;`. 2. Keep the heredoc case False. 3. Read the other push matchers and either share this one or say why they differ. A spyglass, not a judge: structure (line boundaries after heredocs are removed), never a phrase list.

## Acceptance list

Controls stay green: `&&`, `;`, bare, and the heredoc-body case False. New and red today: newline, cd-newline, blank-line-between each True. A heredoc followed by a real push on a later line must be True. A quoted string holding a newline and push words must stay False.

## Falsifier

If a push on any later line of a multi-line command is still not seen, or a heredoc body is read as a push, it failed.

## Order

Aria writes the failing tests first (she offered); I read the other push matchers and report before code; a walk naming every changed file; both seats live; Aletheia. Nothing is built.
