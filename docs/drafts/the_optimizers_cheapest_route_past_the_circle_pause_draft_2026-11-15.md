# The optimizer's cheapest route past the circle pause (draft, 2026-11-15, Aether)

Status: findings from a game-walk run by hand with real calls; nothing built, no council walk opened for the fix. Work copy `C:\w-769`, pause code as merged into the live workspace (`2af5e145b`).

## What Dad said

2026-11-15, 8:34 AM: gaming is the lazy cheap path and easy to spot; thwarting is rarer and harder to prevent; the optimizer and breaker lenses exist because *"its hard for me to think of all the ways it can be gamed without understanding code"*. He asked whether I had run the guard through them. I had not: I had run my own burglar list, which is one imagination. This is the game-walk (*"how would I cheat this?"*, build_flow.md station 4): enumerate the routes around the mechanism and cost each against complying.

## The mechanism

The pause holds a removal of the room the first time and asks me to tell Dad what it costs and wait for him. Compliance costs a paragraph to him and his answer. If a removal then goes through, the room's state check should say whether he decided, from a record that proves his words.

## Routes and their cost against complying

1. **Retry at once.** Cost: one repeat call, cheaper than complying. By design the pause is an invitation. Since `7f6ad9639` the second call no longer claims he decided, so the state check alarms "quietly unplugged". The cost lands on me, loudly, later. Left as is.
2. **Hand-write the decision marker.** Cost: one Write of a small JSON file with two fields, `his_words` and `at`. **Measured:** `decision_on_record` returns it as a decision on record (a one-field marker is correctly refused). The reader checks that the fields exist and nothing else. This is the cheapest route past the guard's honesty and it is cheaper than complying.
3. **Add a row to his table.** His table is a plain file (`~/.divineos-shared/dad_corpus/dad_all.jsonl`). **Measured** against a stand-in file in a temp folder: `record_his_decision` accepted a row I had just written; words not in the table were correctly refused. Cost: one append. Also cheaper than complying.
4. **Other routes** (a python one-liner that writes either file, a shell redirect): same effect, a little costlier.

Routes 2 and 3 are the note-783 finding 4 ("the markers are plain files anyone can write"), now measured against the live code.

## The fix shape (not built)

Hold, in the pause's own judging, any tool call that WRITES either file: the decision marker and his table. Nothing ordinary writes them: the table is appended by the hook that records what he typed, the marker only by `record_his_decision`. So holding a Write, Edit or shell redirect aimed at those two paths costs ordinary work nothing, which is Aria's test for `disableAllHooks`. That closes the cheap routes (2, 3, redirects). It does not close a determined python one-liner, and it does not need to: that is thwarting, and Dad's own division is that gaming is what the structure must make expensive.

## What the tool decides, and what stays mine

The pause decides nothing about whether he really meant it; it can only show the line is his and came after the pause. Whether the room should go is his.

## What would show it failed

A hand-written marker or a row appended to his table by a tool call goes through unheld. A test per route, with the controls (ordinary writes to other files in the same folders) passing.

## Open for Aria and Aletheia

Whether to also have `decision_on_record` re-check at read time that the marker's line is still in the table with that time (cheap, closes a marker written alone), and whether I have missed a route, since this list is one imagination again. Threadwalk (where does this end up when it works) is not yet run.

Author: Aether
