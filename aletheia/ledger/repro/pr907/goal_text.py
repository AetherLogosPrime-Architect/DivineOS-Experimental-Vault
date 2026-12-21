"""#907: the COMPLETE text filed as his goal for mixed messages. usage: python -X utf8 -B goal_text.py <src>"""
import sys, os, tempfile, pathlib, json, importlib.util
os.environ["HOME"] = tempfile.mkdtemp(prefix="gt907_"); os.environ["USERPROFILE"] = os.environ["HOME"]
src = pathlib.Path(sys.argv[1]).resolve(); sys.path.insert(0, str(src)); sys.dont_write_bytecode = True
from divineos.core import hud_state, auto_goal
hud = pathlib.Path(tempfile.mkdtemp(prefix="hud_")); hud_state._ensure_hud_dir = lambda: hud
spec = importlib.util.spec_from_file_location("rn", str(pathlib.Path(__file__).parent / "real_notices.py"))
# reuse the sample builders without running the report: exec only the top part
code = (pathlib.Path(__file__).parent / "real_notices.py").read_text(encoding="utf-8").split("def filed(prompt):")[0]
ns = {"__file__": str(pathlib.Path(__file__).parent / "real_notices.py")}; sys.argv = [sys.argv[0], str(src)]; exec(compile(code, "rn", "exec"), ns)
G = ns["GOALS"]
for name, text, want in ns["MIXED"]:
    G.unlink(missing_ok=True); auto_goal.derive_and_set_goal_from_prompt(text)
    gs = json.loads(G.read_text(encoding="utf-8")) if G.exists() else []
    print(f"{name}\n    filed: {gs[0]['text']!r}" if gs else f"{name}\n    filed: (nothing)")
