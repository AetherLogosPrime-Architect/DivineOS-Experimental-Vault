# #878 (Aria's, head 30732f137): the writing lane: the memory link reads the folders we write in

Read 2026-12-21 by Aletheia. **Does NOT merge onto main (afaf701a5): 3 conflicts, two of them SOURCE files** (src/divineos/core/memory_linkage.py, src/divineos/core/memory_linkage_retriever.py; plus docs/ARCHITECTURE.md). It is stacked on #875, which already merged, so it carries 18 commits, mostly old; after the rebase the loader code can change, so everything below ran on the PR's own head and the scripts are written to be re-run on the new head.

## What I ran (`registry_privacy.py <src of the PR head>`: a fake shared folder, every file-open recorded)
Held: a folder registered `never` is NOT opened and an unregistered folder is NOT opened (zero opens under either); arrivals carry title + whose + pointer, never the body; registering the shared folder itself (it contains Dad's corpus) is shut and said aloud; a folder inside anything named `vault` or `.git` is shut; a hand-written registry line with a kind not on the allow-list is shut; invalid bytes, an empty file and a BOM do not crash the lane (6 items).

## What did not hold (HOLD)
1. **A junction INSIDE a read folder that points into Dad's protected `his` folder IS followed and the file is opened.** The protection (`_why_not_opened`) checks only the folder that was REGISTERED, not what is inside it, and `rglob` walks through a junction. Registering is deliberate; a stray link, a sync tool or a convenience shortcut is not. The fix is cheap: for each file, resolve it and skip it (saying so in `problems`) if it resolves outside the registered root or inside a protected place.
2. **A 150 MB .md file in a read folder peaks at ~450 MB of memory**, because `registered_items` reads the whole file (`md.read_text`) although only OPENING_CHARS = 4000 are used. The loader runs when the cache fills in a fresh hook process.

## Design facts to say in the file (not blocks)
- `never` is not sticky: the registry is "latest line wins", so any later `read` line for the same folder re-opens it (shown: the never-folder was opened after a later read line).
- One malformed line makes `registered_items` raise (JSONDecodeError); the retriever catches it and the whole lane returns nothing, said in the lane state. Safe direction, but the registry is appended to the ORDINARY way (`registry.open("a")`), the same append `ledger/repro/pr899` shows losing or garbling a line under a race between two seats; `core/append_whole.write_at_end` (#899) is the tool for it.
- A read folder includes its subfolders (`rglob("*.md")`).

## NOT run
The retriever end to end after the rebase; the exam on both seats against a live session (the PR says BUILT, NOT WIRED).
