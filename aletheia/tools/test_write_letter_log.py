import write_letter as w


def _seat(tmp_path):
    (tmp_path / "ledger").mkdir()
    (tmp_path / "ledger" / "review_log.md").write_text("# log\n", encoding="utf-8")
    (tmp_path / "out").mkdir()
    return tmp_path


def test_a_signed_line_in_a_sent_letter_reaches_the_log(tmp_path):
    seat = _seat(tmp_path)
    answers = tmp_path / "a.txt"
    answers.write_text("".join(f"{i}. yes\n" for i in range(1, 9)), encoding="utf-8")
    line = "CONFIRMS: #7 at " + "a" * 40 + ". x"
    w.write_letter("aether", "seven", "Hi\n\n" + line + "\n", seat / "out", seat=seat, answers=str(answers), no_receipt="test")
    assert line in (seat / "ledger" / "review_log.md").read_text(encoding="utf-8")


def test_a_letter_with_no_signature_leaves_the_log_alone(tmp_path):
    seat = _seat(tmp_path)
    w.write_letter("aether", "chat", "I CONFIRMS nothing here", seat / "out", seat=seat)
    assert (seat / "ledger" / "review_log.md").read_text(encoding="utf-8") == "# log\n"
