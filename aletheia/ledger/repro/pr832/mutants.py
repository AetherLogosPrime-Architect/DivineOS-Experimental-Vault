"""#832: break each part of the PR-naming pattern in the merged tree; the PR's test file must go red for each."""
import pathlib, shutil, subprocess, os, re
ROOT = pathlib.Path(r"C:/Users/aethe/Documents/Aletheia/local_only/pr832")
VENV = r"C:/Users/aethe/Documents/Aletheia/house_checkout/venv/Scripts/python.exe"
F = "divineos/core/landing_homework.py"
base = (ROOT / "proper/src" / F).read_text(encoding="utf-8")   # "proper" = merged src + the house's tests/conftest.py (per-test database)
M = [
 ("M0 NO CHANGE (control)", None, None),
 ("M1 bare # may be glued to a word before it (issue#7)", 'rf"(?<!\\w)#{pr}(?!\\w)"', 'rf"#{pr}(?!\\w)"'),
 ("M2 the number may start a longer token after # (#7th)", 'rf"(?<!\\w)#{pr}(?!\\w)"', 'rf"(?<!\\w)#{pr}(?!\\d)"'),
 ("M3 after PR the number may start a longer token (PR 7th)", 'rf"|\\b(?:PR|pull[\\s\\-]request){sep}{pr}(?!\\w)"', 'rf"|\\b(?:PR|pull[\\s\\-]request){sep}{pr}(?!\\d)"'),
 ("M4 'pull 5 commits' counts as naming (count nouns not excluded)", 'rf"|\\bpull{sep}{pr}(?!\\w)(?!\\s+{counted}\\b)"', 'rf"|\\bpull{sep}{pr}(?!\\w)"'),
 ("M5 the count exclusion is also applied after PR (PR 7 changes ...)", 'rf"|\\b(?:PR|pull[\\s\\-]request){sep}{pr}(?!\\w)"', 'rf"|\\b(?:PR|pull[\\s\\-]request){sep}{pr}(?!\\w)(?!\\s+{counted}\\b)"'),
 ("M6 'No.' is no longer allowed between PR and the number", 'sep = r"(?:[\\s\\-#:./]|\\bno\\b\\.?)*"', 'sep = r"(?:[\\s\\-#:./])*"'),
 ("M7 '/' and '.' are no longer allowed (pr/7, /pull/7)", 'sep = r"(?:[\\s\\-#:./]|\\bno\\b\\.?)*"', 'sep = r"(?:[\\s\\-#:]|\\bno\\b\\.?)*"'),
 ("M8 'pull-request' hyphen form dropped", "pull[\\s\\-]request", "pull\\s+request"),
 ("M9 matching becomes case-sensitive", "        re.IGNORECASE,\n    )\n\n\ndef rounds_without_tree_line", "        0,\n    )\n\n\ndef rounds_without_tree_line"),
]
for name, old, new in M:
    d = ROOT / "mut_src"
    if d.exists(): shutil.rmtree(d)
    shutil.copytree(ROOT / "proper", d, ignore=shutil.ignore_patterns("__pycache__", "data"))
    if old:
        n = base.count(old)
        if n < 1: print(f"{name}: CANNOT APPLY ({n}x)"); continue
        (d / "src" / F).write_text(base.replace(old, new, 1), encoding="utf-8")
    env = dict(os.environ); env["PYTHONPATH"] = str(d / "src"); env["PYTHONDONTWRITEBYTECODE"] = "1"
    r = subprocess.run([VENV, "-m", "pytest", "tests/test_landing_round_without_tree_line.py", "-q", "-p", "no:cacheprovider", "--no-header"], capture_output=True, text=True, env=env, cwd=str(d), timeout=600)
    summ = [l for l in r.stdout.splitlines() if re.search(r"\b\d+ (passed|failed)", l)]
    print(f"{name:72s} {(summ[-1].strip() if summ else r.stdout[-120:])[:50]}")
