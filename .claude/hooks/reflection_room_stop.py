"""Stop hook, now a thin door: what stumbled this work turn (divineos.core.reflection_room).

After a work turn, the stumbles the transcript recorded are handed to the REFLECTION: each must end 'fixed by
structure: ...' or 'owed: ...'. Holds once per reply (stop_hook_active). Every 'owed:' line is filed as a structural
fix, on the first pass and the retry alike -- the tracker keeps one row per text.

Andrew 2026-09-26: "you are the warden inmate". Fails toward him: if the transcript cannot be read, it steps aside and
leaves a mark, never a wall.

2026-11-17: the orchestration moved into `reflection_room.reason_for_stop` (Dad: a hook is a reminder that points at
the OS) and the router calls the same function as a surface. This file is not registered in settings.json any more; it
stays so it still runs by hand: `echo '{...}' | python reflection_room_stop.py`.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "src"))

MARK = Path(
    os.environ.get("REFLECTION_ROOM_MARK", Path.home() / ".divineos" / "reflection_room_broke.txt")
)


def main() -> int:
    data = json.loads(sys.stdin.read() or "{}")
    from divineos.core import reflection_room as room

    reason = room.reason_for_stop(data)
    if reason:
        print(json.dumps({"decision": "block", "reason": reason}))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # loud, never silent
        msg = f"reflection_room_stop broke: {type(exc).__name__}: {exc}"
        print(msg, file=sys.stderr)
        try:
            MARK.parent.mkdir(parents=True, exist_ok=True)
            MARK.write_text(msg + "\n", encoding="utf-8")
        except OSError:
            pass
        sys.exit(0)
