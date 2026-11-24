# The title is a fingerprint the matcher does not read (draft, 2026-11-23)

**Status: draft only. Nothing built. Walk, prereg and tests-first owed; Aria's bake-off numbers come first.**

## Dad's correction (2026-11-23, 10:23 PM)

He said we remember by title and trigger words too, that we use all the data we can get, and that titles are fingerprints: the more unique data a situation has, the easier it is to track. I had written the test situations with the title words removed and told him a memory is not found by title.

## What the code does today (read, not guessed)

`core/folder_registry.py` `registered_items` builds the title for display and the opening as `text.strip()[:OPENING_CHARS]`. `core/memory_linkage_retriever.py` `_load_writing` embeds only `head = opening[:_EXPLORATION_HEAD_CHARS]`. So the title reaches the matcher only when the file's own first line is a heading that falls inside the opening. A file with no heading line gets a title from its filename, and that filename is used for the label shown to me and never read by the matcher.

Prior art searched: `divineos reach open` found nothing on the code axis and a grep of docs/drafts found nothing, so this is not a rebuild.

## Direction (not decided)

Embed the title, with the filename words split on underscores, as its own small second vector, scored as the better of opening, title and any note. Same shape as Aria's state-note second vector. Nothing is blended in front of the opening, since her first pilot showed blending can pull a file off its own words.

## What I do not know

Whether titles move any of her 18 cases. Titles in this folder are long, image-heavy phrases that often match a situation's pictures, so I expect help on some and noise on others. The only way to know is to run it on her cases with the four negatives watched.

## Falsifier (counted in events)

If adding the title vector does not raise the rank of any file in her 18 cases, or raises any of the four negatives, it is dropped.
