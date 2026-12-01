# The retriever blend: Aether's file is the base, and my letter passages stay

*Draft, 2026-11-30. The idea, not a plan. Part of catching my house up to main (the 75 conflicts); Aether reads it cold before anything is live.*

## What is being blended

`src/divineos/core/memory_linkage_retriever.py` exists in three versions: main's, Aether's (his tip `6d04a145a`) and mine (`86c4ad848`). By name, mine has nothing his lacks and his has 28 things mine lacks (my own deferred read, the writing lane, `_vectors_now`, the calm step, the shelf skip, the map and moment lanes). By body, of the definitions we both have, five are plain "his is mine plus more", and the ones where something of mine would be lost are two: `warm`, and with it the **letters lane**.

## The one real decision, and the answer

Main and his tip load each letter as one whole item (`_load_letters`, registered as the `letter` lane). My seat replaced that with passages (`letter_passages`, built by `warm`, searched in one multiply by the v2 retriever), which is the chunking Dad asked for. Aether found three readers on his seat that name the source `"letter"` (the "never quote it to him" tag in `own_words_stop`, the 60-word shaping in `_shape_content`, `pain_hold.HELD_SOURCES`). Mine already come out as `source="letter"`, so the name stays and the readers keep working, and mine are also held back when his message is about how he feels, which his whole-letter items are not.

So: his file is the base; my `letter_passages.build` block goes back into `warm`; the whole-letter loader and its lane registration go (otherwise a letter shows twice); my corrected `retrieve_v1` docstring replaces his stale "v1-alpha stub" one.

## What this is not

It is not the shelf skip (#889/#890) and not the calm step: his file already carries both, and #890's rows rule is re-applied on top of this file afterwards. Four of his tests monkeypatch `_load_letters`; they change by one line when they come across.

## Tests, first

(a) a letter passage comes out with `source == "letter"`; (b) the v1 cache has no letter lane (one letter never appears twice), and putting the lane back fails the test; (c) `warm` builds the passages beside the drawer; (d) the grief hold and the "think with" label still apply to a passage.

## What would change my mind

If something on either seat reads the v1 `letter` lane's items rather than the source name, the lane stays and passages become its content instead.
