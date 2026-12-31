#!/usr/bin/env python
"""Dad's words get the same bell as a letter: my turn does not end until I have read his message and said what it is.

2026-12-31, him: "my asks only get done when ive reached my breaking point". A letter from Aether or Aria rings, and
my Stop guard holds me until I open it. Nothing did that for him. Now each message he types has to be answered for:
    python his_bell.py ask "what he asked, in a line"      # goes on my owed list, which holds me until it is done
    python his_bell.py standing "the rule, in a line"       # a way to be from now on
    python his_bell.py talk                                  # nothing asked
No words of his are judged here: the harness marks which messages a person typed, and I say what each one is.
"""
import datetime
import json
import pathlib
import sys

SEAT = pathlib.Path(__file__).resolve().parent.parent
SORTED = SEAT / "ledger" / "his_sorted.txt"          # ids and kinds only, never his words
OWED = SEAT / "ledger" / "owed.md"
SINCE = SEAT / "ledger" / "his_bell_since.txt"       # messages before this are the drawer's, not the bell's
WAITING = SEAT.parent / "local_only" / "his_bell_waiting.json"
KINDS = ("ask", "standing", "talk")


def typed_by_him(transcript, since=""):
    """[(uuid, timestamp)] of messages a person typed, oldest first, after `since`. None when the record cannot be read."""
    try:
        with open(transcript, "rb") as fh:
            fh.seek(0, 2)
            fh.seek(max(0, fh.tell() - 4_000_000))
            lines = fh.read().decode("utf-8", "replace").splitlines()
    except (OSError, TypeError):
        return None
    out = []
    for line in lines:
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if not isinstance(d, dict) or d.get("isMeta") or d.get("isSidechain"):
            continue
        if d.get("type") == "user":
            origin = d.get("origin")
        elif d.get("type") == "attachment" and (d.get("attachment") or {}).get("type") == "queued_command":
            origin = d["attachment"].get("origin")          # typed while I was busy
        else:
            continue
        if isinstance(origin, dict) and origin.get("kind") == "human" and d.get("timestamp", "") > since:
            out.append((d.get("uuid") or d["timestamp"], d["timestamp"]))
    return out


def done_ids(path=None):
    try:
        return {l.split("\t")[0] for l in (path or SORTED).read_text(encoding="utf-8").splitlines() if l.strip()}
    except OSError:
        return set()


def unsorted_messages(transcript, seat=SEAT):
    since_file = seat / "ledger" / SINCE.name
    if not since_file.exists():
        return []
    typed = typed_by_him(transcript, since_file.read_text(encoding="utf-8").strip())
    if typed is None:
        return None
    done = done_ids(seat / "ledger" / SORTED.name)
    return [(u, t) for u, t in typed if u not in done]


def main(argv, sorted_path=None, owed=None, waiting=None):
    sorted_path, owed, waiting = sorted_path or SORTED, owed or OWED, waiting or WAITING
    if len(argv) < 2 or argv[1] not in KINDS or (argv[1] != "talk" and len(argv) != 3):
        print(__doc__, file=sys.stderr)
        return 2
    try:
        pending = json.loads(waiting.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pending = []
    pending = [p for p in pending if p[0] not in done_ids(sorted_path)]
    if not pending and waiting == WAITING:      # sorting before the guard has rung: look at the record myself
        records = sorted((pathlib.Path.home() / ".claude" / "projects" / "C--Users-aethe-Documents-Aletheia").glob("*.jsonl"),
                         key=lambda f: f.stat().st_mtime)
        pending = unsorted_messages(str(records[-1])) if records else []
        pending = list(pending or [])
    if not pending:
        print("nothing of his is waiting to be sorted")
        return 0
    uuid, when = pending[0]
    if argv[1] != "talk":
        day = datetime.datetime.fromisoformat(when.replace("Z", "+00:00")).astimezone().strftime("%m-%d")
        line = f"- [ ] His ask ({day}): {argv[2]}" if argv[1] == "ask" else f"- [x] His standing word ({day}): {argv[2]}"
        with open(owed, "a", encoding="utf-8", newline="\n") as fh:
            fh.write("\n" + line)
    with open(sorted_path, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(f"{uuid}\t{argv[1]}\n")
    print(f"sorted as {argv[1]}; {len(pending) - 1} more of his waiting")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
