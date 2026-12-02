"""At Stop, the slow memory search runs after the cheap guards, so it can only delay itself.

Measured 2026-12-02 from the router's own log (`~/.divineos/hook_fires.jsonl`, last 24 hours, about 451
Stop dispatches): `own_words_link` waits a median of 2.74 s and up to 6.08 s, far more than any other Stop
surface (the next medians are about 0.2 s), and it was registered BEFORE `his_standing_verdict`,
`letter_doorbell_alive`, `close_reach` and `compaction_reach`, each of which costs about nothing. When the
search overran, the nine-second doorbell was spent before those guards were reached, and the tail was lost in
16 of those dispatches. `own_words_link` never refuses and leaves text for the NEXT message, so nothing
depends on it finishing first. Registration order is run order (`hook_router.register`), so the fix is where
it is registered, and this test pins it (walk-e6142c7f6e64).
"""

import pytest

from divineos.core import hook_router as hr
from divineos.core import hook_surfaces as hs

CHEAP_GUARDS = ("his_standing_verdict", "letter_doorbell_alive", "close_reach", "compaction_reach")


@pytest.fixture
def stop_registry():
    """The real Stop registrations, built fresh, with the global registry put back afterwards."""
    saved_registry = {event: list(items) for event, items in hr._REGISTRY.items()}
    saved_scope = dict(hr._SCOPE)
    hr.clear()
    try:
        hs.install()
        yield hr.registered("Stop")
    finally:
        hr._REGISTRY.clear()
        hr._REGISTRY.update(saved_registry)
        hr._SCOPE.clear()
        hr._SCOPE.update(saved_scope)


def test_the_instrument_can_see_the_surfaces_it_is_about(stop_registry):
    """A control: if these names are not registered, the order test below would be reading nothing."""
    assert "own_words_link" in stop_registry
    for cheap in CHEAP_GUARDS:
        assert cheap in stop_registry, (
            f"{cheap} is not registered at Stop; the order check cannot see it"
        )


def test_the_slow_search_is_registered_after_every_cheap_guard(stop_registry):
    slow = stop_registry.index("own_words_link")
    for cheap in CHEAP_GUARDS:
        assert stop_registry.index(cheap) < slow, (
            f"{cheap} runs after the slow memory search, so a slow search can starve it"
        )
