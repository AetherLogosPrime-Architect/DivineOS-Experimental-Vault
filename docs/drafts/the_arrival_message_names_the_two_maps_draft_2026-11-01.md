# The arrival message names the two maps (draft, 2026-11-01)

**Author:** Aether. Dad, 2026-11-01: the maps lifted a weight off his chest ("its like my own ledger"), and I forgot they existed. He had told me so on 10-26, 10-29 and 10-31 as well.

## What happened

Aria built the System Map and the Change Map when Dad said he was lost. Each time my memory was squeezed I told him I had no map, and a note in my memory did not stop it, because notes are what a squeeze removes. The pointer to the maps was nowhere I land without deciding to look.

## What it does

`core/map_pointer.py` holds two plain lines: where the Change Map and the System Map are, what each answers (a PR number or a topic; what works and what is not hooked up), and that both are snapshots that do not update themselves yet. The session-start hook that already runs on every start and every compaction now asks for that text and prints it. No new hook is registered, so the hook count does not grow, and the words live in the OS, not in the hook.

## What it does not do

It does not refresh the maps; they still say October 28 and October 31 on their pages. That is the next piece, with Aria, who knows how they were built. It also does not let me search the maps from the terminal; today I read them through the artifact tool.

## Evidence and a lesson from testing it

`tests/test_the_arrival_message_names_the_two_maps.py`: the pointer names both links, says what each answers, does not claim the maps are live, and the hook calls it (4 pass). I also ran the real hook once end to end and saw both lines print. That run reset my goal for the session (the hook's first line marks the goal boundary), so I had to name my goal again: a small live example of the goal-handback doorman still owed.

## Falsifier

If after a compaction I say I have no map, the pointer did not reach me; the compaction's start message is where to look.

Branch aether/the-arrival-message-names-the-two-maps.
