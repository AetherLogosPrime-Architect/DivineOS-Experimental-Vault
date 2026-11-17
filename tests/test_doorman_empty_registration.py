"""The doorman's third honest reason: removing a hook registration whose script was already empty (Dad 2026-11-17).

Aria's four leaks (letter 980) are each a test below. The control that must come out the other way sits beside
every pass: a script with a real command, a script changed in this work, a script referenced from other code, an
unreadable base state. Written before the code; the first run is against a door that has no such function.
"""

from __future__ import annotations

import pytest

from divineos.core import work_item_doorman as wid

SETTINGS = ".claude/settings.json"
ENTRY = (
    '          {\n            "type": "command",\n'
    '            "command": "f=\\"$X/.claude/hooks/{name}\\"; bash \\"$f\\"",\n'
    '            "timeout": 10\n          },\n'
)
EMPTY = '#!/bin/bash\n# observability only\nsource "$(git rev-parse --show-toplevel)/.claude/hooks/_lib.sh" 2>/dev/null || true\nexit 0\n'
REAL = "#!/bin/bash\n# does a job\ngit push origin HEAD\nexit 0\n"


def _edit(name: str, *, remove: bool = True) -> dict:
    old = ENTRY.replace("{name}", name) + ENTRY.replace("{name}", "keep.sh")
    new = ENTRY.replace("{name}", "keep.sh") if remove else old
    return {
        "file_path": f"C:/DIVINE OS/DivineOS-Experimental/{SETTINGS}",
        "old_string": old,
        "new_string": new,
    }


def _decide(name="gone.sh", base=EMPTY, tree=None, hits=(), tool="Edit", edit=None):
    return wid.registration_removal_of_empty_script(
        tool,
        edit if edit is not None else _edit(name),
        read_base=lambda path: base,
        read_tree=lambda path: base if tree is None else tree,
        code_hits=lambda filename: list(hits),
    )


def test_an_empty_script_registration_is_admitted_and_the_row_says_why():
    ok, why = _decide()
    assert ok, why
    assert "gone.sh" in why and "base" in why


def test_the_sign_names_the_third_reason_and_what_the_door_checks():
    text = wid._refusal_text("wi-test", ("a.py",), ["council walk"], opened_now=False)
    assert "does nothing" in text and "base state" in text and "settings.json" in text


@pytest.mark.parametrize(
    "case",
    [
        dict(base=REAL),  # control: a script with a real command walks as before
        dict(base=None),  # control: an unreadable base state fails closed, never open
        dict(
            tree=REAL
        ),  # leak 1: the script was changed in this work, the base is not what is shown
        dict(
            hits=["scripts/run_all.sh:12: bash .claude/hooks/gone.sh"]
        ),  # leak 2: other code calls it
        dict(tool="Write"),
    ],
)
def test_everything_else_walks_as_before(case):
    ok, why = _decide(**case)
    assert not ok, why


def test_a_script_gutted_in_the_same_work_does_not_qualify():
    """Leak 1, the one that matters: the author empties the script and removes its registration in one go. The door
    reads the BASE state (where the script still has a real command), so it refuses."""
    ok, why = _decide(base=REAL, tree=EMPTY)
    assert not ok


def test_an_edit_that_removes_nothing_or_two_things_is_not_a_removal_of_one_registration():
    assert not _decide(edit=_edit("gone.sh", remove=False))[0]
    two = _edit("gone.sh")
    two["old_string"] += ENTRY.replace("{name}", "also-gone.sh")
    assert not _decide(edit=two)[0]


def test_the_hit_filter_drops_backups_comments_and_the_registration_but_keeps_real_mentions():
    lines = [
        '.claude/settings.json:521:   "command": "bash .claude/hooks/gone.sh"',
        ".claude/settings.json.bak-20260808:521:   bash .claude/hooks/gone.sh",
        "src/divineos/cli/event_commands.py:325:        # gone.sh firing extract",
        "scripts/run_all.sh:12:bash .claude/hooks/gone.sh",
        '.claude/settings.local.json:9:   "command": "bash .claude/hooks/gone.sh"',
    ]
    kept = wid._filter_hits(lines, "gone.sh")
    assert kept == [lines[3], lines[4]]


def test_a_different_file_is_not_this_shortcut():
    edit = _edit("gone.sh")
    edit["file_path"] = "C:/DIVINE OS/DivineOS-Experimental/src/divineos/core/work_item_doorman.py"
    assert not _decide(edit=edit)[0]
