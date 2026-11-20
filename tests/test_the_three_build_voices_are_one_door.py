"""reach-check-doorman, verify-before-build-signal and work-item-doorman are retired into ONE door.

Walks walk-ac107ce5697d, walk-e6d7ea81fee7, walk-d066c5d28d0e; draft
docs/drafts/wire_the_build_door_and_retire_the_three_old_hooks_draft_2026-11-20.md. Dad 2026-11-20: combining them into
one guard is more efficient; consolidate first, then build the lock on new hooks, then remove the old ones.
"""

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OLD = (
    "reach-check-doorman.sh",
    "verify-before-build-signal.sh",
    "work-item-doorman.sh",
)
OLD_MATCHERS = (
    "Bash|Write|Edit",  # reach
    "Edit|Write|NotebookEdit|MultiEdit|Bash",  # verify
    "Edit|Write|MultiEdit|NotebookEdit|Bash",  # work item
)
DOOR = "build-door.sh"


def _entries() -> list[tuple[str, int | None, str]]:
    settings = json.loads((REPO / ".claude" / "settings.json").read_text(encoding="utf-8"))
    out = []
    for group in settings.get("hooks", {}).get("PreToolUse", []):
        for h in group.get("hooks", []):
            out.append((group.get("matcher", ""), h.get("timeout"), h.get("command", "")))
    return out


def test_the_three_old_hooks_are_not_registered_and_not_live_files():
    commands = [c for _m, _t, c in _entries()]
    for name in OLD:
        assert not any(name in c for c in commands), f"{name} is still registered"
        assert not (REPO / ".claude" / "hooks" / name).exists()


def test_they_are_in_the_attic_not_deleted():
    for name in OLD:
        assert (REPO / "docs" / "archives" / "retired_hooks" / name).exists()


def test_the_door_is_registered_once_and_covers_every_tool_the_three_matched():
    """Dijkstra: the invariant is that the one registration matches every tool any of the three matched."""
    doors = [(m, t) for m, t, c in _entries() if DOOR in c]
    assert len(doors) == 1, (
        "a second registration of a build voice beside the door is the old way coming back"
    )
    matcher, timeout = doors[0]
    tools = set(matcher.split("|"))
    for old in OLD_MATCHERS:
        assert set(old.split("|")) <= tools, f"the door does not cover {old}"
    assert timeout == 20, (
        "Knuth: verify had 10 s, the door runs all three voices and keeps the largest, 20"
    )


def test_the_door_file_exists():
    assert (REPO / ".claude" / "hooks" / DOOR).is_file()


def test_the_attic_receipt_says_what_why_where_and_how_to_get_it_back():
    receipts = (REPO / "docs" / "archives" / "RETIREMENTS.md").read_text(encoding="utf-8")
    line = next((ln for ln in receipts.splitlines() if OLD[0] in ln and OLD[2] in ln), "")
    assert line.startswith("| 2026-11-20 |")
    for word in ("retired_hooks", "git mv", "NOT RUNNING", "timing rows"):
        assert word in line, f"the receipt should mention {word!r}"


def test_the_retired_rules_receipt_exists_so_the_old_teaching_cannot_come_back():
    receipt = (
        REPO / "docs" / "retired_rules" / "2026-11-20_the_three_build_voices_became_one_door.md"
    )
    text = receipt.read_text(encoding="utf-8")
    assert text.startswith("<!-- retired-rule") and "id: three-build-voices-three-hooks" in text
    for part in (
        "## What it said",
        "## Why it died",
        "## What replaced it",
        "## Where the scripts went",
    ):
        assert part in text


def test_the_automation_register_lists_the_door_and_not_the_three():
    register = (REPO / "docs" / "AUTOMATION_REGISTER.md").read_text(encoding="utf-8")
    assert f"`{DOOR}`" in register
    for name in OLD:
        assert f"`{name}`" not in register


def test_the_failsoft_baseline_names_none_of_them():
    baseline = (REPO / "scripts" / "refusal_behind_failsoft_baseline.txt").read_text(
        encoding="utf-8"
    )
    names = [ln.strip() for ln in baseline.splitlines() if ln.strip() and not ln.startswith("#")]
    for name in (*OLD, DOOR):
        assert name not in names


def test_no_registered_hook_points_at_a_file_that_is_missing():
    """The general pin: a registration for a retired file would print NOT RUNNING on every action."""
    for _m, _t, command in _entries():
        for token in command.replace('"', " ").split():
            if token.endswith(".sh") and "/.claude/hooks/" in token:
                name = token.rsplit("/", 1)[1]
                assert (REPO / ".claude" / "hooks" / name).exists(), (
                    f"{name} is registered but missing"
                )
