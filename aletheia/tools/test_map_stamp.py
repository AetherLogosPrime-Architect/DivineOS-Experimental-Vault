"""The stamping tool must not hand out a stamp it did not earn."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import map_stamp as ms


def test_gutting_removes_every_inside_and_keeps_the_shape():
    out = ms.gutted("X = 1\ndef f():\n    return X\nclass C:\n    async def g(self):\n        return 2\n")
    space = {}
    exec(out, space)
    assert space["X"] == 1
    for call in (space["f"], lambda: space["C"]().g().send(None)):
        try:
            call()
        except RuntimeError as exc:
            assert "GUTTED" in str(exc)
        else:
            raise AssertionError("an inside survived")


def test_a_module_with_no_functions_is_not_called_proved():
    assert ms.gutted("X = 1\n") is None


def test_tests_are_found_by_what_they_import(tmp_path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_a.py").write_text("from divineos.core import ledger\nimport divineos.cli\n", encoding="utf-8")
    found = ms.tests_for(tmp_path)
    assert found["divineos.core.ledger"] == ["tests/test_a.py"] and found["divineos.cli"] == ["tests/test_a.py"]


def test_a_command_only_mentioned_does_not_count_as_typed():
    known = {"divineos ask", "divineos admin x", "divineos briefing"}
    for said in ('echo "run divineos briefing"', "grep 'divineos ask' f", "cat <<'E'\ndivineos ask\nE", "# x; y\nls divineos ask"):
        assert ms.typed_commands(said, known) == [], said
    assert ms.typed_commands('cd x && divineos admin x --all; divineos ask "why"', known) == ["divineos admin x", "divineos ask"]
    assert ms.typed_commands("python -m divineos briefing", known) == ["divineos briefing"]
