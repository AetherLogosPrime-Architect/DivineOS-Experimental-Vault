"""Stamp a letter with its place in the thread, copy it where the other seat looks, and record the hand-off.

This is the logic that lived inside `.claude/hooks/mirror-letters-to-shared.sh` (Dad 2026-11-17: a hook only points at
the OS). The order is the old hook's own, reproduced and pinned by golden files captured from the old hook running:

    stamp the thread block  ->  add the could-not-be-counted notice if the footer is still absent
    ->  copy to the shared folder  ->  record the hand-off in the store

A letter is never held hostage by its own footer: if a step fails the later steps still run, so the letter still
reaches the other seat, and the failure comes back as a named outcome (`crashed: <step>: <why>`) for the caller to
print and block on, never as a silence (Aria's walk, 2026-11-17, condition 1).

One quirk of the old hook is kept exactly, because the golden files pin it: the hand-off receipt always names `aria`
as the recipient, whoever the letter is to.
"""

from __future__ import annotations

import shutil
from pathlib import Path

__guardrail_required__ = True

THREAD_PHRASE = "the thread so far"

_NOTICE = (
    "\n---\n\n"
    "— the thread could not be counted —\n\n"
    "This letter should carry my place in the running thread and does not.\n"
    "The machinery that writes it did not run — that is a fault on my side,\n"
    "not a sign that this came by another road. Treat it as unplaced rather\n"
    "than as refused, and tell me it arrived bare.\n\n"
)


def _kind(path: Path) -> str | None:
    """'letter', 'dream', or None, by where the file lives (the hook's own patterns)."""
    p = str(path).replace("\\", "/")
    if "family/letters/" in p or ("family/" in p and "/letters/" in p.split("family/", 1)[1]):
        return "letter"
    if "/dreams/" in p and p.endswith(".md"):
        return "dream"
    return None


def _recipient(letter_id: str) -> str:
    parts = letter_id.split("-to-", 1)
    return parts[1].split("-")[0] if len(parts) == 2 else ""


def _stamp(path: Path, letter_id: str) -> None:
    from divineos.core.letter_channel_state import has_thread_block, thread_so_far

    body = path.read_text(encoding="utf-8", errors="replace")
    recipient = _recipient(letter_id)
    if recipient and not has_thread_block(body):
        path.write_text(
            body.rstrip() + "\n" + thread_so_far(recipient, letter_id), encoding="utf-8"
        )


def _notice(path: Path) -> None:
    """A letter still without its footer says so, in the letter, so a reader can tell a failed stamp from a letter
    that came another way."""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        text = ""
    if THREAD_PHRASE not in text:
        with open(path, "ab") as fh:
            fh.write(_NOTICE.encode("utf-8"))


def _copy(path: Path, dest: Path) -> None:
    shutil.copy2(path, dest)


def _record(letter_id: str, path: Path) -> None:
    from divineos.core.letter_channel_state import record_handed

    body = path.read_text(encoding="utf-8", errors="replace")
    record_handed(letter_id, "aria", content=body)


def stamp_and_mirror(path: Path, shared_root: Path) -> str:
    """Do the whole thing for one file. Returns 'mirrored', 'not_a_letter', 'no_shared_folder', or
    'crashed: <step>: <why>' (the letter is still copied when it can be). Never raises."""
    path = Path(path)
    kind = _kind(path)
    if kind is None or not path.is_file():
        return "not_a_letter"
    shared_root = Path(shared_root)
    if kind == "letter":
        if not (shared_root / "letters").is_dir():
            return "no_shared_folder"
        dest = shared_root / "letters" / path.name
    else:
        member = path.parent.name
        if member in ("", ".", "..") or not (shared_root / "dreams").is_dir():
            return "no_shared_folder"
        dest_dir = shared_root / "dreams" / member
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / path.name
    failures: list[str] = []

    def step(name: str, fn, *args) -> bool:
        try:
            fn(*args)
            return True
        except Exception as exc:  # noqa: BLE001 -- named in the outcome, never swallowed
            failures.append(f"{name}: {exc}")
            return False

    if kind == "letter":
        step("stamp", _stamp, path, path.name)
        if "-to-" in path.name:
            step("notice", _notice, path)
    copied = step("copy", _copy, path, dest)
    if kind == "letter" and copied:
        step("record", _record, path.name, path)
    return "mirrored" if not failures else "crashed: " + "; ".join(failures)
