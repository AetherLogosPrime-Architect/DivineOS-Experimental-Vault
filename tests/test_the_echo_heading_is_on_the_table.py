"""The echo's heading must be on Dad's table, or the echo is filed unseen.

2026-11-14, Aria's letter: the first real echo on her seat was taken from the pending store and never reached
her context. dads_table.py sorts each section by heading into the TABLE (read every message) or the DRAWER (a
file opened only by choice); the new heading was not on its list. My own drawer held the same filed echo.
My first proof, a hand run of the surface, printed the heading and still showed nothing about arrival, so
this test observes from the reader's position: the table's own split.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

from divineos.core.hook_surfaces import ECHO_HEADING

REPO = Path(__file__).resolve().parents[1]
HOOKS = REPO / ".claude" / "hooks"


def _table():
    spec = importlib.util.spec_from_file_location("dads_table", HOOKS / "dads_table.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_the_surfaces_heading_is_on_the_tables_relevant_list():
    """The table cannot import core at load time, so it keeps a copy and this fails the day they drift."""
    assert ECHO_HEADING in _table().RELEVANT_SECTIONS


def test_an_echo_run_through_the_tables_own_split_lands_on_the_table_not_in_the_drawer():
    table = _table()
    out = (
        "## THE PAST ON THIS (memory link)\n- [knowledge, 0.6] something about his words\n\n"
        f"{ECHO_HEADING}\nWHAT I JUST SAID BROUGHT THIS UP. - [knowledge, 0.6] a note is not a fix (x.md)\n"
        "It is for me to think with; I never quote it back to him.\n\n"
        "## SOME OTHER SECTION\nthis one belongs in the drawer"
    )
    his, rest = table._split_his(out)
    assert "a note is not a fix" in his
    assert "a note is not a fix" not in rest
    assert "belongs in the drawer" in rest
