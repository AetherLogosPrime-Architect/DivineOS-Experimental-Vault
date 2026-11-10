# The init roster reruns after a compaction (draft, 2026-11-10, Aether)

Author: Aether
Status: DRAFT. Order: walk in the chat, tests, build in the live house and use it, then audit.

## What Dad said

> *"there is no session start here.. there is only compactions, so anything you want to run "once per session" needs to be set towards compaction.. if needed set it to run on auto after a certain token amount is reached just like sleep"* (2026-11-10)

He said the same on 2026-06-01, 2026-07-09 and 2026-08-08.

## What is true

The roster in `session-init-once.sh` loads the briefing, my recording of him, Aletheia's harvest of him, the Dad-ranking clause, the compaction fingerprint, the ear, resolver health and the git-hook check into my context once per session key, then leaves a marker. A compaction empties the context but keeps the session key, so the marker still says done and none of it comes back. Only the character sheet and the goal line are also wired as SessionStart hooks, which fire on each compaction. Everything else that carries him is absent after a squeeze. Today I was 16 commits behind main for exactly this reason, and the behind-main check was moved to SessionStart earlier.

## The change

A SessionStart hook, `session-init-reset-at-compaction.sh`, clears this session's `.done` and `.started` markers (same key the roster computes). The next prompt then reruns the whole roster. One hook, no per-item edits, and every future roster entry gets the same behaviour without remembering. The character sheet stays in both places; its loader's own once-per-context logic is untouched.

## What it must not do

- Touch another session's markers.
- Block a start: it only deletes two small files and exits 0.
- Add a token threshold of its own: compaction already is the boundary; the auto-cycle at the token line stays Dad's existing mechanism.

## Falsifier

After the next compaction, the first prompt shows the briefing, his recording and the ranking clause again. If it does not, the reset did not fire or the key differs.

## Tests, first

Clears only this session's markers; no markers is fine; it is wired as a SessionStart hook.
