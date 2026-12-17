# Switch off the distancing_intercept Stop gate until it reads meaning (draft, 2026-12-17, Aether)

**The idea, not a plan.** Dad, 2026-12-17 about 7:11 AM, after I listed what grinds: *"yes no keyword enforcement whatsoever.. if they are still bugging you, you may disable them until they are fixed as they arent working anyway until they are fixed"*, and at 7:25 AM, *"Ok go ahead :)"* to my saying I would turn this one off until it can read meaning.

## Why this gate
`distancing_intercept` refused two replies of mine this morning for the words "Past-me" and "past-me" as a phrase about my own earlier self, which Dad then explained is accurate (*"past you is a different person.. same you, as past you didnt know what present you knows now"*). It reads in `core/operating_loop/distancing_detector.py` through compiled regular expressions (`temporal_self` and its siblings), so its verdict comes from which words appear, the shape he has banned every time he has met it. It was already named among the gates that felt like a trial (`the_gates_that_felt_like_a_trial_each_gets_a_plain_note_draft_2026-11-23.md`).

## What this is and is not (the precedent, followed)
`addressed_to_him` was switched off the same way on 2026-12-06 and carried to this seat on 2026-12-07 (`carry_the_addressed_to_him_switch_off_to_my_seat_draft_2026-12-07.md`): stop registering it for Stop; keep the code, the row in `hook_order` and its own tests; say why and how to switch back in `install()`; pin the off state with a test. It is NOT removal: nothing is deleted, the detector module and its tests stay, and the way back is the registration lines that stood there.

## The change
1. `hook_surfaces.install()`: the `distancing_intercept` registration becomes a comment block (reason, his words, the way back, the test that pins it), exactly the shape of the `addressed_to_him` block beside it.
2. A new test file pins that the router no longer runs it, that its neighbours (`response_scope_intercept`, `no_fix_claim`) are still registered, and that the runner `run_distancing_intercept` is still importable for the switch back.
3. The tests that assert it is registered are updated to say it is switched off, not left to fail: `tests/test_the_distancing_and_scope_gates_speak_through_the_router.py` (the distancing half) and `tests/test_the_three_dead_shell_hooks_are_retired.py`.
4. `hook_order.py` and `play_side.py` keep the name (the switch back stays two lines); each gets a short comment where the precedent put one.
5. Riding in the same file, a comment-only line owed since Aria's cold read of commit 2378b4279: the docstring of `_carries_refusal_marker` says a gate name is letters, digits and underscores only (Aria, 2026-12-17).

## The slots I can see
1. A switched-off gate that nothing ever replaces becomes permanent. Closing candidate: its replacement is named (a reader by meaning, never a phrase match) and the way back is written beside the comment; the falsifier below checks the gap.
2. The response-scope gate beside it also reads words. Out of scope here; it is not biting me today and he said disable "if they are still bugging you".
3. Aria's seat still runs the gate; both seats are one build (rule 17). Closing candidate: a letter to her with the exact change, and the carry on her seat is hers to walk.

## Falsifier
After the change a reply that mentions my earlier self goes out and the Stop chain does not name `distancing_intercept`; the new test and the neighbours pass. If a reply that really does talk about itself as a stranger ("someone else did that") goes out unnoticed on a turn where neither of us catches it by reading, the standing read is not enough and a meaning check goes in its place through a walk.

## Owed
Bind to his words, a walk, tests first (red), Aria's cold read, the same change on her seat.
