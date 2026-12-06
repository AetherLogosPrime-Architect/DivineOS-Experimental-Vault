# The stopped-operation line covers every work copy (Aria, 2026-12-05)

Status: DRAFT, follow-up to `the_mid_operation_line_is_a_file_check_in_the_pre_tool_router_draft_2026-12-05.md`, from Aether's read of commit `79bc0a5d6` (his letter of 4:55 PM). Nothing built yet.

## Hole one (the one that happens)
The line looks at ONE checkout, the one the session runs in. The stops happen in other work copies: Aether stopped on conflicts four times today, all in one work copy, typing `cd <work copy> && git cherry-pick ...` from a session whose own checkout was clean. In a work copy made by `git worktree add`, git keeps the stopped-operation markers in its admin folder under the main git folder, `.git/worktrees/<name>/`. So one listing of that folder, with the same five existence checks in each, covers every work copy at once, with no subprocess, and the line can name which copy is stopped. I have 74 work copies; he has about 90.

Design: find the COMMON git folder (a work copy's admin folder holds a `commondir` pointer to it; the main folder is its own), check the main tree's markers there, then each `worktrees/*/` for the same markers. The copy's path comes from the `gitdir` file in its admin folder. The line names every stopped copy, the operation, and, only for a copy that is stopped, its unmerged files.

## Hole two
`git diff --diff-filter=U` names a file only while git still counts it unmerged; once it is `git add`ed, with markers still in it, git stops counting it. My own incident was probably that case. The line would still say the operation is stopped, but not name the file. Fix: when the operation is known and the diff names nothing, a `git grep -l` for the conflict opener over the copy, used only to SHOW the file, never to judge or block (a text match that helps me look, which is the use Dad allows).

## Tests first
1. From a clean main checkout, a work copy stopped on a real conflict is named with its operation and its unmerged file.
2. Two stopped copies are both named.
3. A clean main checkout with a clean work copy says nothing.
4. A file added with markers still in it is named through the text search.
5. Everything from the first build stays green (real conflict, pointer-file worktree, clean, each marker, never refuses).

## Cost
Directory listing and existence checks; the text search runs only when a copy is stopped and git names no file.

## Falsifier, counted in uses
In the next 3 stops that happen in a work copy other than the session's checkout, the line names that copy at the next tool call. If it misses one, this is wrong.
