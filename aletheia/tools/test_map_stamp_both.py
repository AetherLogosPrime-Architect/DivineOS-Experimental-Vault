"""The running-in-both word says only what was seen."""
import map_stamp as m

A = {"aether": True, "aria": True}


def test_both_word():
    ok = {"aether": "yes", "aria": "yes"}
    assert m.both_word("hook", {"aether": True, "aria": False}, ok, A) == "only in aether"
    assert m.both_word("hook", {}, ok, A) == "in neither room"
    assert m.both_word("hook", A, {"aether": "yes", "aria": "NO: x"}, A) == "in both, does not start in aria"
    assert m.both_word("module", A, ok, A) == "in both, starts in both"
    assert m.both_word("hook", A, ok, A) == "seen running in both"
    assert m.both_word("command", A, ok, {"aria": True}) == "in both, seen running only in aria"
    assert m.both_word("command", A, ok, {}) == "in both, never seen running"


def test_the_page_letter_never_says_which_room():
    assert [m.rooms_code(w) for w in ("seen running in both", "in both, starts in both", "in both, never seen running",
                                      "in both, seen running only in aria", "only in aether", "in neither room",
                                      "in both, does not start in aria", "")] == ["B", "S", "H", "H", "X", "X", "H", "?"]


def test_timing_rows_are_given_to_the_right_seat(tmp_path):
    for folder, sid in (("C--DIVINE-OS-DivineOS-Experimental", "s1"), ("C--DIVINE-OS-DivineOS-Experimental-Aria-new", "s2")):
        (tmp_path / folder).mkdir()
        (tmp_path / folder / f"{sid}.jsonl").write_text("")
    timing = tmp_path / "t.jsonl"
    timing.write_text('{"hook":"a.sh","phase":"start","session":"s1","ts_ms":1798159108852}\n'
                      '{"hook":"a.sh","phase":"start","session":"s2","ts_ms":1798159108852}\n'
                      '{"hook":"a.sh","phase":"start","session":"who","ts_ms":1798159108852}\nnot json\n')
    assert sorted(seat for _, seat, _ in m.timed_hooks(timing, tmp_path)) == ["aether", "aria"]


def test_a_quiet_door_says_why():
    sq = {"moved": ["a.sh"], "no_note": ["b.sh"]}
    assert [m.quiet_code(n, c, sq) for n, c in (("a.sh", "H"), ("b.sh", "H"), ("c.sh", "H"), ("a.sh", "B"))] == ["G", "Q", "H", "B"]


def test_a_module_that_was_only_not_shown_says_why():
    bites = {"a.py": {"verdict": "NO TEST IMPORTS IT"}, "b.py": {"verdict": "BLIND: x"}}
    assert [m.plain_code(n, "module", c, {"u.py"}, bites) for n, c in (("a.py", "n"), ("b.py", "n"), ("u.py", "t"), ("a.py", "t"))] == ["x", "y", "d", "t"]


def test_a_tried_command_is_not_called_working():
    t = {"a": "answered", "b": "crashed", "c": "timed out"}
    assert [m.tried_code(n, "command", "n", t) for n in "abcd"] == ["k", "f", "n", "n"]
    assert m.tried_code("a", "command", "u", t) == "u"


def test_the_last_vague_ones():
    bites, probed = {"a.py": {"verdict": "nothing to remove"}}, {"h.sh": {"verdict": "did not act"}, "e.sh": {"too_eager": True}}
    assert m.rest_code("a.py", "module", "n", bites, probed) == "z"
    assert [m.rest_code(n, "hook", "n", bites, probed) for n in ("h.sh", "e.sh", "x.sh")] == ["q", "e", "n"]
    assert m.rest_code("h.sh", "hook", "w", bites, probed) == "w"
