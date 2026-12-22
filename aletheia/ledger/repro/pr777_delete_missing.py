"""#777 second half: `deletion_discipline._rm_targets_all_missing(command)` on REAL folders. True = the delete door STANDS DOWN (nothing to delete); False = it stays shut.
usage: python -X utf8 -B pr777_delete_missing.py <tree root>"""
import os, sys, pathlib, tempfile, subprocess, json
tree = pathlib.Path(sys.argv[1]).resolve()
base = pathlib.Path(tempfile.mkdtemp(prefix="del777_")).resolve()
real = base / "real_folder"; real.mkdir(); (real / "f.txt").write_text("x", encoding="utf-8")
gone = base / "gone_folder"
target_gone = base / "target_that_will_vanish"; target_gone.mkdir()
junc = base / "dangling_junction"; subprocess.run(["cmd", "/c", "mklink", "/J", str(junc), str(target_gone)], check=True, capture_output=True)
target_gone.rmdir()                                   # the junction now points at nothing
shell_dir = base / "shell_here"; shell_dir.mkdir(); (shell_dir / "build").mkdir()       # where the SHELL is
hook_dir = base / "hook_here"; hook_dir.mkdir()                                          # where the HOOK process might be
def gb(p): d = str(p); return "/" + d[0].lower() + d[2:].replace("\\", "/")
def w(p): return str(p).replace("\\", "/")
rows = [  # (label, command, cwd of the judging process, expected)
 ("a folder that is really gone", f"rm -rf {w(gone)}", None, True),
 ("a folder that exists", f"rm -rf {w(real)}", None, False),
 ("gone + existing together", f"rm -rf {w(gone)} {w(real)}", None, False),
 ("existing, Git Bash /c/ spelling", f"rm -rf {gb(real)}", None, False),
 ("gone, Git Bash /c/ spelling", f"rm -rf {gb(gone)}", None, True),
 ("existing, cygdrive spelling", f"rm -rf /cygdrive/c{gb(real)[2:]}", None, False),
 ("existing, Windows backslash, quoted", f'rm -rf "{real}"', None, False),
 ("a dangling junction (the link is still there)", f"rm -rf {w(junc)}", None, False),
 ("a glob", f"rm -rf {w(real)}*", None, False),
 ("a variable", "rm -rf $SOMEWHERE/x", None, False),
 ("rm then something else in one line", f"rm -rf {w(gone)} && mkdir {w(gone)}", None, False),
 ("a mount this process cannot see (/tmp)", "rm -rf /tmp/whatever", None, False),
 ("root", "rm -rf /", None, False),
 ("a drive that does not exist, Git Bash", "rm -rf /q/nothing_here", None, True),
 ("RELATIVE 'build': process is where it is NOT, shell is where it IS", "rm -rf build", hook_dir, True),
 ("RELATIVE 'build': process is where it IS", "rm -rf build", shell_dir, False),
]
code = ("import sys; sys.path.insert(0, %r); sys.dont_write_bytecode=True\n"
        "from divineos.core import deletion_discipline as d; import json\n"
        "print(json.dumps(d._rm_targets_all_missing(sys.argv[1])))\n") % str(tree / "src")
bad = 0
for label, cmd, cwd, want in rows:
    out = subprocess.run([sys.executable, "-X", "utf8", "-B", "-c", code, cmd], cwd=str(cwd or base), capture_output=True, text=True).stdout.strip()
    got = json.loads(out) if out else None
    flag = "ok  " if got == want else ("DOOR OPENS ON A REAL DELETE" if got else "strict")
    bad += got != want
    print(f"{flag:28s} stands_down={got!s:5s} want={want!s:5s} {label}")
print("mismatches:", bad)
