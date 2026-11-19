"""The ear surface is retired and nothing runs it.

Dad, 2026-11-18: "ear surface can be removed it was for the letter system which has been
replaced by the bell". It fired 195 times in a day for 523 seconds, printing a waiting
banner the owed-letters block and the bell already print, and an unseen count (161) nothing
acted on. Walk walk-d0bcea7e10e2, draft retire_the_ear_surface_draft_2026-11-18.md.

Pinned here: the script is in the archive (not in the live hooks folder), no live
registration names it, and the dead adapter stub in the prompt gate is gone. The owed-letters
behaviour that replaces it is pinned in test_letters_owed.py.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIVE = ROOT / ".claude" / "hooks" / "ear-surface.sh"
ARCHIVED = ROOT / "docs" / "archives" / "retired_hooks" / "ear-surface.sh"


def _live_lines(path: Path) -> list[str]:
    return [
        line
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]


def test_the_script_is_in_the_archive_and_not_in_the_live_hooks() -> None:
    assert not LIVE.exists()
    assert ARCHIVED.exists()


def test_no_table_child_registers_it() -> None:
    text = (ROOT / ".claude" / "hooks" / "dads_table_children.json").read_text(encoding="utf-8")
    assert "ear-surface" not in text


def test_the_once_per_session_roster_does_not_list_it() -> None:
    live = _live_lines(ROOT / ".claude" / "hooks" / "session-init-once.sh")
    assert not any(re.fullmatch(r"ear-surface\.sh", line.strip()) for line in live)


def test_the_prompt_gate_has_no_ear_stub() -> None:
    src = (ROOT / "src" / "divineos" / "hooks" / "user_prompt_submit_gate.py").read_text(
        encoding="utf-8"
    )
    assert "_adapter_ear_surface" not in src
    assert '"ear_surface"' not in src
