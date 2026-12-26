"""The door shuts on new tools and the night list without a look, opens with one, and lets mends through."""
import look_doorman as d
import look_first as lf


def test_new_work_needs_an_answered_look(tmp_path):
    tools, bench, looks = tmp_path / "tools", tmp_path / "bench", tmp_path / "looks"
    for p in (tools, bench, looks):
        p.mkdir()
    (tools / "old.py").write_text("x", encoding="utf-8")
    ask = lambda path: d.refusal({"tool_input": {"file_path": str(path)}}, looks, tools, bench)
    assert "LOOK FIRST" in ask(tools / "new.py")
    assert "LOOK FIRST" in ask(bench / "tonight_2026-01-01.md")
    assert ask(tools / "old.py") == ""            # mending what exists
    assert ask(tools / "look_first.py") == ""     # its own cure
    assert ask(tmp_path / "scratch.py") == ""
    (looks / "l.md").write_text("- hit ->\n", encoding="utf-8")
    assert "LOOK FIRST" in ask(tools / "new.py")  # unanswered does not open it
    (looks / "l.md").write_text("- hit -> read, nothing built there\n", encoding="utf-8")
    assert ask(tools / "new.py") == ""
    assert lf.standing(looks / "l.md") == ""
