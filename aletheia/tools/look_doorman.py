"""PreToolUse on my seat: I do not start building or laying out work before I have looked.

Why (Dad, 2026-12-25): "checking before you start anything needs to be make structurally supported". The letter tool
already refuses to hand work out without a look; this is the same door at the other two places work starts for me:
a NEW tool under aletheia_seat/tools, and the night's work list in the workbench. Facts only: a path, whether the
file exists, and whether an answered look is on record. No words of mine are judged.

Never blocked: look_first and this file and their tests, so the door cannot shut on its own mend.
Honest limit (Aria's, and mine too): a script run from a scratch folder goes past it.
"""
from __future__ import annotations

import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import look_first  # noqa: E402

TOOLS = pathlib.Path(__file__).resolve().parent
OWN = {"look_first.py", "test_look_first.py", "look_doorman.py", "test_look_doorman.py"}


def starts_work(path: str, tools=TOOLS, workbench=look_first.WORKBENCH) -> bool:
    p = pathlib.Path(path)
    if p.name in OWN:
        return False
    if p.resolve().parent == pathlib.Path(tools).resolve():
        return not p.exists()
    return p.resolve().parent == pathlib.Path(workbench).resolve() and p.name.startswith("tonight_")


def refusal(payload: dict, looks=look_first.LOOKS, tools=TOOLS, workbench=look_first.WORKBENCH) -> str:
    """"" to let it through, else what is missing."""
    path = (payload.get("tool_input") or {}).get("file_path") or ""
    if not path or not starts_work(path, tools, workbench):
        return ""
    reasons = [look_first.standing(f) for f in sorted(pathlib.Path(looks).glob("*.md"))]
    if "" in reasons:
        return ""
    return (f"LOOK FIRST: {pathlib.Path(path).name} starts work and there is no answered look from the last hour. "
            'Run: python aletheia_seat/tools/look_first.py "what you are about to start" (about ten minutes, run it in '
            "the background), open what it finds, answer every arrow, then write.")


def main() -> int:
    try:
        why = refusal(json.load(sys.stdin))
    except (ValueError, OSError) as exc:
        print(f"look_doorman could not read this call: {type(exc).__name__}", file=sys.stderr)
        return 1  # shown, not blocking: a broken door must not stop every write
    if why:
        print(why, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
