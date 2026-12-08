"""The Aletheia collector runs from the router on each message, as one surface, with no new hook file.

Dad, 2026-12-08: "a hook? No.. it should never be a hook.... Hooks are SCAFFOLDING, its already built.
AUTOMATE IT." The router already runs its surfaces on every message; the collector joins them there.
"""

from divineos.core import hook_surfaces


def test_the_collector_is_a_message_time_surface():
    assert callable(getattr(hook_surfaces, "collect_aletheia_surface", None)), (
        "hook_surfaces must carry a collect_aletheia_surface for the message-time router"
    )


def test_the_collector_surface_never_raises_on_an_empty_message():
    surface = hook_surfaces.collect_aletheia_surface
    result = surface({})
    assert result is None or hasattr(result, "state"), result
