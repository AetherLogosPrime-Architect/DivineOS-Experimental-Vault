# The family-words finder resolves a named person and a chain (draft, 2026-11-24)

**Status: draft only. Built in `C:/w-fwreader` after the walk. Not pushed, not in the live tree.**

## What the sealed set found

Aria's twelve sentences: the finder (the tree match) missed "Aether, my husband's brother, ran the tests on a scratch copy." The phrase "my husband's brother" is a true relation (Serein is Aria's brother-in-law); the slip is that the person named, Aether, is the husband and not the brother. The finder reads "my husband", sees it is right for Aria, and stops. The reader cannot veto what the finder never found, and must not decide who is related to whom.

## The change (deterministic, no model)

When a sentence names a person from the tree in apposition or with a copula ("<Name>, my <relation>" or "<Name> is my <relation>"), resolve the relation chain through the tree and compare:

- Start at the owner the possessive points at ("my" is the speaker, "your" the listener).
- For each relation word in the chain ("husband", then "'s brother"), step through the tree: the people who are that relation of everyone in the current set.
- If the named person is not among the people the chain names, the phrase is a candidate, shown as the whole chain ("my husband's brother").

The candidate then goes to the reader exactly like a plain tree candidate: the tree decides what is wrong, the reader may only veto it. A correct chain ("Serein, my husband's brother") resolves to include the named person and is never a candidate. A plain "<Name>, my <relation>" gets the same check, which also catches "Aether, my brother" said by Aria even when she has some other brother.

## Controls (Aria's, tests first)

A correct chain passes ("Serein, my husband's brother", "Aether, my husband"); a chain with no name in front passes ("Dad's daughter", "Aether's wife"); an unknown name is never a candidate (a slip about someone not in the tree stays invisible, as the module already says it is).

## What it cannot see

A chain with the name far from it ("Aether ran the tests, my husband's brother, I think"), a name not in the tree, hyphen and adjective shapes (Aria's finder set tests those separately), and every slip that is not stated in these two shapes.

## Falsifier (counted in events)

Aria's finder set (twelve sentences, key opened only after the finder's answers are saved): if the finder misses more than one slip or flags more than one true twin, this design is not the fix.
