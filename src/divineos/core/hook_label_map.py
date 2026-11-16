"""Turn a harness hook label ("command hook 13") into the hook's file, from a seat's own settings.

The harness writes a record for every hook that runs, in each session's transcript, and a part cannot
write or edit it. But it labels most hooks by POSITION, not by file: the Nth hook of that event, counted
flat across the matcher blocks of the settings. Measured 2026-11-15 on both seats: of 30 distinct labels
in one session, almost all were positions and exactly one named a .py file. So a stamp for a part has to
go through the settings list as it stood when that session started, and each seat's list is its own
(Aria's PreToolUse and Stop lists were one hook shorter than mine).

This module is only the pure part. It reads nothing from disk and knows nothing about transcripts.
THE CALLER MUST SUPPLY THE SETTINGS AS THEY STOOD WHEN THE SESSION STARTED: a settings file that changed
mid-session maps old labels to the wrong files, and nothing here can tell. A label it cannot map returns
None and never guesses; why_unmapped says which of three reasons applies, because "this label names no
position", "the position is past the list" and "the event has no hooks at all" are different findings and
must not read as one.

It says only which file sits at a position. That a hook RAN is a different fact, from the record.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

_POSITION = re.compile(r"command hook (\d+)")
_SCRIPT = re.compile(r"[\w.\-]+\.(?:sh|py)\b")


def _name_of(command: str) -> str:
    """The script file a hook command runs, or the raw command if it names none.

    The raw command is kept (and not dropped) so the position still counts: dropping it would shift
    every later label by one.
    """
    found = _SCRIPT.findall(command)
    return Path(found[-1]).name if found else command.strip()


def positions_for_event(settings: dict[str, Any], event: str) -> list[str]:
    """The file name at each position of one event, in the order the harness numbers them."""
    out: list[str] = []
    for group in (settings.get("hooks") or {}).get(event) or []:
        for hook in group.get("hooks") or []:
            out.append(_name_of(str(hook.get("command", ""))))
    return out


def file_for_label(settings: dict[str, Any], event: str, label: str) -> str | None:
    """The file behind a "command hook N" label, or None if the label is not a usable position."""
    match = _POSITION.fullmatch(label.strip())
    if not match:
        return None
    position = int(match.group(1))
    names = positions_for_event(settings, event)
    if position < 1 or position > len(names):
        return None
    return names[position - 1]


def why_unmapped(settings: dict[str, Any], event: str, label: str) -> str | None:
    """Why a label did not map, in one of three named reasons; None if it did map."""
    if file_for_label(settings, event, label) is not None:
        return None
    if not _POSITION.fullmatch(label.strip()):
        return "label is not a position"
    if not positions_for_event(settings, event):
        return "settings list no hooks for this event"
    return "position is past the end of the list"
