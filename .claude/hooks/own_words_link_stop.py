"""Stop hook, now a thin door: when a reply ends, search MY words against the memory link and hand back what bears on them.

Dad, 2026-11-06 and 2026-11-10: the link must fire off our own words, "otherwise its not memory its just a
RAG with tags." The logic lives in core/own_words_stop.py (`run_for_stop`) so a test can argue with it.

One hand-back per reply (stop_hook_active), and each memory is handed back once per session, so it cannot
loop. If it breaks it says so on stderr; it never passes quietly and never blocks on its own failure.

2026-11-17: the router calls the same function as a surface and this file is not registered in settings.json any
more; it stays so it still runs by hand: `echo '{...}' | python own_words_link_stop.py`.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> int:
    sys.path.insert(0, str(HERE.parents[1] / "src"))
    from divineos.core.own_words_stop import run_for_stop

    data = json.loads(sys.stdin.read() or "{}")
    for problem in run_for_stop(data):
        print(f"  {problem}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # loud, never silent
        print(f"own_words_link_stop broke: {type(exc).__name__}: {exc}", file=sys.stderr)
        sys.exit(0)
