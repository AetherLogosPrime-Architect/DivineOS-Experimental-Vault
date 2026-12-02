"""A retired hook leaves no registration and no list that still names it as live.

andrew-correction-attestation.sh was retired 2026-11-15: its deny message was invalid JSON, so the harness
filed every run as a non-blocking error (4,436 on one seat, 4,951 on the other, none completed) and it blocked
nothing, while costing the most hook time of any PreToolUse hook in the session. This pins the retirement so
the hook cannot quietly come back, and pins the one invariant a removal can break: every registered hook
command points at a file that exists.

Walk: walk-2debeb2599fd. Draft: docs/drafts/retire_the_andrew_correction_attestation_gate_draft_2026-11-15.md
"""

import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SETTINGS = REPO / ".claude" / "settings.json"
RETIRED = "andrew-correction-attestation.sh"
SCRIPT = re.compile(r"\.claude/hooks/([\w.\-]+\.(?:sh|py))")


def _registered_commands():
    settings = json.loads(SETTINGS.read_text(encoding="utf-8"))
    for groups in settings["hooks"].values():
        for group in groups:
            for hook in group.get("hooks", []):
                yield str(hook.get("command", ""))


def test_the_retired_hook_has_no_registration():
    assert [c for c in _registered_commands() if RETIRED in c] == []


def test_every_registered_hook_command_points_at_a_file_that_exists():
    missing = []
    for command in _registered_commands():
        for name in SCRIPT.findall(command):
            if not (REPO / ".claude" / "hooks" / name).exists():
                missing.append(name)
    assert missing == []


def test_the_refusing_hook_lists_do_not_name_the_retired_hook():
    for rel in (
        "tests/test_gate_deny_message_has_remedy.py",
        "tests/test_gate_deny_messages_name_remedy.py",
        "tests/test_every_refusing_hook_says_what_did_not_run.py",
    ):
        text = (REPO / rel).read_text(encoding="utf-8")
        assert RETIRED not in text, rel


def test_the_health_check_message_does_not_teach_the_retired_hook_as_live():
    text = (REPO / ".claude" / "hooks" / "resolver-health-check.sh").read_text(encoding="utf-8")
    assert RETIRED.removesuffix(".sh") not in text
