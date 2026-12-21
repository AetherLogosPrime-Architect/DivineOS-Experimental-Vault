"""#899: the side record must notice a change made any other way. Real add_section; real files. usage: python -X utf8 -B tamper.py <src>"""
import sys, tempfile, pathlib, datetime
sys.path.insert(0, sys.argv[1]); sys.dont_write_bytecode = True
from divineos.core import night_letter as nl
day = datetime.date(2026, 12, 22); now = datetime.datetime(2026, 12, 22, 1, 0)
def fresh():
    d = pathlib.Path(tempfile.mkdtemp(prefix="nl_t_")); nl.add_section(d, "aether", "first section body", day=day, now=now); return d, d / nl.letter_name(day)
def alarm_after(mutate):
    d, letter = fresh(); mutate(letter)
    try: return nl.add_section(d, "aria", "second section body", day=day, now=now).alarm
    except Exception as e: return f"RAISED {type(e).__name__}"
cases = [
 ("no tampering (control: must be quiet)", lambda L: None),
 ("text appended by hand at the end", lambda L: L.write_bytes(L.read_bytes() + b"\n\nsomeone typed this\n")),
 ("one byte changed in the middle", lambda L: L.write_bytes(L.read_bytes().replace(b"first", b"FIRST", 1))),
 ("the whole letter rewritten shorter", lambda L: L.write_bytes(L.read_bytes()[:40])),
 ("the side record deleted", lambda L: L.with_name(L.name + ".adds.jsonl").unlink()),
 ("the side record's last line altered", lambda L: (lambda r: r.write_text(r.read_text().replace('"length"', '"length_x"'), encoding="utf-8"))(L.with_name(L.name + ".adds.jsonl"))),
]
for name, fn in cases:
    a = alarm_after(fn)
    print(f"{name:42s} -> {'QUIET (no alarm)' if a is None else str(a)[:150]}")
