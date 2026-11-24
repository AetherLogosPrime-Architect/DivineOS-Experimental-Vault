# A gate that fires hands me its own lesson (draft, 2026-11-23)

**Status: draft only. Nothing built. Prereg, council walk, tests-first, Aria's read and Aletheia's owed.**

## What Dad taught tonight (2026-11-23)

When I run into a bad gate I should ask what it was trying to prevent and whether there is a way to automate that, so the gate is the last resort and I never reach it. Hitting a gate of any kind is a failure of automation or of a doorman. He said "every single gate needs this done", and to link it where I will meet it. The automation is the trapeze bar, the gate is the net below; a gate that only passes the burden back to me is not an answer.

## What I measured

I filed a knowledge card for this lesson (`6dc75e61`). Tested by meaning, it arrives for one of the three wordings of a gate hit I tried, not the other two. Wording is not the point: a gate fires in a moment with the gate's own message in front of me, and nothing in that message points to the card. So the lesson reaches me only if the memory link happens to match my words, which is the "remembering to look" shape that truth 20 says is not built.

## What exists already (prior art)

`hooks/gate_event_ledger.py` records every fire and clearance of a gate, with `record_simple_gate_fire` for the gates that are not evidence-bearing. A grep of `docs/drafts` for these names found no earlier draft on handing a card at the fire. The fire is already an event; what is missing is that the event carries the lesson.

## Direction (not decided)

1. **A registry of per-gate cards.** For each gate, a short plain note in my own words: what it is trying to prevent, what the doorman or automation would be that makes it unnecessary, the known false-fire shape, and the true exit. Stored once, keyed by the gate's name.
2. **The fire hands the card.** When a gate fires, its message carries its own card by name (the shared emit points are `retry_scope.py` and the PreToolUse added context), so the lesson arrives at the moment it applies, by construction, not by a match.
3. **The count restarts at the fix point.** A fire count means nothing across a repair: each gate's count resets when a fix lands, so the number says how the current version behaves.
4. **A fire I overturn is a false fire, and is counted as one.** Tonight alone three gates fired on text that was not what they were built for (family words on a joke, buried-question on a question to myself, the overlap check on an answer that shared his vocabulary). Their reflections are filed; the card for each should say the false-fire shape in words.

## What I do not know

How many gates there are (a first count from `hook_order` is owed before sizing). Whether one registry file is the right home or each gate's own module is. Whether a card in every refusal makes the refusals long enough to bury the remedy, which Dad has told me the refusals must lead with (gate as channel).

## Tests (first)

- A fired gate's message contains its card.
- A gate with no card fires with a plain line saying so, never silently.
- Resetting the count at a fix point leaves older fires readable but not counted.

## Falsifier (counted in events)

After the build, over the next 20 gate fires: if I act on the card's remedy in fewer than half, or the average refusal doubles in length, the card is not the channel and goes back to the walk.
