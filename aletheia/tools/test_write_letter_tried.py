import sys

import try_it
"""A yes for code needs a written trial of that head."""
import pytest

import write_letter as w

SHA = "cd954d9a3bc5d2815975bda2e27e295bd769f27a"


def test_refused_without_a_trial_and_allowed_with_one(tmp_path):
    (tmp_path / "ledger" / "receipts").mkdir(parents=True)
    (tmp_path / "ledger" / "receipts" / f"PR-945-{SHA[:9]}.md").write_text("r", encoding="utf-8")
    answers = tmp_path / "a.txt"
    answers.write_text("".join(f"{i}. yes\n" for i in range(1, 9)), encoding="utf-8")
    body = f"CONFIRMS: #945 at {SHA}. me"
    with pytest.raises(w.LetterRefused, match="--tried"):
        w.check_verdict(body, str(answers), None, tmp_path)
    other = tmp_path / "t.txt"
    other.write_text("tried some other head", encoding="utf-8")
    with pytest.raises(w.LetterRefused, match="--tried"):
        w.check_verdict(body, str(answers), None, tmp_path, tried=str(other))
    other.write_text(f"at {SHA[:9]}: a delete hidden in a comment -> held", encoding="utf-8")
    with pytest.raises(w.LetterRefused, match="--tried"):  # words alone are not a trial (12-28)
        w.check_verdict(body, str(answers), None, tmp_path, tried=str(other))
    try_it.record(other, SHA, [sys.executable, "-c", "print(1)"])
    with pytest.raises(w.LetterRefused, match="--walked"):
        w.check_verdict(body, str(answers), None, tmp_path, tried=str(other))
    walk = tmp_path / "walk.md"
    walk.write_text(f"# Walk {SHA[:9]}\n\n## A\n-> none: a test stand-in\n", encoding="utf-8")
    w.check_verdict(body, str(answers), None, tmp_path, tried=str(other), walked=str(walk))
