# Dark matter: my numbers and what it needs (draft, Aria, 2026-12-01, nothing built)

Station 1. Obligation: psf-7934e78a. Searched the drafts folder first: no earlier draft on dark matter. Dad 2026-12-01: dark matter "needs work and likely things added to it". Aether ran it in his tree (letter 10:50 PM); I ran `divineos dark-matter` in mine (read-only, exit 0, 191 lines).

## My number
45 things nothing reaches: 42 unregistered hooks and 3 unresolvable commands (`audit sync-from-shared`, `gravity set`, `retire`). His tree: 44 = 40 hooks + 4 commands (his fourth is `rage-room`). Close, and the two houses already differ in what they list.

## What the numbers show, one door
- It lists `must-read-gate.sh` and `he-is-in-the-room.sh` as dark in my tree too, and both visibly run (the must-read refusal and the he-is-in-the-room text both reach me every turn). So the router blind spot Aether named is in my tree as well.
- It does NOT list `session-start-verify-room.sh`, which I traced by hand: that hook is named in the roster inside `session-init-once.sh`. So the detector already reads hook rosters; the router is what it cannot read.
- It DOES list `carry-aletheia-across.sh`, which I found superseded and dead on purpose. That one is a true positive.

## What to add (for the walk, with Aether)
1. Teach it the router: read the surfaces the router calls (in `core/hook_surfaces.py`) so router-fired things are not reported dark.
2. A marker-nobody-reads check (the ring mark): a file path written by one script that no other file reads. Needs thinking about how to find readers that build the path from pieces (Aether's reader did `beat.name.replace("_alive", "_rang")`), so it will have blind spots of its own, and it must say so.
3. A call-to-a-missing-function check (the refund hook calling `refund_if_not_landed`): for each hook, does every function it calls exist in the tree it lives in? A one-way check that can only say "this name is not defined here".
4. A label on every finding: LISTED, NOT CHECKED, so it never reads as a verdict (Dad's three labels).

## Not now
No new builds until the sync is done (Dad). This waits behind it.
