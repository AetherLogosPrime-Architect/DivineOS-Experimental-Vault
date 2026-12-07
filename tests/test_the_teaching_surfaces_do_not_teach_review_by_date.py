"""No teaching page or scanned source file says a pre-registration review is set by a date.

Retired by Dad 2026-10-16, refined 2026-11-09: a new review falls due after a named number of
uses; elapsed time may sit beside the count and is never the only measure. An older row filed
without a count still falls due by its date, so a sentence may say that, truthfully, and the
patterns below key on the retired phrasings and never on the word date alone.

These are the seven lines a scan of the checker's own surface list found on 2026-12-07 once
the wording fix of #865 had landed. The belt (task_belt._is_due) was first
thought to be a behaviour gap kept as its own piece; measured the same night, it agrees with the
store for both kinds of row, and its comment says so.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

RETIRED = [
    re.compile(p)
    for p in (
        r"(?i)--review-days\s+\d+",
        r"(?i)\bscheduled\s+review\s+date\b",
        r"(?i)\breview\s+date\s+has\s+passed\b",
        r"(?i)\bwhose\s+date\s+has\s+passed\b",
        r"(?i)\breview\s+30d\b",
        r"(?i)\breview\s+30\s+days\s+out\b",
        r"(?i)\bhonest\s+review\s+clock\b",
    )
]

SURFACES = (
    "README.md",
    "src/divineos/cli/knowledge_commands.py",
    "src/divineos/core/pre_registrations/__init__.py",
    "src/divineos/core/pre_registrations/store.py",
    "src/divineos/core/pre_registrations/summary.py",
    "src/divineos/core/task_belt.py",
)


def _source_of(rel: str) -> str:
    # The python files are read through the imported module, so the test depends on the code
    # it names; README is a page and is read as one.
    if rel.endswith(".py"):
        import importlib
        import inspect

        dotted = rel.removeprefix("src/").removesuffix(".py").replace("/", ".")
        dotted = dotted.removesuffix(".__init__")
        return inspect.getsource(importlib.import_module(dotted))
    return (ROOT / rel).read_text(encoding="utf-8")


def _hits(rel: str) -> list[str]:
    return [
        f"{rel}:{n}: {ln.strip()[:90]}"
        for n, ln in enumerate(_source_of(rel).splitlines(), 1)
        if any(p.search(ln) for p in RETIRED)
    ]


def test_no_scanned_surface_says_a_review_is_set_by_a_date():
    found = [h for rel in SURFACES for h in _hits(rel)]
    assert not found, "retired wording still taught:\n" + "\n".join(found)


def test_the_belt_comment_says_the_belt_agrees_with_the_store_and_why():
    # 2026-12-07: this comment once called the belt's date check a known gap against use-counted
    # rows. Measured with real rows (test_the_belt_and_the_store_agree_on_which_reviews_are_due),
    # the store resolves a counted row's date when it reads the row, so there is no gap.
    import inspect

    from divineos.core.task_belt import _is_due

    flat = " ".join((inspect.getdoc(_is_due) or "").split()).lower()
    assert "known gap" not in flat
    assert "agree" in flat and "use count" in flat


def test_the_belt_decides_by_the_resolved_date_the_store_hands_it():
    # Characterization, on purpose: the belt's check is a date check, and it is right for both
    # kinds of row only because the store resolves a counted row's date before the belt sees it.
    # If that resolution ever moves, the agreement test next door is the one that fails.
    from divineos.core.task_belt import _is_due
    from divineos.core.unified_todos import TodoItem

    sample = {
        "source": "prereg",
        "item_id": "x",
        "summary": "s",
        "priority": 0,
        "age_days": None,
    }
    assert _is_due(TodoItem(**sample, extra={"overdue_days": 3.0})) is True
    assert _is_due(TodoItem(**sample, extra={"overdue_days": 0})) is False
