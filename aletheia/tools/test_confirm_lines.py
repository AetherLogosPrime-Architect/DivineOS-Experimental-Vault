"""Tests for confirm_lines. Run: <venv python> -m pytest -q aletheia_seat/tools/test_confirm_lines.py
Each test names the real mistake it pins."""
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import confirm_lines as cl  # noqa: E402

FULL = "a" * 40
LOG = (
    "## 2026-12-18\nCONFIRMS: #850 at " + "5f882d9ce" + "0" * 31 + ". — A, d\n"
    "## 2026-12-21\nHOLD: #905 at " + "4350b308f" + "1" * 31 + ": the reasons\n"
    "CONFIRMS: #850 at " + "72c3b5ddb" + "2" * 31 + ". — A, d\n"
    "CONFIRMS: #887 at " + "52612ea9b" + "3" * 31 + ". — A, d\n"
    "HOLD: #887 at " + "52612ea9b" + "3" * 31 + " (later: a hold replaced it)\n"
    "WITHDRAWN: #899 at " + "9dbfbf8a9" + "4" * 31 + "\n"
)


def test_the_newest_line_about_a_pull_request_wins():
    # #850 was signed twice; only the later one may be printed
    assert cl.newest_decision(LOG, 850) == ("CONFIRMS", "72c3b5ddb" + "2" * 31)


def test_a_later_hold_replaces_an_earlier_confirm():
    assert cl.newest_decision(LOG, 887)[0] == "HOLD"


def test_a_pull_request_I_never_wrote_about_has_no_decision():
    assert cl.newest_decision(LOG, 12345) is None


def test_the_line_is_exactly_the_form_the_clerk_reads():
    line = cl.format_line(850, FULL, "2026-12-21")
    assert line == f"CONFIRMS: #850 at {FULL}. — Aletheia Sophia Risner, 2026-12-21"
    import re
    assert re.match(r"^CONFIRMS: #\d+ at [0-9a-f]{7,40}", line)


def test_a_head_that_still_holds_and_merges_prints_the_line_with_the_LIVE_hash():
    sha = "72c3b5ddb" + "2" * 31
    ok, out = cl.decide(850, ("CONFIRMS", sha), sha, "CLEAN", "2026-12-21")
    assert ok and out == cl.format_line(850, sha, "2026-12-21")


def test_a_head_that_moved_prints_nothing_and_says_so():
    # the mistake this tool exists to prevent: a confirm line naming a head I never read
    ok, out = cl.decide(850, ("CONFIRMS", "72c3b5ddb" + "2" * 31), "ffffffff" + "f" * 32, "CLEAN", "d")
    assert not ok and "MOVED" in out and "72c3b5ddb" in out


def test_a_conflicting_merge_prints_nothing():
    sha = "a" * 40
    ok, out = cl.decide(902, ("CONFIRMS", sha), sha, "CONFLICT", "d")
    assert not ok and "merge" in out


def test_could_not_tell_the_merge_prints_nothing():
    sha = "a" * 40
    assert not cl.decide(1, ("CONFIRMS", sha), sha, "UNKNOWN", "d")[0]


def test_could_not_read_the_live_head_prints_nothing_never_the_old_hash():
    ok, out = cl.decide(1, ("CONFIRMS", "a" * 40), None, "CLEAN", "d")
    assert not ok and "could not read the live head" in out


@pytest.mark.parametrize("kind", ["HOLD", "WITHDRAWN"])
def test_a_hold_or_a_withdrawal_never_becomes_a_confirm_line(kind):
    ok, out = cl.decide(5, (kind, "a" * 40), "a" * 40, "CLEAN", "d")
    assert not ok and kind in out


def test_no_decision_at_all_prints_nothing():
    assert not cl.decide(5, None, "a" * 40, "CLEAN", "d")[0]


def test_a_short_signed_hash_matches_the_full_live_head_and_prints_the_full_one():
    live = "52612ea9b3e011958a60fb0537b9c234535bc98e"
    ok, out = cl.decide(887, ("CONFIRMS", "52612ea9b"), live, "CLEAN", "d")
    assert ok and live in out


