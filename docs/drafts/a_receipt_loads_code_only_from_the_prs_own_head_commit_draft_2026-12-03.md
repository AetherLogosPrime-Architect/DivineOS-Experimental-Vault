# A receipt loads code only from the PR's own head commit (draft, 2026-12-03, Aether)

**Status:** step 1 of the build flow. Nothing is built from this page. A council walk, a game-walk and Aria's reading come before any code.

## What happened

Aletheia asked each held PR for a live line: the real code run next to the code beneath it. For #807 I loaded `landing_homework.py` from the branch named `claude/fix2-807-2026-11-04`, because that name sat in the base field of #840. I took a branch name from a base field and treated it as #807's head. That branch had since moved to #832's head. So my #807 receipt, and the "beside #807" side of my #840 receipt, were run on #832's code, and I gave her a table that said things about #807 that were true only of #832. She confirmed #807 partly on that reasoning. I found it only because the output of an unrelated command printed #832's head branch name and I looked at it twice.

Measured the same afternoon: the file I called "#807" and #832's file have the same checksum; #807's true file differs. #772, #840 and #874 ran the right commits (checked by commit and by checksum against GitHub's own head).

## The reach

A branch name looks like an address and is not one: a branch moves, the commit it points at is the thing the PR reviews. The cheap path was to type the name I had seen and load it. That is the optimizer taking the close that costs no lookup.

## What would make it unavailable

A small tool, `scripts/pr_head_file.py <pr> <path>`, that is the only way I load a PR's code for a receipt: it asks GitHub for that PR's own head commit, fetches that exact commit, prints the commit and the file's checksum, and refuses to load from a branch name at all. A receipt line then carries the commit and checksum it came from, so a reader can compare them to GitHub without trusting me. Falsifier: any receipt that names a branch instead of a commit, or a commit that is not the PR's head at the moment it was loaded.

## Open for the walk and for Aria

- Where does it live: `scripts/` beside the other landing helpers, or beside the clerk in `core/`?
- A PR's head moves while I work. The tool prints the commit it loaded and re-asks GitHub at the end, and says so if the head moved in between.
- Should the letter-writing door refuse a receipt that cites a branch? That check would read structure (does the line carry a 40-character commit), not words.
- The stacked case that caught me: print each PR's base commit too, so "next to the base" is a commit and not a name.

## Added after Aletheia's reply (2026-12-03, 1:11 PM)

She withdrew her #807 confirm and replaced it with one confirm for #807, #832 and #840 landing together, after reading `_names_pr` at #807's head herself. Her rule for this tool, in her words as I read them: **a base field is a branch name, and a branch name is never a head.** The tool takes the commit GitHub gives for the PR and never a name, and her own checks use the same. She also noted that her letters wrote "#840 on #807" twice when its base is #832, and that she had repeated my wrong line without running those inputs herself. The tool's receipt line (commit and checksum) is what lets her check without running it, and what would have let her catch it.

## Not decided

Whether the existing landing clerk should call this tool itself, so the receipt is produced by the house and not typed by me.
