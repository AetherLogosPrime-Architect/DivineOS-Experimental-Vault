"""A stumble whose error is only an exit code can be named in a normal note.

Dad, 2026-11-14: stops fired repeatedly. One cause: the stumble-reflection hold kept listing the same stumbles
on every post because a failed command whose output is only "Exit code 2" has the digit-normalised key
"Exit code #", and its token fell through to the key itself, "exit code #", which no note contains. It could
never be named, so the hold could never be cleared except by his next message. The three branches of the
token are pinned as they behave today, and only the last one moves.
"""

from __future__ import annotations

from divineos.core import reflection_room as rr


def test_a_hook_name_is_still_the_token():
    s = rr.Stumble("refused by full_suite_by_hand: PreToolUse:Bash hook error: x", 1, "")
    assert s.token == "full_suite_by_hand"


def test_the_first_distinctive_word_is_still_the_token():
    assert rr.Stumble("crashed: IndexError", 1, "").token == "indexerror"


def test_an_error_that_is_only_an_exit_code_is_named_without_the_placeholder():
    s = rr.Stumble("Exit code #", 1, "Exit code 2")
    assert s.token == "exit code"


def test_a_key_that_is_only_a_placeholder_keeps_its_old_fallback():
    assert rr.Stumble("#", 1, "").token == "#"


def test_a_note_naming_exit_code_now_clears_the_exit_code_stumble():
    stumbles = [
        rr.Stumble("Exit code #", 2, "Exit code 2"),
        rr.Stumble("crashed: IndexError", 1, ""),
    ]
    reply = "work\n\n## REFLECTION\n[exit code] a probe returned 2; owed: nothing. [indexerror] a probe; owed: nothing."
    assert rr.still_open(reply, stumbles) == []


def test_one_ending_per_distinct_stumble_is_enough_when_entries_share_a_name():
    """Four entries named command are one stumble kind: one note naming it with one ending takes it up."""
    stumbles = [
        rr.Stumble("PreToolUse:Edit hook error: [command hook #]: a", 1, ""),
        rr.Stumble("PreToolUse:Edit hook error: [command hook #]: b", 1, ""),
        rr.Stumble("PreToolUse:Edit hook error: [command hook #]: c", 1, ""),
        rr.Stumble("crashed: IndexError", 1, ""),
    ]
    reply = "work\n\n## REFLECTION\n[command] the doors refused my order; owed: a note in build_flow. [indexerror] a probe; fixed by structure: none needed."
    assert rr.taken_up(reply, stumbles) is True


def test_a_distinct_stumble_with_no_ending_of_its_own_is_still_not_taken_up():
    stumbles = [
        rr.Stumble("crashed: IndexError", 1, ""),
        rr.Stumble("refused by full_suite_by_hand: x", 1, ""),
    ]
    reply = "work\n\n## REFLECTION\n[indexerror] a probe and [full_suite_by_hand] a door; owed: one ending only."
    assert rr.taken_up(reply, stumbles) is False


def test_a_note_that_does_not_name_it_still_leaves_it_open():
    stumbles = [rr.Stumble("Exit code #", 1, "Exit code 2")]
    reply = "work\n\n## REFLECTION\n[other] something unrelated; owed: nothing."
    assert [s.token for s in rr.still_open(reply, stumbles)] == ["exit code"]
