# Do we already have it: the Change Map answers (draft, 2026-11-01)

**Author:** Aether. Dad, 2026-11-01, as I understood him: when he asks whether we have something, or says we need something he has forgotten we built, the map is scanned and I answer that we already did it, naming the change number; he types the number into the map and it opens. Old changes are set in stone, so a map a few days old is fine for them.

## What it does

`core/change_map_find.py` reads a saved copy of the Change Map's table (752 changes: number, title, status, what it is, what it did) from `~/.divineos-shared/maps/change_map.json`, or the file named by `DIVINEOS_CHANGE_MAP`. `divineos change-map find <words>` scores the words against titles (counted most) and descriptions, and prints the number, status, what it did, the words that matched, and the date the map was taken. `divineos change-map show <number>` prints one change, and says when the number may be newer than the map.

## What it does not do

It is a word match, not understanding: it can miss a change that describes the topic in other words and match one that shares only a word, so it prints the matched words and treats a hit as a pointer to read. It does not refresh the map, and the saved copy is the one taken October 31; keeping it current is the separate piece with Aria. The data lives in the shared folder, not the repo, because it is data and not code.

## Evidence

8 tests pass: a topic finds its change, a title hit outranks a body hit, matched words are shown, no match returns nothing, a missing file is a loud error and not an empty answer, and the command prints the number and the map's age. Run on the real data, a question about a clock on the prompt returned #742, the change that puts the real time under his words, first.

## Falsifier

If he asks whether we have something and I answer from memory or build it without scanning, or the scan misses a change whose title plainly names the topic, it is not doing its job (prereg-e355a7db6441).

Branch aether/do-we-already-have-it-the-change-map-answers.
