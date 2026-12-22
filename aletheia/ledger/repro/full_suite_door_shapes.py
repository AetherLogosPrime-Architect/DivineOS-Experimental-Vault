"""The full-suite door (`full_suite_by_hand.decide`) on main: shapes a second reader reported as ALLOWED in #820 (round 4, #810 finding 1, 2026-11-03).
usage: python -X utf8 -B full_suite_door_shapes.py <tree root> [repo folder = the house]"""
import sys, pathlib
root = pathlib.Path(sys.argv[1]).resolve(); sys.path.insert(0, str(root / "src")); sys.dont_write_bytecode = True
from divineos.core import full_suite_by_hand as door
repo = pathlib.Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else root
cmds = [
 ("a plain full run", "pytest -q"),
 ("a plain full run on tests", "python -m pytest tests -q"),
 ("arithmetic first, then a full run", "echo $((1+2)); pytest -q"),
 ("shift arithmetic, then a full run", "echo $((1<<2)); pytest -q"),
 ("arithmetic, &&, then a full run on tests/", "echo $((2)) && pytest tests/"),
 ("heredoc, then a real full run", "cat <<EOF\nx\nEOF\npytest"),
 ("one test file (allowed on purpose)", "pytest tests/test_one.py -q"),
 ("a quoted word pytest (allowed on purpose)", "echo 'run pytest later'"),
]
for name, c in cmds:
    got = door.decide(c, repo)
    print(f"{'REFUSED' if got else 'ALLOWED':8s} {name:44s} {c!r}")
