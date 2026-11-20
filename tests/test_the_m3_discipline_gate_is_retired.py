"""The m3-discipline-hierarchy gate is retired: not registered, archived with a receipt, named in no live list.

It never stopped anything in the 22 hours the timing log holds (1,374 runs, 0 non-zero exits), its four checks are
loose "is there any of this lately" tests that real work satisfies at every gravity, it decides by a word list in Dad's
last message, and a stronger door now carries each of its artifacts. Walk walk-5ad7536e7ef4; draft
docs/drafts/retire_the_m3_discipline_hierarchy_gate_it_never_stopped_anything_draft_2026-11-20.md; Aria's reading in
her letter of 2026-11-20 (retire, not move; keep the module for now).

The module core/m3_discipline.py stays for now (other tests read it); only the hook goes.
"""

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
NAME = "m3-discipline-hierarchy.sh"
ARCHIVED = REPO / "docs" / "archives" / "retired_hooks" / NAME
LIVE = REPO / ".claude" / "hooks" / NAME


def _registered_commands() -> list[str]:
    settings = json.loads((REPO / ".claude" / "settings.json").read_text(encoding="utf-8"))
    out = []
    for groups in settings.get("hooks", {}).values():
        for group in groups:
            out += [h.get("command", "") for h in group.get("hooks", [])]
    return out


def test_it_is_not_registered_and_not_a_live_hook_file():
    assert not any(NAME in c for c in _registered_commands())
    assert not LIVE.exists()


def test_it_is_in_the_attic_not_deleted():
    assert ARCHIVED.exists(), "retirement moves it to the attic, never deletes it"


def test_the_attic_receipt_says_what_why_where_and_how_to_get_it_back():
    receipts = (REPO / "docs" / "archives" / "RETIREMENTS.md").read_text(encoding="utf-8")
    line = next((ln for ln in receipts.splitlines() if NAME in ln), "")
    assert line.startswith("| 2026-11-20 |")
    for word in ("never", "word list", "retired_hooks", "git mv"):
        assert word in line, f"the receipt should mention {word!r}"


def test_the_retired_rules_receipt_exists_so_the_old_teaching_cannot_come_back():
    receipt = REPO / "docs" / "retired_rules" / "2026-11-20_the_m3_discipline_hierarchy_gate.md"
    text = receipt.read_text(encoding="utf-8")
    assert text.startswith("<!-- retired-rule") and "id: m3-discipline-hierarchy-gate" in text
    for part in (
        "## What it said",
        "## Why it died",
        "## What replaced it",
        "## Where the script went",
    ):
        assert part in text


def test_the_automation_register_does_not_list_a_hook_that_is_gone():
    register = (REPO / "docs" / "AUTOMATION_REGISTER.md").read_text(encoding="utf-8")
    assert f"`{NAME}`" not in register


def test_no_registered_hook_points_at_a_file_that_is_missing():
    """The general pin: a registration for a retired file would print NOT RUNNING on every action."""
    for command in _registered_commands():
        for token in command.replace('"', " ").split():
            if token.endswith(".sh") and "/.claude/hooks/" in token:
                name = token.rsplit("/", 1)[1]
                assert (REPO / ".claude" / "hooks" / name).exists(), (
                    f"{name} is registered but missing"
                )


def test_the_failsoft_baseline_does_not_name_a_hook_that_is_gone():
    baseline = (REPO / "scripts" / "refusal_behind_failsoft_baseline.txt").read_text(
        encoding="utf-8"
    )
    assert NAME not in baseline.splitlines()


def test_the_module_still_imports_because_other_tests_read_it():
    from divineos.core import m3_discipline

    assert hasattr(m3_discipline, "evaluate")
