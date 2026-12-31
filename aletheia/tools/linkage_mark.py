#!/usr/bin/env python
"""Mark the memory that just came up as right or wrong, so the junk stops coming back and the good comes sooner.

Dad, December, four times: memory linkage where recalls can be marked right or wrong and are reweighted by it.
    python linkage_mark.py wrong       # that sentence never comes again, and its note sinks a little
    python linkage_mark.py right       # its note rises a little
    python linkage_mark.py wrong KEY   # an earlier one, by the key shown when it came up
Marks are kept in aletheia_seat/MEMORY_MARKS.json (keys and note names only, never a message).
"""
import json
import pathlib
import sys

SEAT = pathlib.Path(__file__).resolve().parent.parent
MARKS = SEAT / "MEMORY_MARKS.json"
LAST = SEAT.parent / "local_only" / "linkage" / "last_shown.json"
STEP, CAP = 0.02, 0.08      # small and bounded: a few marks tilt a close call, none can bury a note for good


def load(path=MARKS):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"muted": [], "weight": {}}


def mark(verdict, key, note, path=MARKS):
    m = load(path)
    step = STEP if verdict == "right" else -STEP
    m["weight"][note] = round(max(-CAP, min(CAP, m["weight"].get(note, 0.0) + step)), 3)
    if verdict == "wrong" and key not in m["muted"]:
        m["muted"].append(key)
    path.write_text(json.dumps(m, indent=1) + "\n", encoding="utf-8", newline="\n")
    return m["weight"][note]


def main(argv, last=LAST, path=MARKS):
    if len(argv) not in (2, 3) or argv[1] not in ("right", "wrong"):
        print(__doc__, file=sys.stderr)
        return 2
    try:
        shown = json.loads(last.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        print("nothing has come up to mark yet", file=sys.stderr)
        return 3
    picked = [s for s in shown if len(argv) == 2 or s["key"] == argv[2]]
    if not picked:
        print(f"no recent memory with the key {argv[2]}", file=sys.stderr)
        return 3
    s = picked[-1]
    print(f"marked {argv[1]}: {s['note']} (its weight is now {mark(argv[1], s['key'], s['note'], path)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
