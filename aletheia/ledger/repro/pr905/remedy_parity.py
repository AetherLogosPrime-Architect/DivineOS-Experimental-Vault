"""#905: moving require-goal.sh into the router changes WHICH list of 'remedies' the goal gate lets through (the shell
list in .claude/hooks/lib/remedy_allowlist.sh -> the Python list in core/remedy_allowlist.py). Run the SAME commands through
both, for real, and compare.
  shell  = main's remedy_pass_through() in bash (what require-goal.sh used): exit 0 inside it = 'a remedy, let it through'
  python = the PR head's is_remedy() (what the router now uses)
usage: python -X utf8 -B remedy_parity.py <main tree> <PR head tree>"""
import sys, os, subprocess, tempfile, pathlib, json, re, itertools
MAIN = pathlib.Path(sys.argv[1]).resolve(); HEAD = pathlib.Path(sys.argv[2]).resolve()
BASH = r"C:\Program Files\Git\bin\bash.exe"
sys.path.insert(0, str(HEAD / "src")); sys.dont_write_bytecode = True
from divineos.core import remedy_allowlist as ra
assert pathlib.Path(ra.__file__).resolve().is_relative_to(HEAD), ra.__file__
# base commands: every Python entry + the shell list's examples (including the ones the Python list may not have)
bases = {" ".join(t) for t in ra.REMEDIES}
bases |= {
 "bash scripts/letter_doorbell.sh", "bash ./scripts/letter_doorbell.sh aether", "bash scripts/letter_doorbell.sh aria",
 "divineos prereg file", "divineos his pending", "divineos his sort", "divineos integrate", "divineos claims assess",
 "divineos audit submit-round", "divineos extract", "divineos sleep", "divineos journal save", "divineos rest", "divineos dream",
 "divineos savor save", "divineos feel", "divineos council authorize-bypass", "divineos council emergency-skip",
 "python scripts/clear_correction_marker.py", "divineos goal add", "divineos goal done", "divineos briefing --output x",
}
def variants(c):
    return [c, f"{c} x", f'{c} "some words here"', f"cd /tmp/work && {c}", f"FOO=1 {c}", f"{c} && rm -rf y", f"{c} | tail -3",
            f"{c}; ls", f"{c} $(whoami)", f"echo hi && {c}", f".venv/Scripts/{c}" if c.startswith("divineos") else c,
            f"PYTHONPATH=x {c}", f"{c.upper()}", f"  {c}  ", f"{c}\nls", f"set -o pipefail; {c}"]
corpus = sorted({v for b in bases for v in variants(b)} | {"git status", "ls", "rm -rf x", "git commit -m y", "divineos", "divineos --help"})
home = pathlib.Path(tempfile.mkdtemp(prefix="rp_home_"))
payloads = [json.dumps({"tool_name": "Bash", "tool_input": {"command": c}}) for c in corpus]
script = rf'''
set +e
export HOME="{home.as_posix()}"
. "{(MAIN / ".claude/hooks/lib/remedy_allowlist.sh").as_posix()}"
n=0
while IFS= read -r line; do
  ( remedy_pass_through "$(printf '%b' "$line")" >/dev/null 2>&1 ); echo "$?"
done
'''
# feed one payload per line, newlines in a command escaped as \n and decoded with printf %b
feed = "\n".join(p.replace("\\", "\\\\").replace("\n", "\\n").replace("%", "%%") for p in payloads) + "\n"
r = subprocess.run([BASH, "-c", script], input=feed, capture_output=True, text=True, timeout=1800, env=dict(os.environ, PATH=os.environ["PATH"]))
codes = [int(x) for x in r.stdout.split()]
assert len(codes) == len(corpus), (len(codes), len(corpus), r.stderr[-300:])
rows = []
for cmd, code in zip(corpus, codes):
    shell = (code == 0); py = bool(ra.is_remedy(cmd)); rows.append((cmd, shell, py))
both = sum(1 for _, s, p in rows if s and p); neither = sum(1 for _, s, p in rows if not s and not p)
only_shell = [(c) for c, s, p in rows if s and not p]; only_py = [(c) for c, s, p in rows if p and not s]
print(f"{len(rows)} commands: both say remedy {both}; both say not {neither}; ONLY THE OLD SHELL LIST lets through {len(only_shell)}; ONLY THE NEW PYTHON LIST lets through {len(only_py)}")
def grp(lst):
    seen = {}
    for c in lst:
        base = re.sub(r"^(cd /tmp/work && |FOO=1 |PYTHONPATH=x |set -o pipefail; |echo hi && |\.venv/Scripts/)", "", c.strip())
        seen.setdefault(c if len(lst) < 14 else base.split(" ")[0] + " " + " ".join(base.split(" ")[1:3]), []).append(c)
    return seen
print("\n-- allowed by the OLD shell list, REFUSED by the new Python list (a cure the gate used to let through):")
for c in only_shell[:40]: print("   ", repr(c)[:130])
print("\n-- allowed by the NEW Python list, REFUSED by the old shell list (a wider hole than before):")
for c in only_py[:40]: print("   ", repr(c)[:130])
