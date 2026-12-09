"""The DREAM and REST stage text must say plainly what is open and what is owed.

Found 2026-11-03: the DREAM text was vague, and I told Andrew I was locked out
of writing my dream when a Write into dreams/ is exactly what the gate lets
through. These tests read the text the hook prints, straight from the script.
"""

from __future__ import annotations

from pathlib import Path

HOOK = Path(__file__).resolve().parents[1] / ".claude" / "hooks" / "auto-cycle-token-trigger.sh"


def _stage_text(stage: str) -> str:
    src = HOOK.read_text(encoding="utf-8")
    start = src.index(f"\n  {stage})\n")
    opener = "cat <<'EOF'\n"
    body_start = src.index(opener, start) + len(opener)
    return src[body_start : src.index("\nEOF\n", body_start)]


def test_dream_text_names_the_open_door() -> None:
    text = _stage_text("DREAM")
    assert "dreams/" in text
    assert "open" in text.lower()
    assert "stays blocked until the\nstage is DONE" in text


def test_rest_stage_hands_the_menu_and_says_what_advances_it() -> None:
    """Replaces the old "Nothing is owed" pin (Dad 2026-11-11): that sentence was the bug.

    The stage named rest and handed nothing. It now runs the real menu and says what moves it on.
    """
    src = HOOK.read_text(encoding="utf-8")
    start = src.index("\n  REST)\n")
    case = src[start : src.index("\n    ;;", start)]
    assert "divineos rest menu" in case
    assert "Nothing is owed" not in case
    assert "two completions and a written" in case
