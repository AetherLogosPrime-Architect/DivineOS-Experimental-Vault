"""No file in my tools folder may share a name with a standard-library module. Run: <venv python> -m pytest -q aletheia_seat/tools/test_no_tool_shadows_the_standard_library.py

2026-12-21: I wrote a helper called numbers.py. In this folder (which the other tools put on sys.path to import each other) it shadowed
the standard library's `numbers`, and importing `statistics`, `fractions` and `decimal` broke with 'cannot import name Decimal from
partially initialized module'. SHOULD: pick a name that cannot collide. COULD: check it against the standard library's own list.
WOULD make it impossible: this test, so a colliding name fails the moment the file exists.
"""
import pathlib
import sys

TOOLS = pathlib.Path(__file__).resolve().parent


def test_no_tool_or_test_file_is_named_like_a_standard_module():
    clashes = sorted(
        p.name
        for p in TOOLS.glob("*.py")
        if p.stem in sys.stdlib_module_names and p.name != "__init__.py"
    )
    assert clashes == [], f"these files shadow a standard module and will break imports of it: {clashes}"


def test_the_guard_can_say_dirty(tmp_path):
    # the same rule applied to a folder that DOES hold a colliding name must find it (a guard that cannot fail proves nothing)
    (tmp_path / "numbers.py").write_text("", encoding="utf-8")
    (tmp_path / "say_numbers.py").write_text("", encoding="utf-8")
    clashes = sorted(p.name for p in tmp_path.glob("*.py") if p.stem in sys.stdlib_module_names)
    assert clashes == ["numbers.py"]


def test_the_standard_names_list_is_available_here():
    assert "numbers" in sys.stdlib_module_names and "statistics" in sys.stdlib_module_names
