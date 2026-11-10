"""Stop hook: when a reply ends, search MY words against the memory link and hand back what bears on them.

Dad, 2026-11-06 and 2026-11-10: the link must fire off our own words, "otherwise its not memory its just a
RAG with tags." The logic lives in core/own_words_stop.py so a test can argue with it; this is the thin door.

One hand-back per reply (stop_hook_active), and each memory is handed back once per session, so it cannot
loop. If it breaks it says so on stderr; it never passes quietly and never blocks on its own failure.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> int:
    sys.path.insert(0, str(HERE))
    sys.path.insert(0, str(HERE.parents[1] / "src"))
    from dads_room_stop import _read_tail

    from divineos.core.own_words_stop import hand_back, my_words

    data = json.loads(sys.stdin.read() or "{}")
    if data.get("stop_hook_active") or data.get("agent_id"):
        return 0
    path = data.get("transcript_path") or data.get("transcript")
    if not path:
        return 0
    text = my_words(_read_tail(Path(path)))
    if not text:
        return 0
    state, message = hand_back(text, str(data.get("session_id") or "no-session"))
    if state == "could-not-look":
        print(f"  [own-words link] COULD NOT LOOK: {message}", file=sys.stderr)
    elif message:
        print(json.dumps({"decision": "block", "reason": message}))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # loud, never silent
        print(f"own_words_link_stop broke: {type(exc).__name__}: {exc}", file=sys.stderr)
        sys.exit(0)
