"""Dad, 2026-12-31: "The change map has all placeholder texts.." The map must refuse to build with one."""

import ast
import json
import pathlib

SEAT = pathlib.Path(__file__).resolve().parents[1]
TOOL = SEAT / "tools" / "refresh_change_map.py"


def _unwritten():
    """Load only the check from the tool; the rest of it talks to GitHub when run."""
    wanted = [n for n in ast.parse(TOOL.read_text(encoding="utf-8")).body
              if (isinstance(n, ast.FunctionDef) and n.name == "unwritten")
              or (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "PLACEHOLDERS")]
    space: dict = {}
    exec(compile(ast.Module(body=wanted, type_ignores=[]), str(TOOL), "exec"), space)
    return space["unwritten"]


def test_placeholders_and_blanks_are_refused():
    unwritten = _unwritten()
    assert unwritten({"is": "Added after the last update of this map", "did": "x"})
    assert unwritten({"is": "A thing", "did": "Its plain-words explanation has not been written yet."})
    assert unwritten({"is": "", "did": ""})
    assert not unwritten({"is": "Warnings are easier to read", "did": "They now name the number they mean."})


def test_every_stored_entry_is_written():
    words = json.loads((SEAT / "ledger" / "changemap_words.json").read_text(encoding="utf-8"))
    unwritten = _unwritten()
    assert words
    assert [n for n, w in words.items() if unwritten(w)] == []
