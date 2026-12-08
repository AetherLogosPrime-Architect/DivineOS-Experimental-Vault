"""A walk whose findings restate one another cannot close.

Dad, 2026-12-08: the walk gamed itself, one voice with a label on each answer, so enforcement goes in the
structure before any lens is walked again. The distinctness measure already exists (finding_distinctness);
this makes the close refuse when it is too high, so a restated batch can't pass as separate lenses.
"""

from divineos.core import council_walk as cw


def test_a_restated_batch_is_refused_at_close():
    refusal = cw.distinctness_refusal({"mean": 0.66, "max": 0.82})
    assert refusal is not None, "a walk with restated findings must be refused at close"
    assert "restat" in refusal.lower()


def test_distinct_findings_are_allowed_to_close():
    assert cw.distinctness_refusal({"mean": 0.22, "max": 0.30}) is None
