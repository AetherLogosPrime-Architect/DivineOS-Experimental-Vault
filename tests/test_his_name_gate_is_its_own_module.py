"""`his_name_gate` (his name is not a key) and `his_words` (his words are his) are two modules, not one.

They took the same file name on the same day (2026-09-23) and met as an add/add conflict in the catch-up with main
(walk-d5d184e8bd8f). Main's `his_words.py` is the quote index; mine refuses a bypass reason that leans on Dad's name
without his real recent words. Both define a function called `check_quote` or `refusal`, so a caller that reaches the
wrong module gets the wrong function without an error. This pins the separation.
"""

from __future__ import annotations

import ast
from pathlib import Path

from divineos.core import his_name_gate, his_words

ROOT = Path(__file__).resolve().parents[1]
MINE = ("invokes_him", "his_recent_turns", "check_quote", "refusal", "Verdict")
ONLY_MINE = ("invokes_him", "his_recent_turns")


def test_the_name_gate_has_its_own_module_with_its_functions() -> None:
    for name in MINE:
        assert hasattr(his_name_gate, name), f"{name} is missing from his_name_gate"


def test_mains_quote_index_does_not_define_the_name_gate_functions() -> None:
    for name in ONLY_MINE:
        assert not hasattr(his_words, name), f"{name} leaked into his_words (main's module)"


def _python_files() -> list[Path]:
    found: list[Path] = []
    for folder in ("src", "tests", "scripts", ".claude"):
        found += [p for p in (ROOT / folder).rglob("*.py") if "__pycache__" not in p.parts]
    return found


def test_nothing_reaches_my_functions_through_the_old_module_name() -> None:
    """A caller that imports his_words as hw and then uses a name only my module has is the silent break."""
    offenders = []
    for path in _python_files():
        if path.name == "test_his_name_gate_is_its_own_module.py":
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except (SyntaxError, UnicodeDecodeError):
            continue
        aliases = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module == "divineos.core":
                aliases |= {a.asname or a.name for a in node.names if a.name == "his_words"}
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Attribute)
                and isinstance(node.value, ast.Name)
                and node.value.id in aliases
                and node.attr in ONLY_MINE
            ):
                offenders.append(
                    f"{path.relative_to(ROOT)}:{node.lineno} {node.value.id}.{node.attr}"
                )
    assert not offenders, f"these still reach my functions through his_words: {offenders}"


def test_the_two_callers_import_the_new_name() -> None:
    for rel in (
        "src/divineos/cli/council_required_commands.py",
        "src/divineos/cli/work_item_commands.py",
    ):
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert "from divineos.core import his_name_gate as hw" in text, rel


def test_text_that_means_my_module_names_the_new_path() -> None:
    """Header rot: three places named core/his_words.py and meant the name gate; no import check reads them."""
    for rel in (
        "src/divineos/cli/work_item_commands.py",
        "src/divineos/core/work_item_doorman.py",
        "tests/test_the_gate_key_names_every_file_written.py",
        "tests/test_his_name_is_not_a_key.py",
    ):
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert "core/his_words.py" not in text, f"{rel} still points at main's module"
