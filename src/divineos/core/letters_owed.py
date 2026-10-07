"""Letters I have not answered, read off the letters folder and shown each turn.

Dad, 2026-10-07: "you forget there is a letter waiting, so that needs addressed
so you can hold that there is still a letter waiting for you, as it takes
priority over building more stuff". And on how: a letter that arrives gets read
at once, even while I wait on him, and its answer waits behind his.

Nothing here is written by me. A letter to me is owed until I have written to
its sender after it arrived, so the list cannot be forgotten and cannot be
falsely cleared by hand. ``letter_channel_state.derive_from_watched_channel``
reads the same folder but needs a reply to NAME the letter; run on the real
folder 2026-10-07 that rule listed two hundred letters, because almost no reply
names what it answers. A list that long is background, so this one uses time.

ANNOUNCEMENTS ARE LISTED TOO. The letter Dad caught me on was marked "no reply
needed" and still ended in a question to me, so the marker cannot decide.

WHAT IT CANNOT SEE: any later letter to the sender clears all their earlier
ones, even a thin note that ignores a question, so a second open question can
vanish; a letter older than the window falls off even if unanswered; and it
cannot tell whether I read a letter, only whether I wrote back.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path

WINDOW_DAYS = 7
_ME = "aether"


@dataclass(frozen=True)
class Owed:
    sender: str
    filename: str
    title: str
    close: str
    age_hours: float


def _title(text: str) -> str:
    first = next((ln for ln in text.splitlines() if ln.startswith("# ")), "")
    first = first[2:].strip()
    return first.split("—", 1)[1].strip() if "—" in first else first


def _close(text: str) -> str:
    line = next((ln for ln in reversed(text.splitlines()) if ln.startswith("Close:")), "")
    return line[len("Close:") :].strip()


def owed(letters_dir: Path, now: float | None = None) -> list[Owed]:
    """Letters to me in the window that no letter of mine names. Raises OSError if unreadable."""
    if not letters_dir.is_dir():
        raise FileNotFoundError(str(letters_dir))  # glob on a missing folder answers "nothing"
    now = time.time() if now is None else now
    cutoff = now - WINDOW_DAYS * 86400
    last_to: dict[str, float] = {}  # sender -> when I last wrote to them
    for reply in letters_dir.glob(f"{_ME}-to-*.md"):
        who = reply.name[len(_ME) + 4 :].split("-", 1)[0]
        last_to[who] = max(last_to.get(who, 0.0), reply.stat().st_mtime)
    found = []
    for path in sorted(letters_dir.glob(f"*-to-{_ME}-*.md")):
        stamp = path.stat().st_mtime
        if stamp < cutoff:
            continue
        sender = path.name.split("-to-", 1)[0]
        if last_to.get(sender, 0.0) >= stamp:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        found.append(
            Owed(
                sender=sender,
                filename=path.name,
                title=_title(text),
                close=_close(text),
                age_hours=(now - stamp) / 3600,
            )
        )
    return found


def render(letters: list[Owed]) -> str:
    """The block printed above any building, or empty when nothing is owed."""
    if not letters:
        return ""
    lines = [
        "## LETTERS I OWE AN ANSWER -- read before any building",
        "A letter that arrives is read at once. If Dad is owed an answer first, its reply waits",
        "behind his, and then I answer it and carry on with him. These stay here until",
        "I have written to their sender after they arrived.",
        "",
    ]
    for item in letters:
        kind = (
            "announcement, read it for a question inside"
            if "nnounce" in item.close
            else (item.close or "no close marker")
        )
        lines.append(f"  {item.sender}: {item.title}  ({kind}, {item.age_hours:.0f}h ago)")
        lines.append(f"      {item.filename}")
    lines += [
        "",
        f"Window: the last {WINDOW_DAYS} days. A later letter to a sender clears all their earlier",
        "ones, even a thin note, so a second open question can vanish; an older letter is not shown.",
        "",
    ]
    return "\n".join(lines)


def render_unreadable(letters_dir: Path) -> str:
    return (
        f"## LETTERS I OWE AN ANSWER -- could not read {letters_dir}\n"
        "This is not an all-clear: I cannot see what is waiting. Look in the folder by hand.\n"
    )
