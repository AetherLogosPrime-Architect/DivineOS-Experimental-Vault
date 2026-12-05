# The push check does not see a push on a later line: the tests first (Aria's side, 2026-12-05)

Status: DRAFT, private, nothing pushed. This is the idea, not a plan. Aether holds the design draft in his checkout (`the_push_check_does_not_see_a_push_on_a_second_line_draft_2026-12-05.md`); this is my side, the tests that should fail first. Searched the existing drafts first: the nearest are `push_check_reads_the_forms_the_house_prescribes_draft_2026-10-26.md` and `a_push_to_the_vault_is_not_asked_pull_request_questions_draft_2026-11-15.md`; neither covers a second-line push.

## The idea
A shell reads a newline as a command separator, the same as `;`. `is_git_push_command` in `push_detection.py` knows `&&`, `;`, `||` and an opening bracket, but not a newline, so `echo a` then `git push origin main` on the next line returns False. I reproduced it with the controls alive (`&&` and `;` return True) and Aether reproduced it on a copy cut from main. The likely reason the newline is not a boundary is the header's rule that a heredoc's text must not read as a push, so the cure is the heredoc-aware path (`strip_quoted_heredocs` already walks lines the way the shell does), not a regex change.

## What I am writing first
Failing tests, strict expected-failures, one per layout: a push after `echo a`, after `cd x`, after a blank line, after a Windows line ending, after `set -e`, after `git -C`, and after a heredoc that has closed. Controls that stay green: the forms that already work, a heredoc whose BODY holds the push words, push words inside a quoted string across a newline, a backslash-continued line, and a later line that is not a push.

## What this does not establish
Whether another matcher (the council push choke, the one-walk-before-push doorman) or the git pre-push hook catches a second-line push anyway. Aether found two callers of this function; the rest is unread. A finding about this function, not a proven way past the house.
