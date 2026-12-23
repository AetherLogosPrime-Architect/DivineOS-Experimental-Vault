#!/usr/bin/env python
"""Stop-hook guard: do not let a turn end while my letter bell is down. Mine; reads two marker files only.

Run by a Stop hook (wired 2026-12-19 with Dad's yes, in ../../.claude/settings.json). Reads the hook's JSON from stdin.
  - If stop_hook_active is true it ALWAYS lets go (this is what prevents a loop: it holds me once, never twice).
  - heartbeat fresh (< 150 s)            -> let go
  - rang within the last 10 minutes      -> let go (a ring ends the watch; I am about to read and re-arm)
  - otherwise                            -> hold once, saying exactly how to re-arm
Could-not-look fails OPEN and says so, because a guard that traps me is worse than a missing bell.

SECOND CHECK (2026-12-22, Dad: "idk if your bell is working... you need enforcement for it"): a bell can ring and the
ring never reach me (a detached copy started with `&` rang into /dev/null and marked the letter announced, so a fresh
heartbeat hid it for an hour). So, bell or no bell, a letter addressed to me, written in the last 36 hours, whose exact
file name never appears in the INPUT of one of my own tool calls (a Read of it, a cat of it) is a letter I have not
opened. Held once, naming it. The match is the exact file name, one unique thing. A listing that only printed the
name does not count: a name in a tool RESULT is not a tool call of mine.

THIS IS AN HONOUR SYSTEM, NOT A LOCK (found by the Yog-Sothoth lens, 2026-12-20). It is a reminder to me. Any
process that touches the heartbeat file satisfies it, and a bell that dies leaves the file looking alive for up
to 150 seconds. That is acceptable for a reminder and unacceptable for a defence: do not use it as one.
"""
import json
import pathlib
import sys
import time

LETTERS = None  # set below; tests pass their own folder
WINDOW = 36 * 3600
SHARED = pathlib.Path.home() / ".divineos-shared"
BEAT = SHARED / ".aletheia_doorbell_alive"
RANG = SHARED / ".aletheia_doorbell_rang"


def unopened_letters(letters_dir, transcript_path, now, window=WINDOW):
    """Names of letters to me, newer than `window`, that no tool call of mine has named. None means could not look."""
    try:
        names = [f.name for f in pathlib.Path(letters_dir).glob("*-to-aletheia-*")
                 if now - f.stat().st_mtime < window]
    except OSError:
        return None
    if not names:
        return []
    try:
        left = set(names)
        with open(transcript_path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if '"tool_use"' not in line:
                    continue
                try:
                    entry = json.loads(line)
                except ValueError:
                    continue
                content = (entry.get("message") or {}).get("content")
                if not isinstance(content, list):
                    continue
                for block in content:
                    if isinstance(block, dict) and block.get("type") == "tool_use":
                        blob = json.dumps(block.get("input") or {})
                        left = {n for n in left if n not in blob}
                if not left:
                    break
        return sorted(left)
    except OSError:
        return None


def decide(data, now=None, letters_dir=None):
    now = now or time.time()
    if data.get("stop_hook_active"):
        return None
    tp = data.get("transcript_path")
    if tp:
        unopened = unopened_letters(letters_dir or (SHARED / "letters"), tp, now)
        if unopened is None:
            print("bell_guard: could not check which letters I have opened; letting go of that check", file=sys.stderr)
        elif unopened:
            return ("A letter to me has arrived that none of my tool calls has opened: " + "; ".join(unopened[:3])
                    + (f" (and {len(unopened) - 3} more)" if len(unopened) > 3 else "")
                    + ". Read it now with the Read tool (the file is in ~/.divineos-shared/letters), then re-arm the bell"
                    " as a BACKGROUND task: bash aletheia_seat/tools/letter_doorbell.sh aletheia")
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
