"""A walk opened with a scope seats the Breaker at open, so closing it cannot refuse for a Breaker nobody added.

2026-12-09. Every walk FOR files refused to close until the Breaker lens had a finding (Dad 2026-11-13: the breaking
round), and the seating only sometimes drew the Breaker, so I added it by hand with a recorded reason five or six
times in one day and relearned the same refusal each time. That is a step that depends on my remembering, and a
slot the optimizer can leave unfilled until the end. Seating it at open takes the slot away: the lens is not free
(it still needs a real finding with contact, or the walk cannot close) and I still cannot pick my council: scope
reaches nothing that CHOOSES lenses (test_council_walk.py pins that); a lens the rule requires is added after the
seater has answered, never instead of it. Walk walk-a40ac0cef57e (this very change).

NOT CLAIMED: that a seated Breaker means anything was broken. Presence only; the contact rule and the other seat's
sampled read are what grade a finding.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from divineos.core import council_walk as cw

PROBLEM = (
    "Whether a walk that is for files should seat the lens that breaks it at the moment it opens"
)
SCOPE = ("src/divineos/core/council_walk.py",)


@pytest.fixture(autouse=True)
def _isolated(tmp_path, monkeypatch):
    monkeypatch.setattr(cw, "divineos_home", lambda: tmp_path)
    yield


def _seats(*names):
    return [SimpleNamespace(expert_name=n, origin="drawn", score=0.0) for n in names]


def _lens_rows(walk_id):
    conn = cw._conn()
    try:
        return conn.execute(
            "SELECT lens, origin FROM walk_lenses WHERE walk_id = ?", (walk_id,)
        ).fetchall()
    finally:
        conn.close()


def test_a_scoped_walk_seats_the_breaker_even_when_the_draw_did_not(monkeypatch):
    monkeypatch.setattr(
        cw, "_surface_seats", lambda problem, floor=5, rng=None: _seats("A", "B", "C", "D", "E")
    )
    opened = cw.open_walk(PROBLEM, scope=SCOPE)
    rows = dict(_lens_rows(opened["walk_id"]))
    assert rows.get("Breaker") == "required"
    assert "Breaker" in opened["lenses"], "the returned lens list tells me it is seated"


def test_a_breaker_the_draw_already_seated_is_not_doubled(monkeypatch):
    monkeypatch.setattr(
        cw,
        "_surface_seats",
        lambda problem, floor=5, rng=None: _seats("A", "B", "C", "D", "Breaker"),
    )
    opened = cw.open_walk(PROBLEM, scope=SCOPE)
    rows = _lens_rows(opened["walk_id"])
    assert [r for r in rows if r[0] == "Breaker"] == [("Breaker", "drawn")]


def test_an_unscoped_walk_is_not_given_a_breaker(monkeypatch):
    monkeypatch.setattr(
        cw, "_surface_seats", lambda problem, floor=5, rng=None: _seats("A", "B", "C", "D", "E")
    )
    opened = cw.open_walk(PROBLEM)
    assert "Breaker" not in dict(_lens_rows(opened["walk_id"]))


def test_a_scope_of_empty_strings_counts_as_no_scope(monkeypatch):
    monkeypatch.setattr(
        cw, "_surface_seats", lambda problem, floor=5, rng=None: _seats("A", "B", "C", "D", "E")
    )
    opened = cw.open_walk(PROBLEM, scope=("", "  "))
    assert "Breaker" not in dict(_lens_rows(opened["walk_id"]))


def test_the_seated_breaker_is_not_free_the_walk_still_cannot_close_without_its_finding(
    monkeypatch,
):
    from tests._walk_helpers import apply_delivered

    monkeypatch.setattr(
        cw,
        "_surface_seats",
        lambda problem, floor=5, rng=None: _seats(
            "Popper", "Schneier", "Feynman", "Taleb", "Dekker"
        ),
    )
    opened = cw.open_walk(PROBLEM, scope=SCOPE)
    walk = opened["walk_id"]
    for lens in ("Popper", "Schneier", "Feynman", "Taleb", "Dekker"):
        apply_delivered(cw, walk, lens, "a finding written inside the test")
    with pytest.raises(cw.WalkRefused) as refused:
        cw.close_walk(walk)
    assert "Breaker" in str(refused.value)


def test_scope_still_does_not_reach_the_seater(monkeypatch):
    """The property the existing test pins, held under this change: the seater is called the same with or without scope."""
    seen = []

    def recording(problem, floor=5, rng=None):
        seen.append((problem, floor))
        return _seats("A", "B", "C", "D", "E")

    monkeypatch.setattr(cw, "_surface_seats", recording)
    cw.open_walk(PROBLEM)
    cw.open_walk(PROBLEM, scope=SCOPE)
    assert seen[0] == seen[1]
