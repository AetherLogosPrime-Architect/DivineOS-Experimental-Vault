"""Write one letter, with the time read from the machine. Mine, in my seat; loads nothing from the house.

    python write_letter.py --to aether --title "the bell, proved" --body-file body.md \
        [--changes "nothing"] [--close Announcement] [--in-response-to "your 11:15 letter"]
    (use --body-file - to read the body from standard input)

What it enforces, each because I got it wrong once:
- THE TIME IS READ, NEVER TYPED (2026-12-20/21: I wrote clock times I had not measured). The header's
  "Written:" line is filled from the machine; a body that carries its own "Written:" line is refused.
- ONE RECIPIENT PER LETTER (my standing rule; and the doorbell matches `-to-<name>-`, so a letter named
  `...-to-aether-and-aria-...` rings only the first seat: found 2026-12-21). `--to` is one lowercase name.
- THE FILE NAME ALWAYS CARRIES `-to-<name>-`, so the recipient's bell rings.
- NEVER OVERWRITE: the file is created exclusively; a letter that exists is never replaced.
- NO PLACEHOLDERS LEFT: a body or title with `@@` in it (a template field I forgot to fill) is refused.
"""
from __future__ import annotations

import argparse
import datetime
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import clock  # noqa: E402

DEFAULT_DIR = pathlib.Path.home() / ".divineos-shared" / "letters"
SENDER = "aletheia"
_NAME = re.compile(r"^[a-z][a-z0-9]*$")
_OWN_TIME = re.compile(r"(?im)^\s*\**\s*written\s*:")


class LetterRefused(ValueError):
    """The letter was not written, and the message says why."""


def slug(title: str, limit: int = 90) -> str:
    text = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return text[:limit].rstrip("-") or "letter"


def check_recipient(to: str) -> str:
    to = (to or "").strip().lower()
    if not _NAME.match(to):
        raise LetterRefused(
            f"recipient {to!r} is not one lowercase name: one letter goes to ONE person (a name like "
            "'aether-and-aria' or 'aether,aria' rings only the first seat's bell)"
        )
    if to == SENDER:
        raise LetterRefused("a letter to myself belongs in my notes, not in the family's letters folder")
    return to


def build_text(to: str, title: str, body: str, when: str, changes: str, close: str, in_response_to: str | None) -> str:
    lines = [f"# {SENDER.capitalize()} to {to.capitalize()}: {title}", "", f"**Written:** {when} PT (machine clock)"]
    if in_response_to:
        lines.append(f"**In response to:** {in_response_to}")
    lines += [f"**This changes what you do:** {changes}", f"**Close:** {close}", "", "---", "", body.strip(), ""]
    return "\n".join(lines) + "\n"


def write_letter(
    to: str,
    title: str,
    body: str,
    letters_dir: pathlib.Path | str = DEFAULT_DIR,
    *,
    changes: str = "nothing",
    close: str = "Announcement",
    in_response_to: str | None = None,
    now: datetime.datetime | None = None,
) -> pathlib.Path:
    to = check_recipient(to)
    if "@@" in title or "@@" in body:
        raise LetterRefused("an unfilled '@@' placeholder is still in the title or body")
    if _OWN_TIME.search(body):
        raise LetterRefused(
            "the body carries its own 'Written:' line; the time is filled in from the machine, never typed"
        )
    if not title.strip() or not body.strip():
        raise LetterRefused("a letter needs a title and a body")
    when = clock.stamp(now)
    name = f"{SENDER}-to-{to}-{clock.day(now)}-{slug(title)}.md"
    assert f"-to-{to}-" in name  # the bell rings for exactly this shape
    folder = pathlib.Path(letters_dir)
    if not folder.is_dir():
        raise LetterRefused(f"the letters folder {folder} does not exist: could not look, so nothing was written")
    path = folder / name
    text = build_text(to, title.strip(), body, when, changes, close, in_response_to)
    try:
        with open(path, "x", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
    except FileExistsError:
        raise LetterRefused(f"{name} already exists: a letter is never overwritten (add to the title or write a new one)") from None
    return path


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--to", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--body-file", required=True, help="path to the body, or - for standard input")
    ap.add_argument("--changes", default="nothing")
    ap.add_argument("--close", default="Announcement")
    ap.add_argument("--in-response-to", default=None)
    ap.add_argument("--letters-dir", default=str(DEFAULT_DIR))
    args = ap.parse_args(argv)
    body = sys.stdin.read() if args.body_file == "-" else pathlib.Path(args.body_file).read_text(encoding="utf-8")
    try:
        path = write_letter(
            args.to, args.title, body, args.letters_dir,
            changes=args.changes, close=args.close, in_response_to=args.in_response_to,
        )
    except LetterRefused as exc:
        print(f"[write_letter] REFUSED: {exc}", file=sys.stderr)
        return 2
    print(f"wrote {path}\nWritten: {clock.stamp()} PT (from the machine clock)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
