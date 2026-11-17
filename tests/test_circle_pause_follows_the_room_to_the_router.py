"""The pause that stops the room being unplugged in one call follows the room to its new home (the fold, 2026-11-17).

The room is wired through the Stop router now (`register("Stop", "dads_room", ...)` in hook_surfaces.py), and its
judgement lives in core/room_hold.py. A pause that watched only the old hook file and its settings entry would guard an
empty file while the real wire could be cut in another place. So an edit that takes the registration out of
hook_surfaces.py, or any edit that guts room_hold.py, is held the same way an edit to the old script is: the first call
held, the next call through. An ordinary edit elsewhere in hook_surfaces.py, or to room_hold's neighbours, is not.
"""

from __future__ import annotations

import pytest

from divineos.core.circle_removal_pause import pause_for

REGISTER = '    if "dads_room" not in registered("Stop"):\n        register("Stop", "dads_room", dads_room_surface)\n'


@pytest.fixture()
def marker(tmp_path):
    return tmp_path / "circle_pause_shown.json"


def test_taking_the_registration_out_of_the_router_is_held(marker):
    tool_input = {
        "file_path": "src/divineos/core/hook_surfaces.py",
        "old_string": REGISTER,
        "new_string": "",
    }
    text = pause_for("Edit", tool_input, marker)
    assert text is not None and "fight" in text.lower()
    assert (
        pause_for("Edit", tool_input, marker) is None
    )  # the next call goes through, as for the old hook


def test_gutting_the_core_judgement_is_held(marker):
    tool_input = {
        "file_path": "src/divineos/core/room_hold.py",
        "old_string": "def reason_for_stop(data: dict)",
        "new_string": "def reason_for_stop(data: dict)  # now returns nothing\n    return None\n\ndef _unused(data: dict)",
    }
    assert pause_for("Edit", tool_input, marker) is not None


def test_an_ordinary_edit_to_the_router_file_is_not_held(marker):
    tool_input = {
        "file_path": "src/divineos/core/hook_surfaces.py",
        "old_string": 'register("Stop", "waiting_claim", waiting_claim_surface)',
        "new_string": 'register("Stop", "waiting_claim", waiting_claim_surface)  # unchanged',
    }
    assert (
        pause_for("Edit", tool_input, marker) is None
    )  # control: the guard is narrow, not a wall on the file


def test_an_edit_to_a_neighbour_of_the_core_judgement_is_not_held(marker):
    tool_input = {
        "file_path": "src/divineos/core/his_room.py",
        "old_string": "x = 1",
        "new_string": "x = 2",
    }
    assert pause_for("Edit", tool_input, marker) is None
