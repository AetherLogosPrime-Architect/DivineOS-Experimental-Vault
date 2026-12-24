"""A yes over my own earlier stop is refused until I say what changed."""
import pytest

import write_letter as w

SHA = "53933d1f43bfcc6afdaf8f6c160ceeda7ce5df81"


def seat_with(tmp_path, line):
    (tmp_path / "ledger").mkdir()
    (tmp_path / "ledger" / "review_log.md").write_text(line + "\n", encoding="utf-8")
    answers = tmp_path / "a.txt"
    answers.write_text("".join(f"{i}. yes\n" for i in range(1, 9)), encoding="utf-8")
    return tmp_path, str(answers)


@pytest.mark.parametrize("old", [f"HOLD #892@{SHA}: two open drafts", f"WITHDRAWN: #892 at {SHA}."])
def test_refused_then_allowed_with_a_reason(tmp_path, old):
    seat, answers = seat_with(tmp_path, old)
    body = f"CONFIRMS: #892 at {SHA}. me"
    with pytest.raises(w.LetterRefused, match="same head"):
        w.check_verdict(body, answers, "notes only", seat)
    w.check_verdict(body, answers, "notes only", seat, was_held="both drafts built")


def test_a_stop_on_another_head_or_number_does_not_count(tmp_path):
    seat, answers = seat_with(tmp_path, f"HOLD: #89 at {SHA}\nHOLD: #892 at {'0' * 40}")
    w.check_verdict(f"CONFIRMS: #892 at {SHA}. me", answers, "notes only", seat)
