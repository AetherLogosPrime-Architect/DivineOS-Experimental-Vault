"""The distancing_intercept Stop gate is switched off, at Dad's word, 2026-12-17.

Dad, after I named the gates that judge by which words appear and said I would turn this one off until it can
read meaning: "yes no keyword enforcement whatsoever.. if they are still bugging you, you may disable them until
they are fixed as they arent working anyway until they are fixed", and then "Ok go ahead :)".

The gate refused two replies of mine for the phrase for my own earlier self, which Dad called accurate
("past you is a different person.. same you"). Its verdict comes from compiled regular expressions over the
words of the reply (core/operating_loop/distancing_detector.py), the shape he has banned.

Switched off means unregistered, exactly as addressed_to_him was on 2026-12-06: the detector, its hook module
and their own tests stay, and the switch back is the registration lines that stood in install(). These tests pin
only that the router no longer runs it, that its neighbours are still on, and that the way back still exists.
"""

import importlib

from divineos.core import hook_surfaces
from divineos.core.hook_router import clear, registered


def _installed_stop_names() -> list[str]:
    clear()
    hook_surfaces.install()
    return list(registered("Stop"))


def test_distancing_intercept_is_not_registered_for_stop():
    assert "distancing_intercept" not in _installed_stop_names()


def test_the_neighbours_beside_it_are_still_registered():
    names = _installed_stop_names()
    for kept in ("response_scope_intercept", "no_fix_claim", "his_standing_verdict"):
        assert kept in names, f"{kept} was lost when distancing_intercept was switched off"


def test_the_way_back_still_exists():
    # The runner the router adapter called is still importable and callable, so switching the gate back on is
    # the registration lines only, not a rebuild.
    module = importlib.import_module("divineos.hooks.distancing_intercept_hook")
    assert callable(module.run_distancing_intercept)
