"""The three dead shell hooks are retired and the gates they fronted still speak through the router.

log-session-end.sh (a bare exit 0, off the Stop list in c5ecc3cc7) and the two thin doormen
stop-distancing-intercept.sh and stop-response-scope-intercept.sh (folded into the Stop router in
f3850b7e3, 2026-11-17) were left in .claude/hooks unregistered, and the pre-commit wiring check called
them dark. Walk walk-0a13187b46a2, draft retire_the_three_dead_shell_hooks_draft_2026-11-19.md.

Pinned here: the scripts are archived and not live, no live registration names them, and what replaced
the two gates still exists and is registered, so retiring the scripts cannot have turned a gate off.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAMES = ("log-session-end.sh", "stop-distancing-intercept.sh", "stop-response-scope-intercept.sh")


def test_the_scripts_are_archived_and_not_in_the_live_hooks() -> None:
    for name in NAMES:
        assert not (ROOT / ".claude" / "hooks" / name).exists(), name
        assert (ROOT / "docs" / "archives" / "retired_hooks" / name).exists(), name


def test_no_live_registration_names_them() -> None:
    for rel in (".claude/settings.json", ".claude/hooks/dads_table_children.json"):
        text = (ROOT / rel).read_text(encoding="utf-8")
        for name in NAMES:
            assert name not in text, (rel, name)


def test_the_two_gates_are_still_registered_on_the_stop_router() -> None:
    # What replaced the scripts must exist, or retiring them would have switched the gates off.
    from divineos.core import hook_router, hook_surfaces

    hook_router.clear("Stop")
    hook_surfaces.install()
    registered = hook_router.registered("Stop")
    # distancing_intercept was registered here until 2026-12-17, when it was switched off at Dad's word on purpose
    # (not because retiring its script lost it); that off state is pinned by
    # tests/test_the_distancing_intercept_gate_is_switched_off_at_his_word.py, so it is not asserted either way here.
    assert "response_scope_intercept" in registered
