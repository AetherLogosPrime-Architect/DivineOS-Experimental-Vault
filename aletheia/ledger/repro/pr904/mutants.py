"""#904: break each guard in the merged push_detection.py; the PR's own new tests must go red."""
import pathlib, shutil, subprocess, os, re
ROOT = pathlib.Path(r"C:/Users/aethe/Documents/Aletheia/local_only/pr904")
VENV = r"C:/Users/aethe/Documents/Aletheia/house_checkout/venv/Scripts/python.exe"
FILE = "divineos/core/push_detection.py"
base = (ROOT / "merged/src" / FILE).read_text(encoding="utf-8")
M = [
 ("M0 NO CHANGE (control)", None, None),
 ("M1 an assignment after || or a single pipe now counts", r'(?:^|;|&&|\()\s*(?P<n>', r'(?:^|;|&&|\(|\|\|?)\s*(?P<n>'),
 ("M2 the FIRST assignment wins instead of the last", '        value = raw if raw and not (_NOT_PLAIN & set(raw)) else None\n', '        value = raw if raw and not (_NOT_PLAIN & set(raw)) else None\n        if value is not None: break\n'),
 ("M3 a value with shell metacharacters is accepted", "        value = raw if raw and not (_NOT_PLAIN & set(raw)) else None", "        value = raw if raw else None"),
 ("M4 an empty value is accepted", "        value = raw if raw and not (_NOT_PLAIN & set(raw)) else None", "        value = raw if not (_NOT_PLAIN & set(raw)) else None"),
 ("M5 an assignment AFTER the push counts", "    for m in _ASSIGN_RE.finditer(structure[:before]):", "    for m in _ASSIGN_RE.finditer(structure):"),
 ("M6 a name never assigned resolves to something", "    return value if value is not None else text", '    return value if value is not None else ""'),
 ("M7 the hint for an unreadable variable is gone", "    if _VAR_REF_RE.match(named):\n        hint = (", "    if False:\n        hint = ("),
 ("M8 braces form ${NAME} no longer read", r'(?:\{(?P<b>[A-Za-z_][A-Za-z0-9_]*)\}|(?P<p>[A-Za-z_][A-Za-z0-9_]*))$")', r'(?:\{(?P<b>NEVER)\}|(?P<p>[A-Za-z_][A-Za-z0-9_]*))$")'),
]
for name, old, new in M:
    d = ROOT / "mut_src"
    if d.exists(): shutil.rmtree(d)
    shutil.copytree(ROOT / "merged/src", d, ignore=shutil.ignore_patterns("__pycache__"))
    if old:
        n = base.count(old)
        if n != 1: print(f"{name}: CANNOT APPLY ({n}x)"); continue
        (d / FILE).write_text(base.replace(old, new), encoding="utf-8")
    env = dict(os.environ); env["PYTHONPATH"] = str(d); env["PYTHONDONTWRITEBYTECODE"] = "1"
    r = subprocess.run([VENV, "-m", "pytest", str(ROOT / "test_new.py"), "-q", "-p", "no:cacheprovider", "--no-header"], capture_output=True, text=True, env=env, cwd=str(ROOT), timeout=600)
    summ = [l for l in r.stdout.splitlines() if re.search(r"\b\d+ (passed|failed)", l)]
    print(f"{name:66s} {(summ[-1].strip() if summ else r.stdout[-90:])[:60]}")
