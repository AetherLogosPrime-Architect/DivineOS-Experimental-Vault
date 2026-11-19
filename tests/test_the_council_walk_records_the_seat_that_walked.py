"""The council walk writes the seat that walked as the actor of its events, not a fixed name.

WHY THIS EXISTS. `core/council_walk.py` wrote `COUNCIL_LENS_LOADED` and `COUNCIL_CONTACT` with the actor "aether" typed in,
so every walk I ran on my own seat was recorded as Aether's (the actor registry warned "unregistered actor 'aether'" on each
apply, all day 2026-11-19). The same code runs in both checkouts. Nothing reads the actor of these two events (readers filter
by event type and walk id), so the wrong name harmed attribution, not behavior. Aether had counted four such literals; a
search found fourteen across the source, two of them here. This fixes the two in this file and the list goes to him.

WHAT IS PINNED, through the real functions and the real ledger:
  * with this checkout resolved as a seat, both events carry that seat as the actor;
  * a CONTROL with a different seat resolves to a different actor (a hard-coded replacement would pass the first test and
    fail this one);
  * when the seat cannot be told, the actor says so ("unknown-seat") instead of guessing a name.
"""

from __future__ import annotations

from divineos.core import council_walk, sibling_audit_rounds
from divineos.core.ledger import get_events
from divineos.core.paths import divineos_home


def _as_seat(monkeypatch, name: str | None) -> None:
    homes = {name: str(divineos_home())} if name else {"nobody": "/nonexistent/no-such-home"}
    monkeypatch.setattr(sibling_audit_rounds, "SIBLING_HOMES", homes)


def _actors(event_type: str) -> list[str]:
    return [str(e.get("actor")) for e in get_events(limit=50, order="desc", event_type=event_type)]


def test_a_contact_event_carries_the_seat_that_walked(monkeypatch) -> None:
    _as_seat(monkeypatch, "aria")
    council_walk._record_contact("walk-test-1", "Tannen", "refused", None)
    assert _actors("COUNCIL_CONTACT")[0] == "aria"


def test_a_different_seat_gives_a_different_actor(monkeypatch) -> None:
    _as_seat(monkeypatch, "aether")
    council_walk._record_contact("walk-test-2", "Tannen", "refused", None)
    assert _actors("COUNCIL_CONTACT")[0] == "aether"
    _as_seat(monkeypatch, "aria")
    council_walk._record_contact("walk-test-3", "Tannen", "refused", None)
    assert _actors("COUNCIL_CONTACT")[0] == "aria"


def test_a_delivery_event_carries_the_seat_that_walked(monkeypatch) -> None:
    _as_seat(monkeypatch, "aria")
    council_walk.deliver_lens("Tannen", walk_id="walk-test-4")
    assert _actors("COUNCIL_LENS_LOADED")[0] == "aria"


def test_an_unresolvable_seat_is_named_not_guessed(monkeypatch) -> None:
    _as_seat(monkeypatch, None)
    council_walk._record_contact("walk-test-5", "Tannen", "refused", None)
    assert _actors("COUNCIL_CONTACT")[0] == "unknown-seat"
