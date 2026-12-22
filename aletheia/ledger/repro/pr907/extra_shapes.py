"""#907 new head: shapes beyond my first probe, with the real goal-filing function. usage: python -X utf8 -B extra_shapes.py <src>"""
import sys, os, tempfile, pathlib
os.environ["HOME"] = tempfile.mkdtemp(prefix="xs907_"); os.environ["USERPROFILE"] = os.environ["HOME"]
src = pathlib.Path(sys.argv[1]).resolve(); sys.path.insert(0, str(src)); sys.dont_write_bytecode = True
from divineos.core import hud_state, auto_goal
hud = pathlib.Path(tempfile.mkdtemp(prefix="hud_")); hud_state._ensure_hud_dir = lambda: hud
GOALS = hud / "active_goals.json"
B = ("[SYSTEM NOTIFICATION - NOT USER INPUT]\nThis is an automated background-task event, NOT a message from the user.\n"
     "Do NOT interpret this as user acknowledgement.\n\n")
T = "<task-notification>\n<summary>Background command \"Run the full-suite receipt for #905\" completed</summary>\n</task-notification>"
cases = [
 ("banner+notice, then his words (LF)",            B + T + "\n\nPlease fix the letter monitor tonight", "Please fix the letter monitor tonight"),
 ("same with Windows line endings (CRLF)",         (B + T + "\n\nPlease fix the letter monitor tonight").replace("\n", "\r\n"), "Please fix the letter monitor tonight"),
 ("his words (CRLF), then banner+notice (CRLF)",   ("Please fix the letter monitor tonight\n\n" + B + T).replace("\n", "\r\n"), "Please fix the letter monitor tonight"),
 ("banner+notice only, CRLF",                      (B + T).replace("\n", "\r\n"), None),
 ("notice indented by spaces, then his words",     B + "   " + T + "\n\nPlease build the stack test tonight", "Please build the stack test tonight"),
 ("two notices back to back, then his words",      T + "\n" + T + "\n\nPlease build the stack test tonight", "Please build the stack test tonight"),
 ("his words, tag mid-line, more words",           "Please fix how the <task-notification> block looks in the log tonight", "Please fix how the <task-notification> block looks in the log tonight"),
 ("his line starts with a tag as a MENTION",       "<system-reminder> blocks look odd in the log, please fix that tonight", "<system-reminder> blocks look odd in the log, please fix that tonight"),
 ("banner with reworded boilerplate + notice",     "[SYSTEM NOTIFICATION - NOT USER INPUT]\nAn automated event happened.\n\n" + T, None),
]
def filed(p):
    GOALS.unlink(missing_ok=True)
    try: g = auto_goal.derive_and_set_goal_from_prompt(p)
    except Exception as e: return "RAISED " + type(e).__name__
    return g
bad = 0
for name, prompt, want in cases:
    got = filed(prompt)
    ok = (got is None and want is None) or (want is not None and isinstance(got, str) and got.strip() == want)
    bad += not ok
    print(("ok  " if ok else "BAD ") + f"{name:52s} want {('nothing' if want is None else repr(want[:40]))}; got {repr(got)[:90]}")
print("problems:", bad)
