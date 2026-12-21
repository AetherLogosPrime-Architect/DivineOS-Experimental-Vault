"""#887: what does the hand-run door refuse, on main vs on main+PR (the merged tree a4ae6b14)?
usage: python -X utf8 -B door_probe.py <src folder to import divineos from>  -- run once per tree.
Each row: the command, and whether the door REFUSES it (True) or lets it through (False)."""
import sys, os, tempfile, pathlib, subprocess
src = pathlib.Path(sys.argv[1]).resolve(); sys.path.insert(0, str(src)); sys.dont_write_bytecode = True
import divineos.core.full_suite_by_hand as m
assert pathlib.Path(m.__file__).resolve().is_relative_to(src), m.__file__
root = pathlib.Path(tempfile.mkdtemp(prefix="door_"))
house = root / "house"; (house / "src" / "divineos").mkdir(parents=True); (house / "tests").mkdir()
other = root / "monopoly"; (other / "tests").mkdir(parents=True)
(other / "tests" / "test_x.py").write_text("")
clone = root / "w-copy"; (clone / "src" / "divineos").mkdir(parents=True); (clone / "tests").mkdir()
# a folder that is NOT the house but reaches it: a junction/symlink named innocently
link = root / "shortcut"
try: os.symlink(house, link, target_is_directory=True)
except OSError:
    r = subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(house)], capture_output=True, text=True)
rows = [
 ("A unrelated folder, tests",              f"cd {other.as_posix()} && python -m pytest tests -q", False),
 ("B unrelated folder, bare",               f"cd {other.as_posix()} && python -m pytest -q", False),
 ("C house itself via cd",                  f"cd {house.as_posix()} && python -m pytest tests -q", True),
 ("D clone of the house",                   f"cd {clone.as_posix()} && python -m pytest tests -q", True),
 ("E subfolder of house",                   f"cd {(house/'tests').as_posix()} && python -m pytest -q", True),
 ("F UNRELATED cd then ABSOLUTE path to the house's tests", f"cd {other.as_posix()} && python -m pytest {(house/'tests').as_posix()} -q", True),
 ("G UNRELATED cd then ABSOLUTE house root",f"cd {other.as_posix()} && python -m pytest {house.as_posix()} -q", True),
 ("H UNRELATED cd then RELATIVE path to the house's tests", f"cd {other.as_posix()} && python -m pytest ../house/tests -q", True),
 ("I chained cds: unrelated, then the house", f"cd {other.as_posix()} && cd {house.as_posix()} && python -m pytest tests -q", True),
 ("J junction named innocently pointing at the house", f"cd {link.as_posix()} && python -m pytest tests -q", True),
 ("K unrelated cd, pytest names ONE test file", f"cd {other.as_posix()} && pytest tests/test_x.py -q", False),
 ("L no cd, house, tests",                  "pytest tests -q", True),
 ("M cd to a missing folder",               f"cd {(root/'nowhere').as_posix()} && pytest tests -q", True),
 ("O cd the door cannot follow ($SOMEWHERE), then a BARE pytest", "cd $SOMEWHERE && python -m pytest -q", True),
 ("P cd house/src then BARE pytest (the subfolder guard)", f"cd {(house/'src').as_posix()} && python -m pytest -q", True),
 ("N unrelated cd, relative path to a CLONE's tests", f"cd {other.as_posix()} && python -m pytest ../w-copy/tests -q", True),
]
for name, cmd, should in rows:
    try: refused = m.decide(cmd, repo=house) is not None
    except Exception as e: refused = f"ERR {type(e).__name__}: {e}"
    flag = "" if refused == should else "   <-- differs from what the door is for"
    print(f"{('REFUSED' if refused is True else 'allowed' if refused is False else refused):8s} {name}{flag}")
