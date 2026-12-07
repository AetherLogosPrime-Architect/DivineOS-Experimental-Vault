"""Every registered check is on the work side or the guard side of the game-mode sorter.

Dad, 2026-12-02: a play side and a work side, so the house does not harass us while we play, with
his-words, deletion, push, merge, outbound-send and family-words checks staying on. The sorter in
play_side.py says a test fails when a registered surface is on neither side; this seat had no such
test and five registered surfaces were unsorted (2026-12-07). This is that test. It sees only what
install() registers on this seat, so a surface registered later by a runtime flag would not be seen.
"""

from divineos.core import hook_surfaces, play_side
from divineos.core.hook_router import registered

EVENTS = ("PreToolUse", "PostToolUse", "UserPromptSubmit", "Stop", "SessionStart")


def test_every_registered_surface_is_sorted_work_or_guard():
    hook_surfaces.install()
    unsorted = [(e, n) for e in EVENTS for n in registered(e) if play_side.side_of(e, n) is None]
    assert not unsorted, (
        "registered but on neither side of the game-mode sorter: "
        + ", ".join(f"{n} ({e})" for e, n in unsorted)
        + ". Add each to WORK or GUARD in src/divineos/core/play_side.py. WORK means quiet while "
        "a game table is live (building-process reports), not unimportant; GUARD means it "
        "stays on (it protects him, an irreversible act or the house). When in doubt, GUARD."
    )


def test_the_five_sorted_on_2026_12_07_are_on_the_sides_they_were_read_for():
    expected = {
        ("PreToolUse", "mid_operation"): "work",
        ("PreToolUse", "windowless_launch"): "guard",
        ("UserPromptSubmit", "answer_at_the_table"): "guard",
        ("Stop", "retrieval_tally"): "work",
        ("Stop", "correction_arrest"): "guard",
    }
    got = {key: play_side.side_of(*key) for key in expected}
    assert got == expected


def test_a_surface_nobody_sorted_is_reported_as_unsorted_and_not_guessed():
    assert play_side.side_of("Stop", "a_planted_surface_nobody_sorted") is None
