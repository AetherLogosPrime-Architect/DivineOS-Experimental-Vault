"""Hook entry for the lock after a circle (PreToolUse). See core/after_circle_lock.py.

Reads the harness payload on stdin. When my last reply ended in the room heading and no
message of his has arrived since, a tool call that does work prints the refusal and
exits 2; the shell wrapper turns that into the harness's own refusal. Everything the
sibling door lets through (reading, a note of his words, the listed remedies) is let
through here by the same function, so the two doors never disagree over one call.
Anything that cannot be looked at exits 0 and says so on stderr: a could-not-look is
never read as "no circle is waiting".
"""

from __future__ import annotations

import json
import sys

from divineos.core import after_circle_lock as lock
from divineos.core.his_voice_ends_the_turn import let_through

REFUSE = 2


def _say(message: str) -> None:
    print(f"[after-circle] {message}", file=sys.stderr)


def main() -> int:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except ValueError as exc:
        _say(f"the hook payload did not parse ({exc}); could not look whether a circle is waiting")
        return 0
    if payload.get("agent_id"):
        return 0  # both-empty: a helper I started was not spoken to; my own next call is the one that waits
    tool_name = str(payload.get("tool_name") or "")
    tool_input = payload.get("tool_input") or {}
    path = payload.get("transcript_path")
    if lock.never_gated(tool_name):
        return 0  # PowerShell is the emergency key (Dad, 2026-12-07) and no lock may hold it
    if let_through(tool_name, tool_input, path):
        return 0
    if not path:
        _say("no transcript path in the payload; could not look whether a circle is waiting")
        return 0
    verdict = lock.circle_is_waiting(path)
    if verdict.state == lock.UNREADABLE:
        _say(f"could not read {path}; could not look whether a circle is waiting")
        return 0
    if verdict.state != lock.LOCKED:
        return 0
    sys.stdout.write(lock.refusal())
    return REFUSE


if __name__ == "__main__":
    sys.exit(main())
