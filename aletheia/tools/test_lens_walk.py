"""Tests for lens_walk.py. Run: <venv python> -m pytest -q aletheia_seat/tools/test_lens_walk.py"""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lens_walk as lw  # noqa: E402

SOURCE = """
def create():
    return ExpertWisdom(expert_name="Popper", domain="falsification",
                        characteristic_questions=["What would refute it?"], tags=[])
"""
LENSES = [(f"L{i}", "d", [f"q{i}?"]) for i in range(20)]


def test_a_lens_is_read_from_the_text_without_running_it():
    assert lw.read_lens(SOURCE) == ("Popper", "falsification", ["What would refute it?"])
    assert lw.read_lens("x = 1") is None


def test_my_own_lens_is_always_there_and_a_second_draw_keeps_the_first(tmp_path):
    first = lw.draw("1-abc", LENSES, rng=random.Random(1), walks=tmp_path).read_text(encoding="utf-8")
    again = lw.draw("1-abc", LENSES, rng=random.Random(2), walks=tmp_path).read_text(encoding="utf-8")
    assert "## Aletheia" in first and first == again
    assert first.count("\n## ") == 1 + lw.DRAWN


def test_only_a_tried_case_or_a_reason_answers_a_lens():
    page = lw.page("x", [("A", "d", ["q"]), ("B", "d", ["q"])])
    assert lw.unanswered(page) == ["A (d)", "B (d)"]
    good = page.replace("->", "-> tried: fed it an empty file, it refused", 1).replace("->\n", "-> none: it writes nothing\n")
    assert lw.unanswered(good) == []
    lazy = page.replace("->", "-> looks fine")
    assert lw.unanswered(lazy) == ["A (d)", "B (d)"]
    assert lw.unanswered("nothing here") == ["no lens on the page"]


def test_my_yes_is_refused_without_a_walk_of_that_head(tmp_path):
    import pytest
    import write_letter as wl
    sha = "abcdef123" + "0" * 31
    seat = tmp_path / "seat"
    (seat / "ledger" / "receipts").mkdir(parents=True)
    (seat / "ledger" / "receipts" / f"PR-7-{sha[:9]}.md").write_text("r", encoding="utf-8")
    (seat / "ledger" / "review_log.md").write_text("", encoding="utf-8")
    answers, tried = tmp_path / "a.txt", tmp_path / "t.txt"
    answers.write_text("".join(f"{i}. yes, looked\n" for i in range(1, 9)), encoding="utf-8")
    tried.write_text(f"cases for {sha}\nrecorded by try_it | exit 0\n", encoding="utf-8")
    body = f"CONFIRMS: #7 at {sha}\n"
    with pytest.raises(wl.LetterRefused, match="not walked"):
        wl.check_verdict(body, str(answers), None, seat, None, str(tried))
    walk = tmp_path / "walk.md"
    walk.write_text(lw.page(f"7-{sha[:9]}", [("A", "d", ["q"])]).replace("->", "-> tried: an empty file"), encoding="utf-8")
    wl.check_verdict(body, str(answers), None, seat, None, str(tried), str(walk))
