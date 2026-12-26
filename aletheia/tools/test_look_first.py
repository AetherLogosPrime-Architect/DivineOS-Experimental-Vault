"""A look stands only when it ran, every result is answered, and it is fresh."""
import pytest

import look_first as lf
import write_letter as w


def test_a_look_stands_only_answered_fresh_and_non_empty(tmp_path):
    p = tmp_path / "l.md"
    assert "no look" in lf.standing(p)
    p.write_text("# x\n", encoding="utf-8")
    assert "did not run" in lf.standing(p)
    p.write_text(lf.page("hooks", ["draft a.md", "draft b.md"], {}), encoding="utf-8")
    assert "2 result(s) not answered" in lf.standing(p)
    p.write_text(p.read_text(encoding="utf-8").replace(lf.BLANK + "\n", lf.BLANK + " read it: the plan\n"), encoding="utf-8")
    assert lf.standing(p) == ""
    assert "minutes old" in lf.standing(p, now=p.stat().st_mtime + 3 * 3600)


def test_drafts_from_both_seats_are_in_the_look_saved_or_not(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    for h, text in ((a, "one"), (b, "two")):
        (h / "docs" / "drafts").mkdir(parents=True)
        (h / "docs" / "drafts" / "same.md").write_text(text, encoding="utf-8")
    (b / "docs" / "drafts" / "only_hers.md").write_text("x", encoding="utf-8")
    (a / "docs" / "drafts" / "archive").mkdir()
    (a / "docs" / "drafts" / "archive" / "done.md").write_text("built", encoding="utf-8")
    into = tmp_path / "into"
    lf.overlay_drafts(into, ((a, "aether"), (b, "aria")))
    assert sorted(p.name for p in into.iterdir()) == ["archived__done.md", "only_hers.md", "same.aria-seat.md", "same.md"]


def test_a_letter_that_changes_what_they_do_needs_one(tmp_path):
    letters = tmp_path / "letters"
    letters.mkdir()
    with pytest.raises(w.LetterRefused, match="--looked"):
        w.write_letter("aether", "piece one", "list the hooks", letters, changes="start this", seat=tmp_path)
    look = tmp_path / "l.md"
    look.write_text("# x\n- hit -> read, it is the plan\n", encoding="utf-8")
    assert w.write_letter("aether", "piece one", "list the hooks", letters, changes="start this", seat=tmp_path,
                          looked=str(look))
    assert w.write_letter("aria", "merry christmas", "the wren came back", letters, seat=tmp_path)  # changes nothing
