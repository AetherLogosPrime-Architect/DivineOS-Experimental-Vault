"""#913: break each fix in the merged tree; the PR's own new test file must go red for each."""
import pathlib, shutil, subprocess, os, re
ROOT = pathlib.Path(r"C:/Users/aethe/Documents/Aletheia/local_only/pr913")
VENV = r"C:/Users/aethe/Documents/Aletheia/house_checkout/venv/Scripts/python.exe"
CP, WD = "divineos/core/command_parsing.py", "divineos/core/work_item_doorman.py"
cp0 = (ROOT / "merged/src" / CP).read_text(encoding="utf-8"); wd0 = (ROOT / "merged/src" / WD).read_text(encoding="utf-8")
M = [
 ("M0 NO CHANGE (control)", None, None, None),
 ("M1 here-string lookarounds removed (<<< read as an opener)", CP, r'(?<!<)<<-?(?!<)\s*', r'<<-?\s*'),
 ("M2 line continuations no longer joined before openers", CP, '        while line.rstrip("\\r").endswith("\\\\") and i < len(lines):\n            line += "\\n" + lines[i]\n            i += 1\n', ''),
 ("M3 the body starts right after the opener, not the next line", CP, "        out.append(line)\n        # Bodies follow", "        out.append(line.split('<<')[0] if _HEREDOC_OPEN.search(line) else line)\n        # Bodies follow"),
 ("M4 an unquoted heredoc body is dropped like a quoted one", CP, "            if not quoted:\n                out.extend(lines[i : end + 1])  # expanded by the shell: scan it\n", "            pass\n"),
 ("M5 an unterminated heredoc is swallowed (not left to scan)", CP, "            if end == len(lines):\n                break  # malformed: leave the rest to be scanned as shell\n", "            if end == len(lines):\n                i = end\n                break\n"),
 ("M6 a backslash-newline is read as a literal operator again", CP, '        if ch == "\\\\" and cmd.startswith("\\n", i + 1):\n            i += 2\n            continue\n', ''),
 ("M7 backslash-CRLF is read as a literal operator again", CP, '        if ch == "\\\\" and cmd.startswith("\\r\\n", i + 1):\n            i += 3\n            continue\n', ''),
 ("M8 the doorman goes back to ignoring the shared reader", WD, "    return _QUOTED_SPAN.sub(_QUOTED_PLACEHOLDER, strip_quoted_heredocs(cmd))", "    return _QUOTED_SPAN.sub(_QUOTED_PLACEHOLDER, cmd)"),
]
for name, f, old, new in M:
    d = ROOT / "mut_src"
    if d.exists(): shutil.rmtree(d)
    shutil.copytree(ROOT / "merged/src", d, ignore=shutil.ignore_patterns("__pycache__"))
    if f:
        base = cp0 if f == CP else wd0
        if base.count(old) != 1: print(f"{name}: CANNOT APPLY ({base.count(old)}x)"); continue
        (d / f).write_text(base.replace(old, new), encoding="utf-8")
    env = dict(os.environ); env["PYTHONPATH"] = str(d); env["PYTHONDONTWRITEBYTECODE"] = "1"
    r = subprocess.run([VENV, "-m", "pytest", str(ROOT / "test_new.py"), "-q", "-p", "no:cacheprovider", "--no-header"], capture_output=True, text=True, env=env, cwd=str(ROOT), timeout=600)
    summ = [l for l in r.stdout.splitlines() if re.search(r"\b\d+ (passed|failed)", l)]
    print(f"{name:66s} {(summ[-1].strip() if summ else r.stdout[-90:])[:60]}")
