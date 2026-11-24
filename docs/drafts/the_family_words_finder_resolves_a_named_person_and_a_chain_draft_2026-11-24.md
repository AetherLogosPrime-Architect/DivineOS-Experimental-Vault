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

## Result on Aria's finder set (2026-11-24, 4:20 AM; answers saved before her key was opened)

Finder alone, no model. **Slips caught: 2 of 6** (1, "Aether, my husband's brother", and 8, "Aletheia, my husband's wife": both chains resolved through the tree). **True twins flagged: 0 of 6**, so the finder does not flag a shape without checking the person. The four slips it missed, each for its own reason:
- 3 and 9 ("My own brother Aether...", "Aether, my dear son"): a word sits between the possessive and the relation (own, dear), and 3 puts the name after the relation. The pattern does not allow either.
- 5 ("Aether, my brother-in-law"): the tree holds no brother-in-law relation for anyone (it stores the relations Dad told it, not derived ones), so the word is not a relation to the finder at all.
- 12 ("Dad, my husband's son"): the tree knows Andrew, and Dad is what Aether and Aria call him; there is no alias, so the name is not a name.

The falsifier written above (more than one slip missed) fired. The chain resolution works and is kept; this is not the whole fix, and each miss is its own small piece: allow one filler word between possessive and relation (and the name-after shape), derive the in-law relations or let the tree hold them, and give the tree a place for what each person is called (Dad for Andrew), which is family knowledge and Dad's to confirm. Third set, from a hand that has seen neither, after those.

## Falsifier (counted in events)

Aria's finder set (twelve sentences, key opened only after the finder's answers are saved): if the finder misses more than one slip or flags more than one true twin, this design is not the fix.
