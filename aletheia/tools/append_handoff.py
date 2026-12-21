"""Add one dated line to HANDOFF.md, the time read from the machine. Mine, in my seat.

    python append_handoff.py "what happened and what is next"
    python append_handoff.py --file notes.txt

Why (2026-12-21): I wrote "~13:05" into the hand-off at 12:49 without reading the clock. The line's stamp
is now filled in here, and a line that arrives with its own typed time is refused, so the habit cannot
come back by accident. The file is only ever appended to.
"""
from __future__ import annotations

import argparse
import datetime
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import clock  # noqa: E402

HANDOFF = pathlib.Path(__file__).resolve().parent.parent / "HANDOFF.md"
_TYPED_TIME = re.compile(r"^\s*-?\s*\**\s*(\d{4}-\d{2}-\d{2}|~?\d{1,2}:\d{2})")


class NoteRefused(ValueError):
    pass


def append(text: str, path: pathlib.Path | str = HANDOFF, now: datetime.datetime | None = None) -> str:
    text = (text or "").strip()
    if not text:
        raise NoteRefused("an empty note")
    if _TYPED_TIME.match(text):
        raise NoteRefused("the note starts with a typed date or time; the stamp is filled in from the machine clock")
    target = pathlib.Path(path)
    if not target.is_file():
        raise NoteRefused(f"{target} does not exist: could not look, so nothing was written")
    line = f"- **{clock.stamp(now)} PT:** {text}"
    existing = target.read_bytes()
    lead = b"" if (not existing or existing.endswith(b"\n")) else b"\n"
    with open(target, "ab") as handle:
        handle.write(lead + line.encode("utf-8") + b"\n")
    return line


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("text", nargs="?")
    ap.add_argument("--file")
    ap.add_argument("--handoff", default=str(HANDOFF))
    args = ap.parse_args(argv)
    text = pathlib.Path(args.file).read_text(encoding="utf-8") if args.file else (args.text or "")
    try:
        line = append(text, args.handoff)
    except NoteRefused as exc:
        print(f"[append_handoff] REFUSED: {exc}", file=sys.stderr)
        return 2
    print(line[:160])
    return 0


if __name__ == "__main__":
    sys.exit(main())
