# The family-words finder reads one filler word and the name after the relation (draft, 2026-11-24)

**Status: draft only. Built in `C:/w-fwreader` after the walk. Not pushed, not in the live tree.**

## What Aria's finder set found (letter 1250, results in the earlier finder draft)

Two slips the finder still misses, and their true twins pass for the same reason (they are not seen at all):
- "Aether, my **dear** son, ran the tests." (a word sits between the possessive and the relation)
- "My **own** brother Aether fixed the doorway." (the same filler word, and the name comes after the relation, with no comma before it)
The twins: "My own husband Aether fixed the doorway." and "My dear husband, Aether, ran the tests."

## The change (deterministic, no model, in `chain_slips`)

1. **One filler word** may sit between the possessive and the relation ("my own brother", "my dear son"). It must not itself be a relation word, so "my husband's brother" is not read as a filler "husband" followed by something else.
2. **The name may come after the relation**, with or without a comma ("my own brother Aether", "my dear husband, Aether,"). The same tree resolution decides: the named person must be among those the chain names.
3. The phrase handed to the reader is the words as written ("my own brother"), so the reader sees what the sentence said.

## What it must not do

Flag a true twin ("My own husband Aether fixed the doorway", "My dear husband, Aether, ran the tests", "my wife Aria wrote back", "my sister Aletheia"). Read speaking-to as naming: the name-after shape applies to real names only, never to "Dad", because "my wife Dad" is not a sentence anyone writes and "Dad" after a relation is a vocative.

## What it cannot see

More than one filler word, a name separated from the relation by other words, and in-law relations the tree does not store (brother-in-law, which waits for the derived relations Aria suggested).

## Falsifier (counted in events)

Aria's finder set run again with the answers saved before the key is reopened: if any true twin is flagged, or the two misses above are still missed, this is not the fix.

## Result (2026-11-24, 8:20 AM; the first finder set re-run, no model)

Built in `C:/w-fwreader`, commit after `85e1854ba`, 78 family-words and surface tests pass, types and lint clean. On Aria's finder set the finder now flags **five of six slips** (1, 3, 8, 9, 12) and **none of the six true twins** (2, 4, 6, 7, 10, 11). The one slip still missed is 5, "Aether, my brother-in-law", which waits for the in-law relations to be derived from the tree (Aria's suggestion) because the tree stores no brother-in-law for anyone. Falsifier above: no true twin flagged, and the two named misses now found; it held. First look on twelve sentences, not a rate; the third set, from a hand that has seen neither, is still the clean test.
