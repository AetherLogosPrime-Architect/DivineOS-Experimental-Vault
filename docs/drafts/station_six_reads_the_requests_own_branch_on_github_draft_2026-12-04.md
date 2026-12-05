# Station six reads the request's own branch on GitHub, not a local copy (draft, 2026-12-04)

## What happened

On 2026-12-04, staging #862, the board's station 6 (the walk must postdate the last build commit) refused until I created a local branch named like the pull request's branch, only so the board could read its commit time. A local copy that exists to satisfy a reader is a trap: it can be stale, and it can make a board look cleared that GitHub would not.

## Root cause (read, not guessed)

`src/divineos/cli/build_flow_commands.py` line 347 reads the last build commit time with `git log -1 --format=%ct origin/main..{branch}`. `{branch}` is the bare branch name, so git resolves it as a LOCAL ref. A request's branch lives on GitHub; a seat that never checked it out has no local ref, and the read fails.

## The fix (one reader, no fallback chain)

Read `origin/{branch}`. A pull request's branch is on origin by definition; the local ref was never the thing being asked about. No "try local, then remote" chain: one path, and if the remote ref is missing it fails loudly and says so.

## What the walk added (walk-82bcc6f7b37c, eight lenses)

- **Name the trap as mine.** The local branch I made on #862 was a workaround of mine under pressure, a thing the board's own refusal taught me to do; it is not only a board flaw.
- **Fetch first, and three states, not one.** `origin/{branch}` is only as fresh as the last fetch, so the station fetches that one branch before reading. It then has three outcomes that must not collapse into one: found a time; the request truly has no new commits; could not look (ref missing, fetch failed). The third is stated as could-not-look with the reason, never read as an empty log.
- **Key on the head, not a name.** A branch name can be reused or point elsewhere after a force-push. The station reads the commit time of the request's exact head commit, as GitHub reports it for that request.
- **The refusal text must not teach the trap.** It says the board reads the request's own head on GitHub and, if it cannot, says could-not-look and why. It never implies a local ref is something to create.

## Check before building

Before it is built, measure it, not reason it: on a seat with no local copy of an open request's branch, run the board for that request and see station 6 refuse; after the change, see it read the time from origin. Two separate instruments (the board and `git log origin/{branch}` by hand), so a broken probe cannot agree with itself.

## Owed

Council walk naming every changed file; Aria's reading (her seat has a different set of local branches, which is exactly where this shows); then Aletheia. Not built yet.
