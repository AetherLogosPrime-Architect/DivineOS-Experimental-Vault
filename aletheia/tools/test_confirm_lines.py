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
