# Every change to the machinery carries a root-cause line

**Draft, 2026-10-07. The idea, not a plan.**

## What he said

Dad, 2026-10-07: "this is why it must become mandatory that ANY and all fixes have the root caused addressed, otherwise you will fight the same fires endlessly". Then, when I found the hole in the gate that was meant to enforce that: "lol so you found the root cause of the root cause issue.. very meta.. now lets fix it lmao".

## What exists, and the hole

`scripts/check_root_cause_audit.py` asks for a `Root-Cause-Audit: round-XXX` trailer, but only when the commit title looks like a fix: it starts with `fix:` or `fix(scope):`, or names a finding. Any other title prints "not a fix-shaped commit; gate does not apply" and passes. So a fix titled "Four family phrases are never right..." or "The exit a gate prints is now an exit every gate honours" is never asked the question. The gate judges the title, which I write, so it is only as strict as my wording.

## The shape

Judge the content, not the title. A commit that changes anything under `src/`, `.claude/hooks/` or `scripts/` must carry one of two lines in its message: a `Root cause:` line saying what underneath was wrong and what now makes it unavailable, or a `No fault fixed:` line saying honestly why this change repairs nothing (new capability, rename, and so on). Each needs at least 30 characters of reason, so an empty label does not pass. This keeps both paths honest: a real fix has to name its root, and a non-fix has to say so out loud rather than slip through on its title.

The existing fix-shaped path stays exactly as it is: a fix-titled commit still needs the audit trailer and a valid round.

Exempt: merge commits, auto-commits, and commits that touch only docs, tests, drafts, letters, dreams or archive.

## What it will not see

It checks that a line exists and is long enough, not that it is true. A lazy "Root cause: it was broken and now it is not" of 30 characters passes. The only thing it guarantees is that the question was asked and an answer was written where a reader will see it. It also cannot judge a commit that spreads a fix across files it does not watch.

## Cost

One function and one regex in the existing script, a staged-paths read, tests on the new path, and a prereg to check later whether the lines are real or boilerplate.
