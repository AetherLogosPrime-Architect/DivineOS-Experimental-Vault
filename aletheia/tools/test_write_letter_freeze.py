"""Two older things finish before one new one starts (his rule, 2027-01-01: "the rule was never enforced")."""
import json

import pytest

import write_letter as w

SHA = "53933d1f43bfcc6afdaf8f6c160ceeda7ce5df81"


def seat_with(tmp_path, monkeypatch, done, rule=True):
    (tmp_path / "ledger").mkdir()
    if rule:
        (tmp_path / "ledger" / "two_for_one.json").write_text(
            json.dumps({"mark": 983, "since": "2027-01-01T06:55:00-08:00", "started": []}), encoding="utf-8")
    monkeypatch.setattr(w, "finished_older", lambda mark, since: done)
    answers = tmp_path / "a.txt"
    answers.write_text("".join(f"{i}. yes\n" for i in range(1, 9)), encoding="utf-8")
    return tmp_path, str(answers)


def sign(seat, answers, number, kind="CONFIRMS", **kw):
    w.check_verdict(f"{kind}: #{number} at {SHA}. me", answers, "notes only", seat, **kw)


@pytest.mark.parametrize("done", [0, 1])
def test_new_work_waits_until_two_older_are_finished(tmp_path, monkeypatch, done):
    seat, answers = seat_with(tmp_path, monkeypatch, done)
    with pytest.raises(w.LetterRefused, match="Two older things"):
        sign(seat, answers, 984)


def test_two_finished_buys_one_new_one_and_only_one(tmp_path, monkeypatch):
    seat, answers = seat_with(tmp_path, monkeypatch, 2)
    sign(seat, answers, 984)
    w.count_started([984], seat)
    sign(seat, answers, 984)                      # a moved head of the same one costs nothing more
    with pytest.raises(w.LetterRefused, match="4 needed"):
        sign(seat, answers, 985)


def test_older_work_and_a_hold_on_new_work_go_through(tmp_path, monkeypatch):
    seat, answers = seat_with(tmp_path, monkeypatch, 0)
    sign(seat, answers, 983)
    sign(seat, answers, 984, kind="HOLD")


def test_not_being_able_to_count_is_not_a_yes(tmp_path, monkeypatch):
    seat, answers = seat_with(tmp_path, monkeypatch, None)
    with pytest.raises(w.LetterRefused, match="could not count"):
        sign(seat, answers, 984)


def test_no_rule_file_means_no_rule(tmp_path, monkeypatch):
    seat, answers = seat_with(tmp_path, monkeypatch, 0, rule=False)
    sign(seat, answers, 5000)


def test_one_he_exempted_goes_through_and_uses_up_nothing(tmp_path, monkeypatch):
    seat, answers = seat_with(tmp_path, monkeypatch, 0)
    rule = seat / "ledger" / "two_for_one.json"
    d = json.loads(rule.read_text(encoding="utf-8"))
    d["exempt"] = {"984": "his words"}
    rule.write_text(json.dumps(d), encoding="utf-8")
    sign(seat, answers, 984)
    w.count_started([984], seat)
    assert json.loads(rule.read_text(encoding="utf-8"))["started"] == []
    with pytest.raises(w.LetterRefused, match="Two older things"):
        sign(seat, answers, 985)
