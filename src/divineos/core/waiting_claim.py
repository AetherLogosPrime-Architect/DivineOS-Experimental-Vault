"""A reply may not say a fix waits on Aletheia until a letter to her names it at its live head.

Since 2026-12-13 the surface that calls this CARRIES the finding to my next compose instead of refusing the reply
(it refused one reply 22 times, because the reader judges the whole stretch and the only clear was a letter I must
not send yet), and the finding quotes the sentence it is about. What counts as a claim has not changed.

Dad, 2026-10-25: *"you continue to say 'Waits for Aletheia' without sending her a letter lol so that needs
fixed."* The sentence was free to write and true of nobody. #722 and #723 were "waiting" for hours with no
letter naming them, and #701 changed head after the letter that named it, so the letter described a fix that no
longer existed.

The briefing already counts the fixes she has never been asked about (``briefing_dashboard._row_landing``). That
row is read once, at the start, and says nothing at the moment I write the sentence. This is the door at the
sentence: it pairs the CLAIM with its EVIDENCE, the way ``landed_claim`` pairs "it landed" with a read of the
remote.

WHAT IT DECIDES, and only this: a sentence that names one or more pull requests, names Aletheia, and says
something waits (wait, waits, waiting, waited, "with Aletheia", "for her read"). For each such pull request still
open, some letter of mine to her must name the number AND the first seven characters of its live head. A letter
naming an older head describes a fix that has moved; it does not count.

WHAT IT CANNOT SEE: a pronoun in another sentence ("Aletheia has it. #722 is with her now."), a claim made in
words that carry neither the number nor her name, and a letter that names the head but never asked her anything.
It is a net for the exact sentence that was said four times, not a proof that she was asked well.

Three-valued, like its sibling: a head that cannot be read (no network, an unknown number) is could-not-check,
reported and never converted into either a pass or a block.
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path

_PR = re.compile(r"#(\d{2,5})(?!\d)")
_HER = re.compile(r"\baletheia\b", re.IGNORECASE)
# Something waits. "waited" is a past report ("waited and merged") and is dropped below by the merged check, not here.
# The second and third lines are how the other seat says it (Aria, 2026-10-25, ten of her own sentences): needs her
# read, her confirm, sends her a fix, she reads the batch.
_WAIT = re.compile(
    r"\b(wait(?:s|ing|ed)?|ready\s+for\s+her|for\s+her\s+(?:read|confirm)|with\s+aletheia"
    r"|needs?\s+(?:her|aletheia(?:'s)?)\b|(?:her|aletheia(?:'s)?)\s+(?:read|confirm|yes|audit)\b"
    r"|send(?:s|ing)?\s+(?:her|aletheia)\b|reads?\s+the\b)",
    re.IGNORECASE,
)
# A denial of the waiting is not a claim of it. Direct negations only: a broader "not" would hide a real claim
# ("not yet confirmed, waiting on Aletheia").
_DENIED = re.compile(
    r"\b(not\s+waiting|no\s+longer\s+(?:waiting|needs?)|isn't\s+waiting|stopped\s+waiting"
    r"|nothing\s+is\s+waiting|never\s+waited)\b",
    re.IGNORECASE,
)
_SENTENCE = re.compile(r"(?<=[.!?])\s+|\n+")
# How near the number and the head must sit in a letter for the letter to be about THIS head.
_NEAR = 80

HeadOf = Callable[[int], "tuple[str, str] | None"]


@dataclass(frozen=True)
class Missing:
    pr: int
    head: str
    # The sentence the claim was read from, so the finding can show what it is accusing (Dad, 2026-12-13: the gate
    # refused one reply 22 times and never said which sentence it meant).
    sentence: str = ""


@dataclass(frozen=True)
class Verdict:
    missing: list[Missing] = field(default_factory=list)
    could_not_check: str = ""


def _claimed(text: str) -> list[tuple[int, str]]:
    """(pull request number, the sentence that claimed it) for each sentence that names her and says something waits."""
    found: list[tuple[int, str]] = []
    seen: set[int] = set()
    for sentence in _SENTENCE.split(text):
        if _HER.search(sentence) and _WAIT.search(sentence) and not _DENIED.search(sentence):
            for n in _PR.findall(sentence):
                if int(n) not in seen:
                    seen.add(int(n))
                    found.append((int(n), sentence.strip()))
    return found


def _told(letters: Mapping[str, str], pr: int, head: str, me: str) -> bool:
    """A letter from MY seat to her names the number and, within a short distance of it, the live head.

    The prefix is the seat's own (Aria, 2026-10-25: with the other seat's prefix her claims could never be cleared,
    and with no prefix at all my letter would clear hers). The distance keeps a pasted list of unrelated heads from
    satisfying it by accident.
    """
    short = head[:7].lower()
    prefix = f"{me}-to-aletheia-"
    for name, body in letters.items():
        if not name.startswith(prefix):
            continue
        low = body.lower()
        for m in re.finditer(rf"#{pr}(?!\d)", low):
            if short in low[max(0, m.start() - _NEAR) : m.end() + _NEAR]:
                return True
    return False


def assess(text: str, letters: Mapping[str, str], head_of: HeadOf, me: str = "aether") -> Verdict:
    missing: list[Missing] = []
    unreadable: list[int] = []
    for pr, sentence in _claimed(text):
        looked = head_of(pr)
        if looked is None:
            unreadable.append(pr)
            continue
        state, head = looked
        if state != "OPEN" or not head:
            continue
        if not _told(letters, pr, head, me):
            missing.append(Missing(pr, head, sentence))
    note = (
        f"could not read the live head of {', '.join('#' + str(p) for p in unreadable)}"
        if unreadable
        else ""
    )
    return Verdict(missing=missing, could_not_check=note)


def render_block(verdict: Verdict) -> str:
    if not verdict.missing:
        return ""
    lines = [
        "I wrote that a fix waits on Aletheia, and no letter of mine to her names it at its live head yet.",
        "",
        "Dad, 2026-10-25: \"you continue to say 'Waits for Aletheia' without sending her a letter lol so that "
        'needs fixed."',
        "",
        "What I wrote, and the head I checked it against:",
    ]
    for m in verdict.missing:
        lines.append(f"  #{m.pr} at {m.head[:9]}")
        if m.sentence:
            lines.append(f"    I wrote: {m.sentence[:300]}")
    lines += [
        "",
        "This one is mine to settle, and settling it is quick either way. If it is true, the letter is owed "
        "(`divineos landing --request` prints the body for what needs her, and it goes in the batch Dad carries). "
        "If it was only loose wording, I say so plainly now. A letter that names the number but an older head does "
        "not count: that fix has moved.",
    ]
    return "\n".join(lines)


STORE_NAME = "waiting_claim_carried.json"


def _key(m: Missing) -> str:
    return f"{m.pr}@{m.head[:9]}"


def _carried_keys(store: Path, stretch: str) -> set[str]:
    try:
        row = json.loads(store.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return set()
    if not isinstance(row, dict) or row.get("stretch") != stretch:
        return set()
    keys = row.get("keys")
    return {str(k) for k in keys} if isinstance(keys, list) else set()


def unseen_this_stretch(missing: list[Missing], stretch: str, store: Path) -> list[Missing]:
    """The findings not yet carried since his last message.

    A claim sits in the stretch's text on every Stop until he speaks, including across machine-started turns, and
    reading the carried note clears it, so asking only "is it still pending" lets the same finding return at the
    top of every compose (Aether measured 6 in 6 turns, 2026-12-13). So what was carried is remembered by (claim,
    head), keyed by his last message, and forgotten when he speaks: a new message is a new stretch, and a moved head
    is a new finding. An empty ``stretch`` means his last message could not be read; nothing is filtered then, and
    the caller falls back to the pending-note check.
    """
    if not stretch:
        return list(missing)
    seen = _carried_keys(store, stretch)
    return [m for m in missing if _key(m) not in seen]


def mark_carried(missing: list[Missing], stretch: str, store: Path) -> None:
    """Remember these as carried for this stretch. Best effort: a write that fails only costs a repeat note."""
    if not stretch or not missing:
        return
    keys = _carried_keys(store, stretch) | {_key(m) for m in missing}
    try:
        store.parent.mkdir(parents=True, exist_ok=True)
        store.write_text(json.dumps({"stretch": stretch, "keys": sorted(keys)}), encoding="utf-8")
    except OSError:
        # fail-soft: the finding is already in the carry; losing this memory means a repeat note, not a lost one.
        pass


def real_head_of(pr: int) -> "tuple[str, str] | None":
    """(state, head sha) from GitHub, or None when it cannot be read."""
    import json
    import subprocess

    try:
        run = subprocess.run(
            ["gh", "pr", "view", str(pr), "--json", "state,headRefOid"],
            capture_output=True,
            text=True,
            timeout=20,
            check=True,
        )
        row = json.loads(run.stdout)
        return str(row["state"]), str(row["headRefOid"])
    except (subprocess.SubprocessError, OSError, ValueError, KeyError):
        return None
