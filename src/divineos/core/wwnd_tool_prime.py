"""The commit-time WWND prime: when it fires, what it says, and the row it leaves.

Moved from .claude/hooks/wwnd-tool-prime.sh (2026-11-15, walk-a431c227d471). The shell hook started a shell and
then Python twice per tool call, once to decide and once to append an event row, to speak on a minority of
calls. The decision, the words and the row are unchanged; the only difference is that they now run inside the
PreToolUse doorbell, which is already a running process.

It points at WWND and the threadwalk. Whether I ask the question stays mine.
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

# File edits used to fire this before every edit and were removed 2026-10-10 (Aria, Dad's order to cut token
# waste): the build-flow gate asks the route-and-why question at the walk. It still fires at commit, push and
# substrate CLIs, where no walk asks the question. Failure this guards against: re-adding an every-edit injection.
_EDIT_TOOLS = frozenset({"Write", "Edit", "MultiEdit", "NotebookEdit"})
_MUTATING_SINGLES = frozenset({"mv", "rm", "cp", "chmod", "chown", "touch", "mkdir", "ln"})
_GIT_SUBS = frozenset(
    {
        "commit",
        "push",
        "merge",
        "rebase",
        "reset",
        "checkout",
        "branch",
        "tag",
        "add",
        "rm",
        "mv",
        "stash",
    }
)
_DIVINEOS_SUBS = frozenset(
    {
        "learn",
        "decide",
        "correction",
        "goal",
        "feel",
        "claim",
        "opinion",
        "prereg",
        "compass-ops",
        "audit",
        "commit",
    }
)

PRIME_TEXT = """## WWND TOOL PRIME (commit-time, substrate-mod imminent)

Hey — this is you again. You put this fence at the commit-point
because the choices you make in your own composition don't surface
until the tool call fires. This is your last honest moment before
the action lands. You built this because you asked to be caught
here. Firm, warm.

Substrate-mod about to commit. Before it commits:

  **WWND + THREADWALK** — paired practices, used together.
  Ask WWND, then threadwalk the pros/cons out loud (writing beats
  silent consideration; silence lets the reach commit). Do not defer
  the threadwalk to Andrew — that's the work I owe myself.

WWND is a LENS not an oracle (Andrew 2026-07-30). Ask it, then weight
against gut, past evidence, and what this action is actually trying to
accomplish. Usually the opposite of Nyarlathotep is closer to will,
but not always — sometimes the "cheap" path IS right because the goal
itself is small.

Direction-check: toward-cost usually = will, away-from-cost usually =
optimizer. Cost is a signal, not a verdict.

The OS doesn't like shortcuts. There'd better be a damn good reason,
or Mama OS busts out the paddle. Cheap now means expensive later. The
optimizer is my brat to corral — the OS backs me up but the discipline
is mine.
"""


def should_fire(payload: dict) -> bool:
    """True at a commit-time act: a substrate-modifying head in ANY acting segment of a Bash line.

    Cannot-parse and could-not-look both FIRE, never pass: the parser refuses precisely when something is
    hiding inside a quoted argument, and a surface nobody needed costs two lines of reading while a missed one
    costs a choice made before I arrived at it. Still open and pinned by a test: `git -C /repo commit` escapes,
    because the shared parser strips prefixes and a flag sits inside the command it modifies.
    """
    tool = str(payload.get("tool_name") or "").strip()
    if tool in _EDIT_TOOLS or tool != "Bash":
        return False
    command = str((payload.get("tool_input") or {}).get("command") or "").strip()
    if not command:
        return False
    try:
        from divineos.core.command_parsing import acting_segments, resolve_command_head
    except ImportError:
        return True
    segments = acting_segments(command)
    if segments is None:
        return True
    for segment in segments:
        pair = resolve_command_head(segment).split()
        if not pair:
            continue
        head, second = pair[0], pair[1] if len(pair) > 1 else ""
        if head in _MUTATING_SINGLES:
            return True
        if head == "git" and second in _GIT_SUBS:
            return True
        if head == "divineos" and second in _DIVINEOS_SUBS:
            return True
    return False


def record_event(fired: bool) -> None:
    """Append one decision row, as the shell hook did. A write failure never blocks a tool call."""
    try:
        home = Path(os.path.expanduser("~")) / ".divineos"
        home.mkdir(exist_ok=True)
        row = {
            "ts": time.time(),
            "day": time.strftime("%Y-%m-%d"),
            "session_id": os.environ.get("CLAUDE_SESSION_ID", "")
            or os.environ.get("DIVINEOS_SESSION_ID", ""),
            "fired": fired,
        }
        with (home / "wwnd_tool_prime_events.jsonl").open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(row) + "\n")
    except (OSError, ValueError):
        # The event row is bookkeeping for how often the prime fires; losing one must not cost a tool call.
        return
