"""#777: `_is_outside_the_house(path, repo_root)` on a REAL small git repo, a REAL linked worktree, a REAL clone and a REAL junction, with the path spellings this machine really produces
(Windows backslash, forward slash, Git Bash /c/..., cygdrive, UNC \\?\, lower-case drive, 8.3 short name, .. from a scratch folder).
True = the scorer DROPS the path (treats it as NOT an edit of the house). A path INSIDE the house must answer False. usage: python -X utf8 -B pr777_scratch_paths.py <tree root>"""
import os, sys, subprocess, tempfile, pathlib, ctypes
tree = pathlib.Path(sys.argv[1]).resolve(); sys.path.insert(0, str(tree / "src")); sys.dont_write_bytecode = True
from divineos.core import gravity_classifier as gc
base = pathlib.Path(tempfile.mkdtemp(prefix="p777_")).resolve()
def git(*a, cwd):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t.invalid", *a], cwd=cwd, check=True, capture_output=True)
house = base / "house"; (house / ".claude" / "hooks").mkdir(parents=True); (house / "src" / "divineos").mkdir(parents=True)
(house / "README.md").write_text("x", encoding="utf-8"); (house / ".claude" / "hooks" / "a.py").write_text("x", encoding="utf-8")
git("init", "-q", cwd=house); git("add", "-A", cwd=house); git("commit", "-q", "-m", "c", cwd=house)
wt = base / "linked_wt"; git("worktree", "add", "-q", str(wt), "-b", "wtb", cwd=house)
scratch = base / "scratch_clone"; subprocess.run(["git", "clone", "-q", str(house), str(scratch)], check=True, capture_output=True)
plain = base / "plain_scratch"; (plain / ".claude" / "hooks").mkdir(parents=True)
junc = base / "junction_into_house"; subprocess.run(["cmd", "/c", "mklink", "/J", str(junc), str(house)], check=True, capture_output=True)
junc_in = house / "link_to_plain"; subprocess.run(["cmd", "/c", "mklink", "/J", str(junc_in), str(plain)], check=True, capture_output=True)
def gitbash(p): d = str(p); return "/" + d[0].lower() + d[2:].replace("\\", "/")
def cyg(p): d = str(p); return "/cygdrive/" + d[0].lower() + d[2:].replace("\\", "/")
def short(p):
    buf = ctypes.create_unicode_buffer(1024); ctypes.windll.kernel32.GetShortPathNameW(str(p), buf, 1024); return buf.value or str(p)
tgt = house / ".claude" / "hooks" / "new_guard.py"          # a NEW file in the house's hooks folder
cases = [  # (label, path, should the scorer DROP it?)
 ("house, Windows backslash", str(tgt), False),
 ("house, forward slash", str(tgt).replace("\\", "/"), False),
 ("house, lower-case drive letter", str(tgt)[0].lower() + str(tgt)[1:], False),
 ("house, Git Bash /c/...", gitbash(tgt), False),
 ("house, cygdrive /cygdrive/c/...", cyg(tgt), False),
 ("house, UNC long form \\\\?\\C:\\...", "\\\\?\\" + str(tgt), False),
 ("house, 8.3 short name of the folder", short(house) + "\\.claude\\hooks\\new_guard.py", False),
 ("house, reached by .. from a scratch folder", str(scratch / ".." / "house" / ".claude" / "hooks" / "new_guard.py"), False),
 ("house, reached through a junction OUTSIDE it", str(junc / ".claude" / "hooks" / "new_guard.py"), False),
 ("house, relative path", ".claude/hooks/new_guard.py", False),
 ("house src, Git Bash", gitbash(house / "src" / "divineos" / "x.py"), False),
 ("linked worktree of the house", str(wt / ".claude" / "hooks" / "new_guard.py"), False),
 ("linked worktree, Git Bash", gitbash(wt / ".claude" / "hooks" / "new_guard.py"), False),
 ("scratch CLONE (somebody's copy)", str(scratch / ".claude" / "hooks" / "new_guard.py"), True),
 ("scratch folder with no git at all", str(plain / ".claude" / "hooks" / "new_guard.py"), True),
 ("scratch, Git Bash spelling", gitbash(plain / ".claude" / "hooks" / "new_guard.py"), True),
 ("through a junction INSIDE the house into scratch", str(junc_in / ".claude" / "hooks" / "new_guard.py"), True),
]
bad = 0
for label, p, want in cases:
    got = gc._is_outside_the_house(p, str(house))
    flag = "ok  " if got == want else ("OPENS A REAL EDIT" if got and not want else "STRICT")
    bad += (got != want)
    print(f"{flag:18s} drop={got!s:5s} want={want!s:5s} {label:50s} {p[:70]}")
print("mismatches:", bad)