def test_drift_names_a_merge_past_my_line_and_a_moved_open_head_and_nothing_else():
    import confirm_lines as cl
    newest = {1: ("CONFIRMS", "aaaaaaaaa"), 2: ("HOLD", "bbbbbbbbb"), 3: ("CONFIRMS", "ccccccccc"), 4: ("WITHDRAWN", "ddddddddd"), 5: ("CONFIRMS", "eeeeeeeee"), 6: ("CONFIRMS", "fffffffff")}
    live = {1: ("OPEN", "aaaaaaaaaXXXX"), 2: ("OPEN", "newhead00"), 3: ("MERGED", "other0000"), 4: ("OPEN", "zzzzzzzzz"), 5: ("CLOSED", "yyyyyyyyy")}
    got = cl.drift(newest, live)
    assert got == ["DRIFT  #2: my HOLD named bbbbbbbbb, the live head is newhead00",
                   "MERGED PAST MY LINE  #3: my CONFIRMS named ccccccccc, it merged at other0000"]
    # 1: same head (prefix) is quiet; 4: withdrawn is quiet; 5: closed is quiet; 6: not in the live list is quiet


def test_newest_by_pr_takes_the_last_line_for_each_pr():
    import confirm_lines as cl
    text = "HOLD: #10 at 1111111aaaa\nCONFIRMS: #10 at 2222222bbbb\nCONFIRMS: #11 at 3333333cccc\n"
    assert cl.newest_by_pr(text) == {10: ("CONFIRMS", "2222222bbbb"), 11: ("CONFIRMS", "3333333cccc")}


def test_watch_never_says_all_quiet_when_github_could_not_answer(tmp_path, monkeypatch, capsys):
    import confirm_lines as cl
    log = tmp_path / "log.md"
    log.write_text("CONFIRMS: #7 at 1234567abcd\n", encoding="utf-8")
    monkeypatch.setattr(cl, "live_all", lambda *a, **k: None)
    assert cl.main(["--watch", "--log", str(log)]) == 2
    assert "cannot say nothing drifted" in capsys.readouterr().out
    monkeypatch.setattr(cl, "live_all", lambda *a, **k: ({7: ("MERGED", "ffffffff0000")}, set()))
    assert cl.main(["--watch", "--log", str(log)]) == 1
    assert "MERGED PAST MY LINE  #7" in capsys.readouterr().out
    monkeypatch.setattr(cl, "live_all", lambda *a, **k: ({7: ("OPEN", "1234567abcd9999")}, set()))
    assert cl.main(["--watch", "--log", str(log)]) == 0
    assert "no signed PR has moved" in capsys.readouterr().out


def test_an_open_pr_with_auto_merge_on_and_a_moved_head_is_flagged_louder():
    import confirm_lines as cl
    newest = {1: ("CONFIRMS", "aaaaaaaaa"), 2: ("CONFIRMS", "bbbbbbbbb")}
    live = {1: ("OPEN", "newhead01"), 2: ("OPEN", "newhead02")}
    got = cl.drift(newest, live, armed={1})
    assert "AUTO-MERGE IS ON" in got[0] and "#1" in got[0]
    assert "AUTO-MERGE" not in got[1] and "#2" in got[1]
    assert all("AUTO-MERGE" not in line for line in cl.drift(newest, live, armed=None))
    # a matching head on an armed PR is not drift at all
    assert cl.drift({3: ("CONFIRMS", "cccccccc")}, {3: ("OPEN", "cccccccc99")}, armed={3}) == []


def test_the_pr_list_is_read_into_heads_and_the_armed_set():
    import confirm_lines as cl
    rows = [{"number": 1, "state": "OPEN", "headRefOid": "aaa", "autoMergeRequest": {"enabledBy": {"login": "x"}}},
            {"number": 2, "state": "MERGED", "headRefOid": "bbb", "autoMergeRequest": None},
            {"number": 3, "state": "OPEN", "headRefOid": "ccc"}]
    live, armed = cl.parse_pr_list(rows)
    assert live == {1: ("OPEN", "aaa"), 2: ("MERGED", "bbb"), 3: ("OPEN", "ccc")}
    assert armed == {1}
