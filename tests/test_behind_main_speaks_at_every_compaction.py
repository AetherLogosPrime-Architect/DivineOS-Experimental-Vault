"""Dad 2026-11-10: there is no session start here, only compactions. A check that speaks
"once per session" spoke once, days ago, while the live house drifted 16 commits behind main.
SessionStart fires on every compaction too, so the check belongs there and not in the
once-per-session roster (where it would also print twice on the first message)."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SETTINGS = ROOT / ".claude" / "settings.json"
ROSTER = ROOT / ".claude" / "hooks" / "session-init-once.sh"
HOOK = "session-start-behind-main.sh"


def _session_start_commands() -> list[str]:
    s = json.loads(SETTINGS.read_text(encoding="utf-8"))
    return [h["command"] for g in s["hooks"]["SessionStart"] for h in g["hooks"]]


def test_the_behind_main_check_is_a_session_start_hook_so_it_runs_at_each_compaction() -> None:
    assert any(HOOK in c for c in _session_start_commands())


def test_it_is_not_also_in_the_once_per_session_roster() -> None:
    roster_lines = [
        ln.split("#")[0].strip() for ln in ROSTER.read_text(encoding="utf-8").splitlines()
    ]
    assert HOOK not in roster_lines


def test_the_hook_file_exists() -> None:
    assert (ROOT / ".claude" / "hooks" / HOOK).is_file()
