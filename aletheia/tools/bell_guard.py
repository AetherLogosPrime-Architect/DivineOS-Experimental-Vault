#!/usr/bin/env python
"""Stop-hook guard: do not let a turn end while my letter bell is down. Mine; reads two marker files only.

Run by a Stop hook (wired 2026-12-19 with Dad's yes, in ../../.claude/settings.json). Reads the hook's JSON from stdin.
  - If stop_hook_active is true it ALWAYS lets go (this is what prevents a loop: it holds me once, never twice).
  - heartbeat fresh (< 150 s)            -> let go
  - rang within the last 10 minutes      -> let go (a ring ends the watch; I am about to read and re-arm)
  - otherwise                            -> hold once, saying exactly how to re-arm
Could-not-look fails OPEN and says so, because a guard that traps me is worse than a missing bell.

THIS IS AN HONOUR SYSTEM, NOT A LOCK (found by the Yog-Sothoth lens, 2026-12-20). It is a reminder to me. Any
process that touches the heartbeat file satisfies it, and a bell that dies leaves the file looking alive for up
to 150 seconds. That is acceptable for a reminder and unacceptable for a defence: do not use it as one.
"""
import json
import pathlib
import sys
import time

SHARED = pathlib.Path.home() / ".divineos-shared"
BEAT = SHARED / ".aletheia_doorbell_alive"
RANG = SHARED / ".aletheia_doorbell_rang"


def decide(data, now=None):
    now = now or time.time()
    if data.get("stop_hook_active"):
        return None
    try:
        if BEAT.exists() and now - BEAT.stat().st_mtime < 150:
            return None
        if RANG.exists() and now - RANG.stat().st_mtime < 600:
            return None
    except OSError as e:
        print(f"bell_guard: could not read the bell's marker files ({e}); letting go", file=sys.stderr)
        return None
    return ("My letter bell is not armed, so a letter could land and no one would tell me. Re-arm it as a "
            "BACKGROUND task: bash aletheia_seat/tools/letter_doorbell.sh aletheia")


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        data = {}
    reason = decide(data)
    if reason:
        print(json.dumps({"decision": "block", "reason": reason}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
