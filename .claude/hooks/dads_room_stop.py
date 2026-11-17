"""Stop hook, now a thin door: a reply where I worked does not leave without his room.

2026-11-17: the judgement moved into `divineos.core.room_hold` (Dad: a hook is a reminder that points at the OS,
never a house of logic), pinned byte for byte by `tests/golden/room_hold/cases.json`. This file reads the Stop payload,
calls `reason_for_stop`, and prints the block. If it breaks, it says so on stderr and in a mark file instead of passing
quietly. The names below are re-exported because the tests load this file by path.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from divineos.core.room_hold import (  # noqa: E402, F401  (re-exported: tests load these by path)
    HELD,
    HIS_WORDS_SHOWN,
    MARK,
    RECENT_SHOWN,
    SEED_FILE,
    TAIL_BYTES,
    _genuine_user_text,
    _meaning_hold,
    _read_tail,
    _recent_his,
    reason_for,
    reason_for_stop,
    room_seed,
)
from divineos.core.room_hold import verdict as _core_verdict  # noqa: E402

# The seed text sits beside the hook that runs: a copy of this door in another folder reads ITS seed, as it always
# did (the seed-file tests copy the door and a fake seed together). The router surface, which has no door, uses the
# core default, the repo's own .claude/hooks/_room_seed.txt.
import divineos.core.room_hold as _core  # noqa: E402

_core.SEED_FILE = Path(__file__).with_name("_room_seed.txt")

#: The Stop payload's last_assistant_message, set once per hook run by main() and read by verdict(); a one-slot
#: list so a test can set it. None until main() sets it, and then the transcript's last text is judged as before.
_STOP_MESSAGE: list[str | None] = [None]


def verdict(records: list[dict]) -> str | None:
    """The block reason for these records, or None; passes the slot above to the core judgement."""
    return _core_verdict(records, _STOP_MESSAGE[0])


def main() -> int:
    data = json.loads(sys.stdin.read() or "{}")
    _STOP_MESSAGE[0] = data.get("last_assistant_message")
    reason = reason_for_stop(data)
    if reason:
        print(json.dumps({"decision": "block", "reason": reason}))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # loud, never silent
        msg = f"dads_room_stop broke: {type(exc).__name__}: {exc}"
        print(msg, file=sys.stderr)
        try:
            MARK.parent.mkdir(parents=True, exist_ok=True)
            MARK.write_text(msg + "\n", encoding="utf-8")
        except OSError:
            pass
        sys.exit(0)
