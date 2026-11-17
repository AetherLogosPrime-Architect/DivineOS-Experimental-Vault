"""Every registered Stop hook says what it is, or is on a list that can only shrink.

Dad, 2026-11-12: hooks should not hold logic, they should point to the OS. Of the 25
registered Stop hooks, 5 said what they were on 2026-11-16 (four role lines, plus the
generated doorbell-stop.sh, which `hook_layer.role_of` reads as kind "doorbell") and 20 did
not. My first count of 21 wrongly counted the doorbell as silent. Six of the 20
describe themselves, in their own first lines, as a thin door to a module in the OS, so
their role is a plain fact and not a judgment: each gets a scaffold line naming its module
and the one router hook that would replace it, and saying that fold is not yet built.

The existing precommit check ("New Hooks Say What They Are") only looks at hooks added
since main. This pins the whole registered set as a ratchet: a new silent hook fails, a
hook on the list that has gained a role fails too (a stale entry must leave), and the list
has a length ceiling so growing it is a visible edit to a number and not an appended name.
It does not classify the fifteen below; that is a judgment and stays open.

The role reading is `core/hook_layer.role_of`, the same reader the precommit check uses.
The invariant, stated whole (walk-7843bc898755, Dijkstra): every registered Stop hook has
a role or is on the silent list, and the silent list never grows.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from divineos.core import hook_layer

ROOT = Path(__file__).resolve().parents[1]

# Silent on 2026-11-16 and not yet classified. Remove a name here the moment its file
# gains a HOOK-ROLE line; the test fails if it stays.
KNOWN_SILENT = (
    "front-door.sh",
    "question_hold.py",
    "poker_game_on_stop.py",
    "stamp-bare-letters-stop.sh",
    "log-session-end.sh",
    "unlanded-push-must-not-close-quiet.sh",
    "unsaved-personal-writing-must-not-close-quiet.sh",
    "parked-work-must-not-be-invisible.sh",
    "unmeasured-quantity-stop.sh",
    "correction-shape-v2-stop.sh",
    "shoggoth-gate.sh",
    "lepos-channel-reflect.sh",
    "promise-reach-detector.sh",
    "continuity-frame-detector.sh",
)

# The ceiling. Lower it as names leave the list; never raise it to fit a new silent hook.
SILENT_CEILING = 14

# Hook file -> the OS module its own first lines say it is a thin door to.
THIN_DOORS = {
    "stall_on_promise_stop.py": "stall_on_promise",
    "own_words_link_stop.py": "own_words_stop",
    "post-response-audit.sh": "operating_loop_audit",
    "stop-distancing-intercept.sh": "distancing_intercept_hook",
    "stop-response-scope-intercept.sh": "response_scope_intercept_hook",
    "his-state-is-his-to-say.sh": "his_state_claim",
}

HOOKS = ROOT / hook_layer.HOOKS_DIR


def _registered_stop() -> list[str]:
    return list(dict.fromkeys(hook_layer.inventory(ROOT).registered["Stop"]))


def test_the_inventory_can_find_the_stop_hooks_at_all() -> None:
    """A control: a reader that finds none would make every check below pass on nothing."""
    assert len(_registered_stop()) >= 20, _registered_stop()


def test_every_registered_stop_hook_registration_has_a_script_name() -> None:
    """An inline command with no script file is counted but has no name, so it is invisible
    to the name reader. The count of registrations must equal the count of names."""
    inv = hook_layer.inventory(ROOT)
    assert inv.per_event["Stop"] == len(inv.registered["Stop"]), (
        "a Stop hook is registered as an inline command with no script file, "
        "so no check here can see whether it says what it is"
    )


def test_no_registered_stop_hook_is_silent_unless_it_is_on_the_list() -> None:
    silent = [n for n in _registered_stop() if hook_layer.role_of(HOOKS / n) is None]
    new_silent = sorted(set(silent) - set(KNOWN_SILENT))
    assert not new_silent, (
        f"registered Stop hook(s) say nothing about what they are: {new_silent}. "
        "Add `HOOK-ROLE: scaffold -- <what replaces it>` or "
        "`HOOK-ROLE: permanent -- <why only I can do it>` in the first lines."
    )


def test_the_silent_list_cannot_grow() -> None:
    assert len(KNOWN_SILENT) <= SILENT_CEILING, (
        f"the silent list has {len(KNOWN_SILENT)} names against a ceiling of {SILENT_CEILING}; "
        "give the new hook a role line instead of adding it here"
    )
    assert len(set(KNOWN_SILENT)) == len(KNOWN_SILENT), "a name is listed twice"


def test_a_hook_that_gained_a_role_has_left_the_silent_list() -> None:
    stale = [n for n in KNOWN_SILENT if hook_layer.role_of(HOOKS / n) is not None]
    assert not stale, f"these now say what they are; remove them from KNOWN_SILENT: {stale}"


def test_every_name_on_the_silent_list_is_still_a_registered_stop_hook() -> None:
    gone = sorted(set(KNOWN_SILENT) - set(_registered_stop()))
    assert not gone, f"on KNOWN_SILENT but no longer registered, remove them: {gone}"


@pytest.mark.parametrize(("hook", "module"), sorted(THIN_DOORS.items()))
def test_each_thin_door_says_so_and_names_its_module(hook: str, module: str) -> None:
    role = hook_layer.role_of(HOOKS / hook)
    assert role is not None, f"{hook} says nothing about what it is"
    assert role.kind == "scaffold", f"{hook} is a thin door, so it is scaffolding: {role!r}"
    assert module in role.why, f"{hook}'s role does not name {module}: {role.why!r}"
    assert "doorbell-stop" in role.why, (
        f"{hook}'s role does not say what would replace it (the router): {role.why!r}"
    )
    assert "not yet built" in role.why, (
        f"{hook}'s role implies the fold is under way; it must say it is not yet built: "
        f"{role.why!r}"
    )
    assert len(role.why) >= 30, f"{hook}'s reason is too thin to be a reason: {role.why!r}"


def test_a_thin_door_names_a_module_the_file_actually_calls() -> None:
    """The role is checked against the file, not only against my own description of it."""
    for hook, module in THIN_DOORS.items():
        text = (HOOKS / hook).read_text(encoding="utf-8", errors="replace")
        code = [ln for ln in text.splitlines() if not ln.lstrip().startswith("#")]
        assert any(module in ln for ln in code), (
            f"{hook} is labelled a door to {module} but no non-comment line mentions it"
        )
