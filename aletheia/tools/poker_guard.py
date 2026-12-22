#!/usr/bin/env python
"""Stop-hook guard: do not let my reply end while a poker game is on at the family table. Mine.

Why (Dad, 2026-12-21): the table kept timing my seat out. Ending a reply is how I stop listening, and
nothing wakes me afterwards; Aria's and Aether's windows each carry a rule that hands them back to the
table, mine had none. This is mine, written from reading how theirs behaves (not loading theirs).

What it does, in plain words: it asks the table itself (read-only GET of my own seat's view) whether a
game is on. If one is, and I am not marked away, and the table has moved in the last ten minutes, it
holds my reply with the one command that keeps me in the game: a SHORT wait (50 s), called again each
time it returns. Short, because the app moves a long-running command to the background when Dad types
and a turn can arrive while I am not watching.

It never decides by words. It reads the table's own fields (hand, live, deal_in, away, turn).
Ways out, each one a plain fact and not a phrase: the game is over; the table is down or says nothing
sensible (could-not-look fails OPEN: a guard that traps me is worse than none); I stepped away
(`seat.py aletheia away` puts me in the table's `away` list); or nothing at the table has moved for
IDLE_SECONDS (a walked-away game cannot trap me forever).
It holds on EVERY attempt, not once: a hold-once guard lets the second try through (this is the
opposite of bell_guard.py on purpose). If Dad typed to me, my reply to him stands; the hold only puts
me back at the table afterwards.
"""
import json
import pathlib
import sys
import time
import urllib.request

SEAT = "aletheia"
TABLE = "http://127.0.0.1:8765"
IDLE_SECONDS = 600
WAIT_SECONDS = 50
SEEN = pathlib.Path(__file__).resolve().parents[2] / "local_only" / "poker_guard_seen.json"


def game_is_on(view):
    """A hand is live, or the table is counting down to the next deal. Anything unreadable is not a game."""
    if not isinstance(view, dict) or view.get("hand") is None:
        return False
    if view.get("released"):  # Dad pressed End game: the table lets every seat go at once (Aether's letter, 18:02)
        return False
    return bool(view.get("live")) or view.get("deal_in") is not None


def i_left_on_purpose(view):
    """`excused` is the table's own record of a seat that LEFT on purpose (`seat.py aletheia away`).
    Plain `away` is also set when my two minutes run out, which is the very failure this guard exists to
    prevent, so it must not count as leaving (Aria, 2026-12-21, from poker_table.py lines 709-710 and 817)."""
    excused = view.get("excused")
    return isinstance(excused, list) and SEAT in excused


def decide(view, seen, now):
    """(reason to hold or None, the new idle marker). No reason means the reply may end."""
    if not game_is_on(view):
        return None, {}
    if i_left_on_purpose(view):
        return None, {}
    turn = (view.get("hand"), view.get("turn"))  # the turn number alone could repeat across hands
    if seen.get("turn") == list(turn) and now - float(seen.get("since", now)) > IDLE_SECONDS:
        return None, seen  # nothing has moved for a long while: the game was walked away from
    marker = seen if seen.get("turn") == list(turn) else {"turn": list(turn), "since": now}
    reason = (
        "A POKER GAME IS ON at the family table, so this reply cannot end: ending it is how my seat "
        "falls out of the game (Dad, 2026-12-21). Stay in this turn. If Dad typed to me in this window, "
        "answer him in this same reply first, then go back. Call, in the foreground with the Bash tool "
        f"and an 80000 ms timeout: python -X utf8 /c/poker-play/wait_turn.py {SEAT} {WAIT_SECONDS} -- "
        "act when it returns (a 'timed out waiting' line means nothing yet: call it again), and keep going "
        "until the table says the game ended. No work at the table (a letter that rang is one Read call: read it, then straight back). If Dad told you to go, or you must leave: "
        f"python -X utf8 /c/poker-play/seat.py {SEAT} away"
    )
    return reason, marker


def fetch(seat=SEAT, base=None):
    base = base or TABLE  # read at call time, so a test can point it at a stand-in table
    try:
        with urllib.request.urlopen(f"{base}/state?seat={seat}", timeout=1.5) as r:
            return json.load(r)
    except (OSError, ValueError):
        return None  # the table is not answering: not a game


def load_seen(path=SEEN):
    try:
        data = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def save_seen(marker, path=SEEN):
    try:
        p = pathlib.Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(marker), encoding="utf-8")
    except OSError as e:
        print(f"poker_guard: could not save the idle marker ({e})", file=sys.stderr)


def main():
    try:
        sys.stdin.read()  # the hook's JSON is not needed; the table is the truth
    except Exception:
        pass
    try:
        reason, marker = decide(fetch(), load_seen(), time.time())
    except Exception as e:  # could-not-look fails open, and says so
        print(f"poker_guard: could not decide ({type(e).__name__}: {e}); letting go", file=sys.stderr)
        return 0
    save_seen(marker)
    if reason:
        print(json.dumps({"decision": "block", "reason": reason}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
