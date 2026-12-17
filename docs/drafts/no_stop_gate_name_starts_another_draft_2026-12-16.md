# No Stop gate may be named as the start of another's (draft, 2026-12-16, Aether)

**The idea, not a plan.** Written the night of 12-16, volley mode with Aria. Nothing here is built; the test is the proposal.

## Why

The router's default (2751cf169) makes a refusing Stop gate judge only what I said after its own last refusal. It finds that refusal by looking for the words `BLOCKED by <name>` *contained in* a harness record (`hook_surfaces._last_assistant_blocks`). Aria's names fix (19680250d, her tree) makes every refusing gate carry that marker, first or later.

Containment has one quiet failure: a gate whose name is the beginning of another gate's name would find the other's refusal as its own, stop reading too early, and judge less than it should. I checked it on 12-16 against the twenty Stop names in the `hook_order` rows: none is the start of another, so it is safe **today**. That is a property of a list, and a list changes when a surface is added. Nothing holds it.

## The change

Two small tests in `tests/test_hook_order.py`, where the rows and the registered surfaces already live:

1. a control that proves the check can fail (a planted pair `landed_claim` and `landed_claim_late` is found);
2. the real check, over the registered Stop surfaces and the Stop rows together: no name starts another.

It is green on arrival because it pins a true property; the control is what shows it can be red. This is said, not hidden.

## What the walk changed (walk-f5f1614d4c65, eight lenses, all eight found the same thing)

The pin test is the **wrong layer**. It guards a naming rule on future gate authors, and its failure direction is the unsafe one: with a collision a gate reads LESS than it should (stops at the other gate's refusal), so a real slip could go unjudged, and the test only says so after someone runs it. Dijkstra: the invariant is preserved by construction only if the reader matches the marker exactly. Taleb and Carmack: remove the fragility (the substring match) instead of adding a rule to guard it. Norman: put the knowledge in the world, so any name just works. Polya: I never ran the reader on a planted colliding pair, so the first step is that red test. Wayne: the marker has three failure modes (a name that starts another; a marker quoted inside another gate's reason; regex characters in a name); fix the first, measure the second.

**So the build is now:** the two readers that look for `BLOCKED by <name>` (`hook_surfaces._last_assistant_blocks` and `_assistant_text_since_refusal`) match the marker as a whole token: followed by the end, or by something that is not part of a name. A red test first, in `tests/test_a_refusing_stop_gate_judges_only_what_came_after_its_own_refusal.py` (my existing file for this reader): two gates where one name starts the other, the later gate's refusal must not bound the earlier gate's read. Then the same test green, plus the eight-record replay unchanged. The names test in the first section is **not built**; it would add a rule the reader no longer needs.

Overlap note, said plainly: the eight findings read 0.55 mean distinctness against a 0.21 to 0.27 reference for real walks. On a question with one answer, agreement is the expected shape, not a sign the walk was thin.

## What it will not see

It checks names, not what a record says. A reason text that happens to quote `BLOCKED by <name>` of another gate is a separate question (my own text quoting the marker is already not a boundary, because only harness records of the user role bound the walk). A name used by a PreToolUse surface is not checked here; the marker matters only for Stop.

## What would change my mind

A Stop surface already registered under a name that starts another's, which the real check would then fail on at once and I would rename one of them.
