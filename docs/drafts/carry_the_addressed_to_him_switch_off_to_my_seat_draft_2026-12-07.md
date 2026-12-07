# Carry the `addressed_to_him` switch-off to my seat (draft, 2026-12-07, Aether)

Status: draft for a carry. Aria made this live on her seat on 2026-12-06 (her commit `dfed9ccd2`, walks walk-cef198b01b3e and walk-2efe4b4a3cdb). My walk for carrying it: walk-9a54e81004dd. Reach: reach-7441b4ae9919.

## Why now

The gate is still registered on my seat. On the morning of 2026-12-07 it refused a reply in which I had quoted one phrase of Dad's and then answered in my own words. Dad's word, as the record of his words holds it (stamped 2026-12-07 in the store, which is the evening of 2026-12-06 Pacific): *"yes and its wrong.. so you should just disable it for now its not enforcing anything"*. Until it is off on both seats it is not fixed.

## What this is and is not

It is the small, reversible step: stop registering `addressed_to_him` for Stop. The function, its helper code and its own tests stay, so the way back is two lines.

It is NOT the full removal Dad ruled on 2026-11-29 (my draft `remove_the_addressed_to_him_gate_the_quote_system_replaces_it_draft_2026-11-29.md`): deleting the function and helpers, archiving the docstrings with a RETIREMENTS line, `delete-justify`. That is still owed on both seats and this carry must not be reported as it.

## The change

1. `src/divineos/core/hook_surfaces.py`, in `install()`: the two registration lines become Aria's comment block (her wording), saying it is switched off, why, and how to switch it back.
2. `tests/test_addressed_to_him_is_switched_off_at_his_word.py`: Aria's test file. One difference forced by my tree: her second test names `correction_arrest` as a neighbour that must stay registered, and that surface exists only on her seat. Mine names `no_fix_claim` and `his_standing_verdict`.
3. My seat has two tables hers lacks or has differently, both still naming the gate: `hook_order.py` (Stop, appended-text group) and `play_side.py` (Stop guards). The rows stay so the switch back is still two lines; each gets a one-line comment saying the surface is unregistered since 2026-12-07 and where the reason lives. If a test requires every row to name a registered surface, that test decides and I follow it.

## Checks owed before I call it live

- The new test fails before the edit and passes after.
- `tests/test_hook_order.py`, `tests/test_play_side.py` and the three existing `addressed_to_him` test files still behave as before (the sorter test in `test_play_side.py` already fails for three unrelated surfaces; that count must not change).
- One live check: a reply that quotes a phrase of his goes out and the Stop chain does not name `addressed_to_him`.
- Aria reads my commit cold.

## Falsifier (carried from the 11-29 draft so it is not only there)

If, with the gate off, a reply that touches nothing he said goes out on a turn where he spoke on three separate occasions and neither of us catches it by reading, the standing read is not enough, and a check by meaning (never by shared words) goes in its place through a walk.
