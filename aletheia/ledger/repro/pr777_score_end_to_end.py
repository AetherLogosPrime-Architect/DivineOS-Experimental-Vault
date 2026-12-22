"""#777 end to end: `score_substrate_modification` (the build-flow door's scorer) on the SAME commands against main's tree and the PR's tree. The 'house' for a tree is the folder holding it.
usage: python -X utf8 -B pr777_score_end_to_end.py <tree root> [label]   (a tree needs a .git folder for the PR's rule to run; an empty folder is enough)"""
import sys, pathlib, tempfile
tree = pathlib.Path(sys.argv[1]).resolve(); sys.path.insert(0, str(tree / "src")); sys.dont_write_bytecode = True
from divineos.core import gravity_classifier as gc
def gb(p): d = str(p); return "/" + d[0].lower() + d[2:].replace("\\", "/")
hooks = tree / ".claude" / "hooks" / "dads_new_guard.py"
scratch = pathlib.Path(tempfile.mkdtemp(prefix="scr777_")) / ".claude" / "hooks"; scratch.mkdir(parents=True)
rows = [
 ("Write to the house's hooks, Windows path", "Write", (str(hooks),), ""),
 ("Write to the house's hooks, forward slashes", "Write", (str(hooks).replace("\\", "/"),), ""),
 ("Write to the house's hooks, Git Bash path", "Write", (gb(hooks),), ""),
 ("Bash redirect into the house's hooks, Windows path", "Bash", (), f"echo x > {str(hooks).replace(chr(92), '/')}"),
 ("Bash redirect into the house's hooks, Git Bash path", "Bash", (), f"echo x > {gb(hooks)}"),
 ("Bash tee into the house's src, Git Bash path", "Bash", (), f"echo x | tee {gb(tree / 'src' / 'divineos' / 'core' / 'x.py')}"),
 ("Write to a scratch hooks folder (the PR's purpose)", "Write", (str(scratch / "dads_room_stop.py"),), ""),
 ("Bash redirect into a scratch hooks folder (the PR's purpose)", "Bash", (), f"echo x > {str(scratch / 'a.py').replace(chr(92), '/')}"),
]
for label, tool, paths, cmd in rows:
    r = gc.score_substrate_modification(tool, paths, cmd)
    print(f"{'GATED' if r.is_high_gravity else 'free ':6s} {label:62s} fired={list(r.features_fired) if hasattr(r,'features_fired') else r}")
