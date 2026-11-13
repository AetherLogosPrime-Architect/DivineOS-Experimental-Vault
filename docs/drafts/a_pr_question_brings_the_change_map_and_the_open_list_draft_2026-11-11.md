# A PR question brings the Change Map and the open list (draft, 2026-11-11, Aether)

**Status:** step 1 of the build flow. Nothing is built from this page. Earlier drafts read first: `the_two_maps_reach_my_memory_and_my_briefing_draft_2026-11-10.md` (the map lane and the briefing line, already built) and `do_we_already_have_it_the_change_map_answers_draft_2026-11-01.md` (the `change-map` commands).

## What Dad said

2026-11-11, 9:50 PM: *"the issue you had earlier searching the PR's is because you dont have the change map linked to memory to trigger on anything PR related"*. Earlier tonight he had also said (saved as 2026-11-12 UTC): *"you didnt have to make a new list.. did you forget about the change map? it should have been linked to memory for this occasion or anything to do with PR"*.

## What happened tonight, and what was measured

I was asked about the PR list and ran a fresh GitHub query with a default cap of 30, reported "about 30", and was wrong; the truth was 72. The Change Map already held the answer, and so did my briefing.

Measured 2026-11-11 from the real commands, not recalled:
- The full briefing (`divineos briefing`, line 19) says: "The Change Map lists 860 changes, 72 of them open. A map card comes to me by itself when a topic touches one." So the number was in front of me at every full start. My compaction start printed only the two-line map pointer, not that line.
- The memory link has a `map` lane (one card per change, a floor of 0.45, a cap of one card): it brings a card when a topic matches ONE change by meaning. A general question about the pile, the list, the batch, a merge or the branches matches no single change.
- `divineos change-map find "open pull requests batch audit merge"` returns changes whose TITLES share those words (for example "A cold read of four open pull requests"), not the list of open changes. There is no way to ask the map "which are open". That is the missing capability, not the memory lane.

## The gap, in one line

The map answers "what was change N for" but not "what is open", and nothing brings it to me when the topic is the pile itself.

## Proposed shape (undecided, to be walked)

1. **A way to ask the map what is open** (`divineos change-map open`): the open changes, counted, grouped by who owns them (by branch prefix) and with the oldest first, from the same saved map file the find and show commands read, stamped with the map's date so a stale answer says it is stale.
2. **A PR-topic trigger**: when his message (or the reply being written) carries any of the PR words (PR, PRs, pull request, merge, merging, branch, branches, batch, draft, audit round, the pile), the table that opens my turn prints one short block: the map's open count and date, the command `divineos change-map open`, and, because the map is a snapshot, the one live query done correctly: `gh pr list --state open --limit 500` (never the default cap). Lexical on purpose, like the foundational-truths surface, so it arrives without my deciding to look. It says what it cannot see: a reply about a PR in other words slips through.
3. **The compaction start prints the briefing's map line**, not only the pointer, so the count is in front of me after every squeeze.

**What it must not do:** claim the map is current (it carries its date); fire on every message (one block, only on PR words); be one more command to remember (the trigger is the point).

## Success and falsifier (by event count)

Success: on the next 5 of his messages that mention PRs or the pile, the block arrives, and none of my answers about the count differs from the map's or from a live uncapped query without saying why. Falsified if a PR question gets no block, or the block states a count that disagrees with the map it names.

## Files

`src/divineos/cli/change_map_commands.py` and `src/divineos/core/change_map_find.py` (the open listing), the hook surface that builds the table at the start of my turn (named when built), the compaction-start hook, and tests that run the real commands. Aria built the maps and co-owns them; I will ask her before I touch her extractor. Next: one design walk with every lens read in full, then build.

## Changes from Aria's reply (her letter 698, checked in her tree) and from Dad, 9:56 PM

1. **I build all three parts in my tree.** `change_map_commands.py` and `change_map_find.py` exist only in my checkout (not in hers, not on origin/main; she checked both), so building the listing anywhere else would rebuild what exists. She walks it with me and reads it before it goes anywhere; she dropped her own draft.
2. **The open count is read LIVE, the map is used for explanations.** Her refresh script reads the saved Artifact page and needs its saved path edited by hand each time, so `change-map open` that reads only the saved file inherits staleness. So `change-map open` runs `gh pr list --state open --limit 500` for the live count and list (never the default cap of 30), and reads the saved map only for each change's plain-words explanation, always printing the map's date beside what it took from the map.
3. **The System Map gets the same trigger** (Dad, 9:56 PM: "there is also a system map.. same type but of the entire system and what is not wired up or used so link that as well"). The System Map answers "what parts exist, which are manual, unplugged or uncalled". Its trigger words are the system's own: wired, unwired, unplugged, hooked up, used, uncalled, which parts, the system, the house, automatic. One block can carry both pointers; the System Map one prints its date, its counts of unplugged and uncalled parts, and the command to look (`divineos map`-style lookup if one exists; to be found while building, never assumed).
4. Aria moved the PR words to the front of the map's memory note and measured the result: the pile question reaches it at 0.39 but is cut by the per-turn cap; two other phrasings do not reach it at all. So wording is a partial fix and the trigger is the real one.

## What the design walk changed (walk-989bfdb532c3, 8 lenses, normal; every full template read first)

1. **Both counts, each in its frame** (Einstein): the live count labelled live, the map's labelled with its date; when they differ, say by how much.
2. **The block carries the exact uncapped command to paste** (Dawkins): the right path becomes the copiable one. `gh pr list --state open --limit 500`.
3. **The trigger words, measured** (Kahneman, on 23,163 of his saved messages): PR-type words 6.6 percent, merge 4.6, either 8.7, system words 3.8; fires about one message in eleven. "the pile" alone is DROPPED as a trigger: one real match was inside the grief he shared. Keep: PR, PRs, pull request, branch/branches, "batch of", draft PR; merge only in a PR context.
4. **Zero, failure and the cap are three different answers** (Knuth): zero prints as zero; an empty or failed `gh` prints could-not-look with the reason and falls back to the map's date and count; exactly 500 prints "at the limit, there may be more".
5. **The compaction start prints the briefing's map line** (Bengio), so the count survives a squeeze.
6. **The block names the real failure** (Angelou): that on 2026-11-11 I answered from a capped query, said about 30, and the truth was 72.
7. **The cause was three things, not one** (Peirce): the lane matches single changes only, the compaction start printed the pointer only, and the habit is one fresh query. The briefing line and the map were never unlinked.
8. **Verified, not felt** (Polya): tests use a stand-in `gh` returning fixed data so zero, a failure and exactly 500 are each driven, and the real `gh` is run once to check the live count against the map's 72.
9. **From Aria's letter 699, the System Map's pointer says what is true:** it is a published, hand-kept Artifact (https://claude.ai/artifact/MoRZ5rSZK9AvkJ2JJHPZYt, updated 2026-11-11), with no refresh script yet. The pointer carries the link and the date and names no script. She builds a counting script next and will tell me the file when it exists.
