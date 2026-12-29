import sys

import try_it

SHA = "a" * 40


def test_a_crashed_trial_is_written_down_as_crashed(tmp_path):
    f = tmp_path / "t.txt"
    code, _ = try_it.record(f, SHA, [sys.executable, "-c", "raise SystemExit('boom')"])
    text = f.read_text(encoding="utf-8")
    assert code == 1 and "recorded by try_it | exit 1" in text and "boom" in text and SHA[:9] in text


def test_trials_add_up_in_one_file(tmp_path):
    f = tmp_path / "t.txt"
    for n in (1, 2):
        try_it.record(f, SHA, [sys.executable, "-c", f"print('case {n}')"])
    assert f.read_text(encoding="utf-8").count("recorded by try_it | exit 0") == 2


def test_a_command_that_cannot_start_is_written_down(tmp_path):
    f = tmp_path / "t.txt"
    code, _ = try_it.record(f, SHA, ["no-such-program-here"])
    assert code == 127 and "could not run" in f.read_text(encoding="utf-8")


def test_a_red_trial_i_did_not_call_stops_my_yes(tmp_path):
    import write_letter as w
    f = tmp_path / "t.txt"
    try_it.record(f, SHA, [sys.executable, "-c", "raise SystemExit(1)"])
    try_it.record(f, SHA, [sys.executable, "-c", "print('later green')"])
    assert not w.tried_on(f, SHA)  # a later green does not wash it out


def test_a_failure_i_called_beforehand_is_fine(tmp_path):
    import write_letter as w
    f = tmp_path / "t.txt"
    try_it.record(f, SHA, [sys.executable, "-c", "raise SystemExit(1)"], expect_fail=True)
    assert w.tried_on(f, SHA)
