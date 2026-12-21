"""#902 (at its own head: it does not merge onto main, so the tree is the PR's head): break each part of the name reduction; the PR's tests must go red."""
import pathlib, shutil, subprocess, os, re
ROOT = pathlib.Path(r"C:/Users/aethe/Documents/Aletheia/local_only/pr902")
VENV = r"C:/Users/aethe/Documents/Aletheia/house_checkout/venv/Scripts/python.exe"
F = "src/divineos/core/night_letter_overwrite_check.py"
base = (ROOT / "headtree" / F).read_text(encoding="utf-8")
M = [
 ("M0 NO CHANGE (control)", None, None),
 ("M1 the ::$DATA stream suffix is not dropped", 'name.split("::", 1)[0].rstrip(". ")', 'name.rstrip(". ")'),
 ("M2 trailing dots are not dropped (spaces still are)", 'name.split("::", 1)[0].rstrip(". ")', 'name.split("::", 1)[0].rstrip(" ")'),
 ("M3 trailing spaces are not dropped (dots still are)", 'name.split("::", 1)[0].rstrip(". ")', 'name.split("::", 1)[0].rstrip(".")'),
 ("M4 the name match is case sensitive", ", re.IGNORECASE)", ", 0)"),
 ("M5 the reduction is applied after the match instead of before", "_NIGHT_LETTER.match(_as_windows_opens_it(_basename(path)))", "_NIGHT_LETTER.match(_basename(path))"),
 ("M6 a night letter that does not exist yet is refused too", "return is_night_letter(file_path) and exists(file_path)", "return is_night_letter(file_path)"),
 ("M7 only the Write tool is judged -> any tool is judged", '    if (tool_name or "").lower() != "write" or not file_path:', '    if not file_path:'),
 ("M8 the tool name match is case sensitive", '(tool_name or "").lower() != "write"', '(tool_name or "") != "write"'),
 ("M9 a name with ANY suffix counts (reduction too eager: strips everything after the first dot)", 'name.split("::", 1)[0].rstrip(". ")', 'name.split("::", 1)[0].rstrip(". ").split(".")[0] + ".md"'),
]
for name, old, new in M:
    d = ROOT / "mut"
    if d.exists(): shutil.rmtree(d)
    shutil.copytree(ROOT / "headtree", d, ignore=shutil.ignore_patterns("__pycache__", "data"))
    if old:
        if base.count(old) != 1: print(f"{name}: CANNOT APPLY ({base.count(old)}x)"); continue
        (d / F).write_text(base.replace(old, new), encoding="utf-8")
    env = dict(os.environ); env["PYTHONPATH"] = str(d / "src"); env["PYTHONDONTWRITEBYTECODE"] = "1"
    r = subprocess.run([VENV, "-m", "pytest", "tests/test_night_letter_overwrite_check.py", "-q", "-p", "no:cacheprovider", "--no-header"], capture_output=True, text=True, env=env, cwd=str(d), timeout=600)
    summ = [l for l in r.stdout.splitlines() if re.search(r"\b\d+ (passed|failed)", l)]
    print(f"{name:88s} {(summ[-1].strip() if summ else r.stdout[-120:])[:50]}")
