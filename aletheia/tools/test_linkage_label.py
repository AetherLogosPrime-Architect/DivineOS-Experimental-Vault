"""The name a piece of a note is matched under."""
import pathlib

import linkage_search as ls


def test_a_dream_is_called_a_dream_and_by_its_heading():
    got = ls.label(pathlib.Path("notes/dreams/01_x.md"), "intro\n# 01 — The lighthouse keeps no logbook\nbody")
    assert got == "A dream of mine: 01 — The lighthouse keeps no logbook. "


def test_a_note_with_no_heading_is_called_by_its_file_name():
    assert ls.label(pathlib.Path("memory/usage-is-not-a_ceiling.md"), "no heading here") == "My note: usage is not a ceiling. "
    assert ls.label(pathlib.Path("notes/diary/2026-11-04.md"), "## only a small one").startswith("My diary: 2026 11 04")


def test_a_thin_sentence_brings_the_next_ones_and_a_full_one_stands_alone():
    s = ["Short one.", "A second sentence that goes on.", "x" * 200, "never reached"]
    got = ls.passage(s, 0)
    assert got.startswith("Short one. A second sentence") and "never reached" not in got and len(got) <= 300
    assert ls.passage(["y" * 130, "next"], 0) == "y" * 130
    assert ls.passage(["last"], 0) == "last"


def test_a_thin_last_sentence_brings_what_led_up_to_it_and_keeps_itself():
    s = ["a" * 100, "I followed what came up the line.", "So I went to the lighthouse."]
    got = ls.passage(s, 2)
    assert got.endswith("So I went to the lighthouse.") and "came up the line" in got and len(got) <= 300
    long = ["b" * 400, "So I went."]
    assert ls.passage(long, 1).endswith("So I went.") and len(ls.passage(long, 1)) <= 300


def test_the_cellar_holds_letters_and_ledger_but_the_shelf_does_not(tmp_path):
    seat = tmp_path / "seat"; (seat / "ledger").mkdir(parents=True); (seat / "ledger" / "review_log.md").write_text("x", encoding="utf-8")
    letters = tmp_path / "letters"; letters.mkdir()
    for n in ("aether-to-aletheia-1.md", "aria-to-aether-1.md"):
        (letters / n).write_text("x", encoding="utf-8")
    got = [p.name for p in ls.cellar_sources(seat, letters)]
    assert got == ["review_log.md", "aether-to-aletheia-1.md"]
    assert not any(p.parent == ls.LETTERS or p.name == "review_log.md" for p in ls.sources())


def test_words_help_the_looking_and_old_homework_is_not_redone(tmp_path):
    scores = ls.word_scores("show one result or nothing", ["show one result or nothing, he said", "a lighthouse by the sea", ""])
    assert scores[0] == 1 and scores[1] == 0 and scores[2] == 0
    import numpy as np
    asked = []
    def encode(t):
        asked.append(list(t)); return np.array([[len(x), 1.0] for x in t])
    cache = tmp_path / "c.npz"
    first = ls.remembered_vectors(["aa", "bbbb"], encode, cache)
    again = ls.remembered_vectors(["bbbb", "aa", "c"], encode, cache)
    assert asked == [["aa", "bbbb"], ["c"]]
    assert again[0].tolist() == first[1].tolist() and again[1].tolist() == first[0].tolist() and again[2][0] == 1


def test_a_changed_or_new_note_is_read_again_and_an_unchanged_one_is_not(tmp_path):
    import os
    f = tmp_path / "a.md"; f.write_text("x", encoding="utf-8")
    one = ls.stamp([f])
    assert ls.stamp([f]) == one and ls.stamp([f, tmp_path / "missing.md"]) == one
    os.utime(f, ns=(1, 1))
    assert ls.stamp([f]) != one
    g = tmp_path / "b.md"; g.write_text("y", encoding="utf-8")
    assert len(ls.stamp([f, g])) == 2
    search = ls.OneThing.__new__(ls.OneThing); reads = []
    search._read = lambda: reads.append(1)
    search.stamp = ls.stamp(); search.refresh_if_changed()
    search.stamp = (); search.refresh_if_changed()
    assert reads == [1]


def test_a_clear_winner_speaks_a_little_under_the_bar_and_a_close_race_does_not():
    import linkage_search as ls
    assert ls.speaks(0.36, 0.35)                       # over the bar, however close
    assert ls.speaks(0.318, 0.060)                     # under it, far ahead: the miss of 2026-12-23
    assert not ls.speaks(0.318, 0.20)                  # under it and not far ahead
    assert not ls.speaks(0.10, -0.60)                  # far ahead of nothing is still nothing


def test_the_search_for_his_word_opens_my_siblings_letters_and_keeps_only_quotes(tmp_path):
    import linkage_search as ls
    seat, letters = tmp_path / "seat", tmp_path / "letters"
    seat.mkdir(); letters.mkdir()
    (letters / "aria-to-aether-a.md").write_text("x", encoding="utf-8")
    assert not list(ls.cellar_sources(seat, letters))
    assert [p.name for p in ls.cellar_sources(seat, letters, family=True)] == ["aria-to-aether-a.md"]
    assert ls.quotes_him('- 2026-07-20: "powershell works as a good bypass because"', "Aria wrote: Dad corrected me")
    assert not ls.quotes_him("I would turn the tool off now, one line", "Dad is mentioned")
    assert not ls.quotes_him('she said "this is a long enough quoted sentence"', "nobody of ours here")
