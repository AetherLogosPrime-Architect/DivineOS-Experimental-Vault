"""The to-do belt and the pre-registration store call the same rows due, for both kinds of row.

2026-12-07: a docstring in task_belt._is_due (mine, commit 90ba9a559) said the belt decides by date
alone for every row and so disagrees with the store about rows filed with a use count. That was
inferred from reading, not measured. The store resolves a use-counted row's review_ts when it reads
the row (a moment once due, a date far past any horizon until then), so a date check on what the
store hands back may already agree. These tests ask real rows through the real belt path.
"""

from __future__ import annotations

import time

from divineos.core import task_belt, unified_todos
from divineos.core.ledger import log_event
from divineos.core.pre_registrations.store import (
    _get_connection,
    file_pre_registration,
    get_overdue_pre_registrations,
)

EVENT = "TEST_BELT_AGREEMENT_EVENT"


def _use(n: int = 1) -> None:
    for _ in range(n):
        log_event(EVENT, "test", {"k": "v"}, validate=False)


def _file_counted(uses: int) -> str:
    return file_pre_registration(
        actor="aria",
        mechanism="a counted review",
        claim="c",
        success_criterion="s",
        falsifier="f",
        review_after_uses=uses,
        uses_of=EVENT,
    )


def _belt_due_ids() -> set[str]:
    return {i.item_id for i in unified_todos._prereg_todos() if task_belt._is_due(i)}


def _store_due_ids() -> set[str]:
    return {p.prereg_id for p in get_overdue_pre_registrations()}


def test_a_counted_row_not_yet_used_enough_is_not_a_task_on_either_side():
    _use()
    pid = _file_counted(uses=3)
    _use(2)
    assert pid not in _store_due_ids()
    assert pid not in _belt_due_ids()


def test_a_counted_row_is_a_task_on_both_sides_once_the_count_is_reached():
    _use()
    pid = _file_counted(uses=2)
    _use(2)
    assert pid in _store_due_ids()
    assert pid in _belt_due_ids()


def test_a_dated_row_past_its_date_is_a_task_on_both_sides():
    pid = file_pre_registration(
        actor="aria",
        mechanism="a dated review",
        claim="c",
        success_criterion="s",
        falsifier="f",
        review_window_days=7,
    )
    assert pid not in _belt_due_ids()
    conn = _get_connection()
    try:
        conn.execute(
            "UPDATE pre_registrations SET review_ts = ? WHERE prereg_id = ?",
            (time.time() - 30 * 86400, pid),
        )
        conn.commit()
    finally:
        conn.close()
    assert pid in _store_due_ids()
    assert pid in _belt_due_ids()
