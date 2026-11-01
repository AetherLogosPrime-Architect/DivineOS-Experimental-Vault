"""The arrival message names both maps, and the hook that prints it is the one that runs on every start.

Dad, 2026-11-01: the maps lifted a weight off his chest; I forgot they existed three times. Controls: the
pointer says both are snapshots (it must not claim they are live), and the hook calls the pointer.
"""

from pathlib import Path

from divineos.core.map_pointer import CHANGE_MAP, SYSTEM_MAP, pointer

HOOK = (
    Path(__file__).resolve().parents[1] / ".claude" / "hooks" / "goal-boundary-at-session-start.sh"
)


def test_the_pointer_names_both_maps_with_their_links():
    text = pointer()
    assert CHANGE_MAP in text and SYSTEM_MAP in text
    assert "Change Map" in text and "System Map" in text


def test_the_pointer_says_what_each_answers():
    text = pointer()
    assert "PR number" in text
    assert "not hooked up" in text


def test_the_pointer_does_not_claim_the_maps_are_live():
    text = pointer()
    assert "snapshots" in text and "do not update themselves" in text


def test_the_session_start_hook_prints_the_pointer():
    assert "map_pointer" in HOOK.read_text(encoding="utf-8")
