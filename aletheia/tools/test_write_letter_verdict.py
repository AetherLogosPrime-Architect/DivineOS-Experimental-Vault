"""A signed line brings the card: eight answers first, and a CONFIRMS needs a receipt for that head."""
import pathlib

import write_letter as wl

SHA = "a" * 40


def seat(tmp, receipt=False):
    s = tmp / "seat"; (s / "notes").mkdir(parents=True); (s / "ledger" / "receipts").mkdir(parents=True)
    (s / "notes" / "01_before_every_verdict.md").write_text("intro\n1. DOES IT WORK\n2. DOES IT FORGET\nnot a question\n", encoding="utf-8")
    if receipt:
        (s / "ledger" / "receipts" / f"PR-7-{SHA[:9]}.md").write_text("r", encoding="utf-8")
    return s


def answers(tmp, n=8):
    f = tmp / "a.txt"; f.write_text("".join(f"{i}. yes, checked\n" for i in range(1, n + 1)), encoding="utf-8")
    return str(f)


def send(tmp, body, **kw):
    box = tmp / "letters"; box.mkdir(exist_ok=True)
    return wl.write_letter("aether", f"t{len(list(box.iterdir()))}", body, box, **kw)


def refused(tmp, body, **kw):
    try:
        send(tmp, body, **kw)
    except wl.LetterRefused as exc:
        return str(exc)
    raise AssertionError("it was written")


def test_an_ordinary_letter_is_untouched_even_when_it_talks_about_confirming(tmp_path):
    assert send(tmp_path, "I will say CONFIRMS: #7 at " + SHA + " once I have looked.\n> CONFIRMS: #7 at " + SHA, seat=seat(tmp_path))


def test_a_signed_line_without_eight_answers_is_refused_and_shows_the_card(tmp_path):
    s = seat(tmp_path, receipt=True)
    for line in (f"CONFIRMS: #7 at {SHA}.", f"HOLD: #7 at {SHA[:9]}", f"`CONFIRMS: #7 at {SHA}`"):
        why = refused(tmp_path, line, seat=s)
        assert "card comes first" in why and "1. DOES IT WORK" in why and "not a question" not in why
    assert "card comes first" in refused(tmp_path, f"CONFIRMS: #7 at {SHA}", seat=s, answers=answers(tmp_path, 7))


def test_a_confirm_needs_a_receipt_or_a_reason_and_a_hold_does_not(tmp_path):
    s = seat(tmp_path)
    assert "no receipt" in refused(tmp_path, f"CONFIRMS: #7 at {SHA}", seat=s, answers=answers(tmp_path))
    assert send(tmp_path, f"CONFIRMS: #7 at {SHA}", seat=s, answers=answers(tmp_path), no_receipt="notes only")
    assert send(tmp_path, f"HOLD: #7 at {SHA}", seat=s, answers=answers(tmp_path))
    trial = tmp_path / "trial.txt"
    trial.write_text(f"my own cases at {SHA[:9]}\nrecorded by try_it | exit 0\n", encoding="utf-8")
    walk = tmp_path / "walk.md"
    walk.write_text(f"# Walk {SHA[:9]}\n\n## A\n-> none: a test stand-in\n", encoding="utf-8")
    assert send(tmp_path, f"CONFIRMS: #7 at {SHA}", seat=seat(tmp_path / "two", receipt=True), answers=answers(tmp_path), tried=str(trial), walked=str(walk))


def test_a_letter_that_signs_nothing_shows_me_his_words_once_and_then_goes(tmp_path, capsys):
    shown = tmp_path / "shown.txt"
    asked = []
    search = lambda q: asked.append(q) or "0.7  an old ruling"
    assert not wl.his_word_first("shut the door", "do it", shown, search)
    assert "an old ruling" in capsys.readouterr().err and asked == ["shut the door"]
    assert wl.his_word_first("shut the door", "do it", shown, search) and len(asked) == 1      # the same letter goes
    assert not wl.his_word_first("shut the door", "do it differently", shown, search)          # a changed one is looked up again


def test_a_search_that_breaks_says_so_and_does_not_stop_letters_for_good(tmp_path, capsys):
    def broken(q):
        raise OSError("no models")
    assert not wl.his_word_first("t", "b", tmp_path / "s.txt", broken)
    assert "search failed" in capsys.readouterr().err
    assert wl.his_word_first("t", "b", tmp_path / "s.txt", broken)


def test_a_hold_the_house_cannot_see_is_refused_and_a_plain_one_is_not():
    import pytest
    for bad in ("**HOLD: #700 at abc123def.**", "## HOLD: #700 at abc123def", "> **WITHDRAWN: #700 at abc123def**", "- __HOLD: #7 at abc123def__"):
        with pytest.raises(wl.LetterRefused):
            wl.check_stops_are_readable("Aether,\n\n" + bad + "\n")
    for good in ("HOLD: #700 at abc123def.", "> HOLD: #700 at abc123def.", "- WITHDRAWN: #700 at abc123def", "**Holding pattern** for now"):
        wl.check_stops_are_readable(good)
