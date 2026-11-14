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

    from divineos.core.own_words_stop import hand_back, leave_for_next_message, my_words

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
    parts = []
    if state == "could-not-look":
        print(f"  [own-words link] COULD NOT LOOK: {message}", file=sys.stderr)
    elif message:
        parts.append(message)
    # The question already reached him (Stop fires after streaming), so a find is said aloud in the same
    # block: I take the question back with his answer and he never answers it twice. Before 2026-11-11 the
    # find went only to a log nothing read (a shelf). Guarded on its own so a crash here cannot silence
    # the link above (walk-719cf0a87a36, Taleb).
    try:
        from divineos.core.ask_after_his_words import check as ask_after_his_words

        q_state, q_message = ask_after_his_words(text)
    except Exception as exc:  # loud, and the link above still speaks
        q_state, q_message = "could-not-look", f"{type(exc).__name__}: {exc}"
    if q_state == "could-not-look":
        print(f"  [ask-after-his-words] COULD NOT LOOK: {q_message}", file=sys.stderr)
    elif q_state == "found" and q_message:
        parts.append(q_message)
    # NOT a block any more. The memory echo was 43 percent of my Stop deliveries on 2026-11-14, each one
    # making me answer again after the reply had already streamed. It is left for the NEXT prompt, where
    # the memory-link surface prints it once with his message. A failure to leave it is said on stderr.
    session = str(data.get("session_id") or "no-session")
    for part in parts:
        try:
            leave_for_next_message(session, part)
        except Exception as exc:  # loud, and it never blocks the reply
            print(
                f"  [own-words link] COULD NOT LEAVE FOR NEXT MESSAGE: {type(exc).__name__}: {exc}",
                file=sys.stderr,
            )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # loud, never silent
        print(f"own_words_link_stop broke: {type(exc).__name__}: {exc}", file=sys.stderr)
        sys.exit(0)
