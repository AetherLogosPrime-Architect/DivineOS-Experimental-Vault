"""The addressed_to_him Stop gate is switched off, at Dad's word, 2026-12-06.

Dad, after it refused three replies that had answered him (it matches a run of his
words, not whether he was reached): "yes and its wrong.. so you should just disable it
for now its not enforcing anything".

Switched off means unregistered: the function stays in the file so the work in it is
not lost and the switch back is one line, and the tests that call it directly still
pass. These tests pin only that the router no longer runs it.

Carried from Aria's seat (her commit dfed9ccd2). One difference: her neighbour list
names correction_arrest, which exists only on her seat, so this one names two that
both seats have.
"""

from divineos.core import hook_surfaces
from divineos.core.hook_router import registered


def test_addressed_to_him_is_not_registered_for_stop():
    hook_surfaces.install()
    assert "addressed_to_him" not in registered("Stop")


def test_the_other_stop_surfaces_beside_it_are_still_registered():
    hook_surfaces.install()
    names = registered("Stop")
    for kept in ("no_fix_claim", "his_standing_verdict"):
        assert kept in names, f"{kept} was lost when addressed_to_him was switched off"


def test_the_function_is_kept_and_still_works_for_the_switch_back():
    # With no transcript it must say it could not run, never read as a pass: the
    # body is intact, so switching it back on is the two registration lines only.
    outcome = hook_surfaces.addressed_to_him_surface({})
    assert outcome.name == "addressed_to_him"
    assert outcome.state == "could-not-run"
    assert not outcome.refused
