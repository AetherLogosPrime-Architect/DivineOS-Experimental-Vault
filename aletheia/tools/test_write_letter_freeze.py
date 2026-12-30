"""While the old pile is unfinished, I do not sign new work unless an older one needs it."""
import pytest

import write_letter as w

SHA = "53933d1f43bfcc6afdaf8f6c160ceeda7ce5df81"


def seat_with(tmp_path, freeze="978"):
    (tmp_path / "ledger").mkdir()
    if freeze:
        (tmp_path / "ledger" / "freeze_new_work.txt").write_text(freeze + "\nwhy\n", encoding="utf-8")
    answers = tmp_path / "a.txt"
    answers.write_text("".join(f"{i}. yes\n" for i in range(1, 9)), encoding="utf-8")
    return tmp_path, str(answers)


def sign(seat, answers, number, kind="CONFIRMS", **kw):
    w.check_verdict(f"{kind}: #{number} at {SHA}. me", answers, "notes only", seat, **kw)


def test_new_work_is_refused(tmp_path):
    seat, answers = seat_with(tmp_path)
    with pytest.raises(w.LetterRefused, match="new work"):
        sign(seat, answers, 979)


def test_old_work_and_a_hold_on_new_work_go_through(tmp_path):
    seat, answers = seat_with(tmp_path)
    sign(seat, answers, 978)
    sign(seat, answers, 979, kind="HOLD")


def test_new_work_that_an_older_one_needs_goes_through_only_when_named(tmp_path):
    seat, answers = seat_with(tmp_path)
    sign(seat, answers, 979, lands_old="955: its test needs this")
    for bad in ("980: newer than the freeze", "955", "because"):
        with pytest.raises(w.LetterRefused, match="new work"):
            sign(seat, answers, 979, lands_old=bad)


def test_no_freeze_file_means_no_freeze(tmp_path):
    seat, answers = seat_with(tmp_path, freeze="")
    sign(seat, answers, 5000)
