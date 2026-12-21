"""#886 (merged src; the only conflict is a docs file): break each part of the starter; the PR's 15 tests must go red."""
import pathlib, shutil, subprocess, os, re, stat
def _rm(d):
    def onexc(fn, path, exc):
        os.chmod(path, stat.S_IWRITE); fn(path)
    shutil.rmtree(d, onexc=onexc)
ROOT = pathlib.Path(r"C:/Users/aethe/Documents/Aletheia/local_only/pr886")
VENV = r"C:/Users/aethe/Documents/Aletheia/house_checkout/venv/Scripts/python.exe"
CORE, CLI = "src/divineos/core/cold_read_starter.py", "src/divineos/cli/cold_read_commands.py"
base = {CORE: (ROOT / "merged" / CORE).read_text(encoding="utf-8"), CLI: (ROOT / "merged" / CLI).read_text(encoding="utf-8")}
M = [
 ("M0 NO CHANGE (control)", None, None, None),
 ("M1 files are compared tip to tip, not from where the branch started (two dots)", CORE, 'f"{base}...{head}")\n    return sorted', 'f"{base}..{head}")\n    return sorted'),
 ("M2 symbols read the wrong comparison (two dots)", CORE, '"diff", "-U0", f"{base}...{head}"', '"diff", "-U0", f"{base}..{head}"'),
 ("M3 the without-change run does not remove the change", CORE, '                if at_base:\n                    _git(worktree, "checkout", base, "--", path)\n                else:\n                    (worktree / path).unlink(missing_ok=True)\n', '                pass\n'),
 ("M4 files the change ADDED are not deleted in the without run", CORE, "                    (worktree / path).unlink(missing_ok=True)\n", "                    pass\n"),
 ("M5 a skip needs no reason", CORE, "    if not ablate and not skip_reason:", "    if False:"),
 ("M6 errors are not counted as failures", CORE, 'bad = int(suite.get("failures", "0")) + int(suite.get("errors", "0"))', 'bad = int(suite.get("failures", "0"))'),
 ("M7 skipped tests count as passed", CORE, "    return total - bad - skipped, bad", "    return total - bad, bad"),
 ("M8 'cannot catch the change' is never said", CORE, "    if without_failed == 0:\n        detail +=", "    if False:\n        detail +="),
 ("M9 the temporary worktree is never removed", CORE, '            subprocess.run(\n                ["git", "-C", str(repo), "worktree", "remove", "--force", str(worktree)],\n                capture_output=True,\n            )\n', '            pass\n'),
 ("M10 a change with no tests runs something anyway", CORE, '    if not tests:\n        return Ablation(False, "not run: the change touches no tests")', '    if False:\n        pass'),
 ("M11 a slot is pre-filled with a guessed positive", CORE, "Write this after reading and running, before your first finding. Name something observable about\nthe CHANGE: a test, a function, a line, a number. Not the author, and not \"this part exists\".\n\nunfilled", "Write this after reading and running, before your first finding. Name something observable about\nthe CHANGE: a test, a function, a line, a number. Not the author, and not \"this part exists\".\n\nthe tests pass"),
 ("M12 the command writes the page when --out is not given", CLI, "        else:\n            click.echo(text)", "        else:\n            Path('page_written_by_mutant.md').write_text(text, encoding='utf-8')"),
]
for name, f, old, new in M:
    d = ROOT / "mut"
    if d.exists(): _rm(d)
    shutil.copytree(ROOT / "merged", d, ignore=shutil.ignore_patterns("__pycache__", "data"))
    if f:
        if base[f].count(old) != 1: print(f"{name}: CANNOT APPLY ({base[f].count(old)}x)"); continue
        (d / f).write_text(base[f].replace(old, new), encoding="utf-8")
    env = dict(os.environ); env["PYTHONPATH"] = str(d / "src"); env["PYTHONDONTWRITEBYTECODE"] = "1"
    r = subprocess.run([VENV, "-m", "pytest", "tests/test_cold_read_starter.py", "-q", "-p", "no:cacheprovider", "--no-header"], capture_output=True, text=True, env=env, cwd=str(d), timeout=900)
    summ = [l for l in r.stdout.splitlines() if re.search(r"\b\d+ (passed|failed)", l)]
    print(f"{name:84s} {(summ[-1].strip() if summ else r.stdout[-120:])[:50]}")
