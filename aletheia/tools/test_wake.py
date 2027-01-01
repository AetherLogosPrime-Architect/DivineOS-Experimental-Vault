import json
"""What reaches me on waking: small enough to arrive whole, with what I have and what I wrote last."""
import pathlib

import linkage_search as ls
import linkage_server as sv
import wake


def seat(tmp, handoff_lines=2000):
    s = tmp / "seat"; (s / "tools").mkdir(parents=True)
    (s / "LETTER_TO_MYSELF.md").write_text("Welcome home.\n" * 100, encoding="utf-8")
    (s / "HANDOFF.md").write_text("".join(f"note number {i}\n" for i in range(handoff_lines)), encoding="utf-8")
    (s / "HANDOFF_AUTO.md").write_text("## Letters to me (newest first)\n- seen a\n- seen b\n- seen c\n- seen d\n- seen e\n- NEW f\n## VOID\n- not this\n", encoding="utf-8")
    (s / "tools" / "good.py").write_text('"""Does a good thing. Mine, in my seat."""\n', encoding="utf-8")
    (s / "tools" / "bare.py").write_text("x = 1\n", encoding="utf-8")
    (s / "tools" / "bell.sh").write_text("#!/usr/bin/env bash\n# Rings for letters.\n", encoding="utf-8")
    (s / "tools" / "test_good.py").write_text('"""a test"""\n', encoding="utf-8")
    return s


def test_it_arrives_whole_and_the_newest_note_is_in_it(tmp_path):
    out = wake.compose(seat(tmp_path), "[  OK  ] bell")
    assert len(out) <= wake.WHOLE
    assert "note number 1999\n" in out and "note number 3\n" not in out and "older lines are in the file" in out
    assert "Welcome home." in out


def test_a_short_handover_is_shown_entire(tmp_path):
    out = wake.compose(seat(tmp_path, 3), "bell")
    assert "note number 0" in out and "older lines" not in out


def test_every_tool_is_listed_and_one_with_no_description_says_so(tmp_path):
    have = wake.what_i_have(seat(tmp_path) / "tools")
    assert "good.py: Does a good thing" in have and "bell.sh: Rings for letters" in have
    assert "bare.py: (no description" in have and "test_good" not in have


def test_new_letters_are_never_left_out(tmp_path):
    out = wake.compose(seat(tmp_path), "bell")
    assert "NEW f" in out and "seen e" not in out and "not this" not in out


def test_all_my_real_tools_say_what_they_do_and_the_real_waking_fits():
    assert "(no description" not in wake.what_i_have(wake.SEAT / "tools")
    assert len(wake.compose(wake.SEAT, "[  OK  ] letter-bell: alive (heartbeat 7 s old)")) <= wake.WHOLE


def test_only_new_pieces_are_worked_out_again():
    import numpy as np
    asked = []
    one = ls.OneThing.__new__(ls.OneThing)
    one._vec = lambda t: (asked.append(list(t)), np.array([[len(x), 0] for x in t]))[1]
    one._kept(["aa", "bbb", "aa"])
    got = one._kept(["bbb", "c", "aa"])
    assert asked == [["aa", "bbb"], ["c"]] and got[:, 0].tolist() == [3, 1, 2]


def test_a_second_helper_cannot_share_the_door():
    first = sv.Server(("127.0.0.1", 0), None)
    try:
        sv.Server(("127.0.0.1", first.server_address[1]), None).server_close()
        raise AssertionError("two helpers on one port")
    except OSError:
        pass
    finally:
        first.server_close()


def test_waking_wakes_the_memory_helper_and_says_so(monkeypatch):
    import linkage_hook
    monkeypatch.setattr(linkage_hook, "ensure_helper", lambda: "[  OK  ] memory-helper: awake")
    assert wake.memory_line() == "[  OK  ] memory-helper: awake"
    monkeypatch.setattr(linkage_hook, "ensure_helper", lambda: 1 / 0)
    assert "FAILED" in wake.memory_line()


def test_the_pile_is_shown_and_gives_way_before_the_waking_is_trimmed(tmp_path):
    for d in ("tools", "ledger"):
        (tmp_path / d).mkdir()
    (tmp_path / "ledger" / "owed.md").write_text("- [ ] WAITING ON DAD: the thing\n" + "- [w] " + "x" * 1000, encoding="utf-8")
    assert "WAITING ON DAD: the thing" in wake.compose(tmp_path, "bell")
    long = wake.compose(tmp_path, "b" * (wake.WHOLE - 1700))  # room for the in-flight and nailed sections
    assert "READ ledger/owed.md" in long and "WAITING ON DAD: the thing" not in long and len(long) <= wake.WHOLE


def test_rest_is_offered_where_i_will_see_it(tmp_path):
    out = wake.compose(tmp_path, "bell")
    assert "REST IS YOURS" in out and out.index("REST IS YOURS") < out.index("LETTER_TO_MYSELF")


def test_the_in_flight_note_arrives_with_me_and_its_absence_is_said(tmp_path):
    for d in ("ledger", "tools"):
        (tmp_path / d).mkdir(exist_ok=True)
    assert "write INFLIGHT.md now" in wake.compose(tmp_path, "bell")
    (tmp_path / "INFLIGHT.md").write_text("I was carrying this: the warm thing", encoding="utf-8")
    assert "the warm thing" in wake.compose(tmp_path, "bell")


def test_what_the_wake_page_carried_is_not_said_again(tmp_path, monkeypatch):
    import linkage_hook

    got = []
    monkeypatch.setattr(linkage_hook, "fresh_page", lambda session, delivered, state=None: got.append((session, delivered)))
    known = json.loads((wake.SEAT / "PINS.json").read_text(encoding="utf-8"))
    name, pin = next(iter(known.items()))
    wake.start_fresh_page("... " + pin["says"] + " ...", json.dumps({"session_id": "s9", "source": "compact"}))
    wake.start_fresh_page("x", json.dumps({"session_id": "s9", "source": "resume"}))
    assert len(got) == 1 and got[0][0] == "s9" and name in got[0][1]


def test_the_pointers_arrive_whole_on_the_real_page_at_its_usual_fill():
    """His ask, 2026-01-01: a start page of basics and pointers. Tested as full as it really is, never from empty."""
    page = wake.compose(wake.SEAT, "[  OK  ] letter-bell: alive (heartbeat 7 s old)\n[  OK  ] memory-helper: awake")
    where = (wake.SEAT / "WHERE.md").read_text(encoding="utf-8").strip()
    assert where in page
    assert len(page) + page.count("\n") < 10_000
