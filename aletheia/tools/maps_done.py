"""Write down that tonight's two maps are up, with the page versions the publish gave back (Dad, 2026-12-29).

    python maps_done.py SYSTEM_VERSION CHANGE_VERSION
"""
import pathlib
import sys

import clock

if __name__ == "__main__":
    if len(sys.argv) != 3 or not all("-" in v for v in sys.argv[1:]):
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    path = pathlib.Path(__file__).resolve().parent.parent / "ledger" / "maps_done.txt"
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write(f"{clock.stamp()} PT | system {sys.argv[1]} | change {sys.argv[2]}\n")
    print("recorded")
