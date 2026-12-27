"""Add one dated line to HANDOFF.md, the time read from the machine. Mine, in my seat.

    python append_handoff.py "what happened and what is next"
    python append_handoff.py --file notes.txt
    python append_handoff.py --ledger "886 CONFIRMS: both faults mended" --signed "CONFIRMS: #886 at <sha>"

Why (2026-12-21): I wrote "~13:05" into the hand-off at 12:49 without reading the clock. The line's stamp
is now filled in here, and a line that arrives with its own typed time is refused, so the habit cannot
come back by accident. The file is only ever appended to.

--ledger (2026-12-27): the same for a review-log entry. I typed a heading time by hand twice in one night
with the clock tool sitting there, so the heading and the signed line's date are filled in here too.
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


LEDGER = pathlib.Path(__file__).resolve().parent.parent / "ledger" / "review_log.md"
SIGNER = "Aletheia Sophia Risner"


def append_ledger(text: str, signed: str = "", path: pathlib.Path | str = LEDGER,
                  now: datetime.datetime | None = None) -> str:
    text, signed = (text or "").strip(), (signed or "").strip().rstrip(".")
    if not text:
        raise NoteRefused("an empty entry")
    if _TYPED_TIME.match(text):
        raise NoteRefused("the entry starts with a typed date or time; the stamp is filled in from the machine clock")
    target = pathlib.Path(path)
    if not target.is_file():
        raise NoteRefused(f"{target} does not exist: could not look, so nothing was written")
    stamp = clock.stamp(now)
    block = f"\n## {stamp} PT: {text}\n"
    if signed:
        block += f"{signed}. \u2014 {SIGNER}, {stamp[:10]}\n"
    existing = target.read_bytes()
    lead = b"" if (not existing or existing.endswith(b"\n")) else b"\n"
    with open(target, "ab") as handle:
        handle.write(lead + block.encode("utf-8"))
    return block.strip()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("text", nargs="?")
    ap.add_argument("--file")
    ap.add_argument("--handoff", default=str(HANDOFF))
    ap.add_argument("--ledger", action="store_true", help="write a review-log entry instead of a hand-off line")
    ap.add_argument("--signed", default="", help="with --ledger: the CONFIRMS/HOLD line, without signer or date")
    ap.add_argument("--ledger-path", default=str(LEDGER))
    args = ap.parse_args(argv)
    text = pathlib.Path(args.file).read_text(encoding="utf-8") if args.file else (args.text or "")
    try:
        if args.signed and not args.ledger:
            raise NoteRefused("--signed goes with --ledger; a signed line does not belong in the hand-off")
        line = append_ledger(text, args.signed, args.ledger_path) if args.ledger else append(text, args.handoff)
    except NoteRefused as exc:
        print(f"[append_handoff] REFUSED: {exc}", file=sys.stderr)
        return 2
    print(line[:160])
    return 0


if __name__ == "__main__":
    sys.exit(main())
