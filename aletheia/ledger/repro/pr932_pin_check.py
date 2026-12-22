"""#932: the pin check ended in a traceback when a branch DELETES a test file. Run the REAL script's functions in a REAL scratch git repository where a branch
deletes one test, modifies one, adds one and RENAMES one. Compare the new script with main's old one (the control).
usage: python -X utf8 -B pr932_pin_check.py <merged tree root> <main's check_tests_pin.py>"""
import sys, os, pathlib, subprocess, tempfile, importlib.util, traceback
def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
new = load(pathlib.Path(sys.argv[1]).resolve() / "scripts" / "check_tests_pin.py", "pin_new")
old = load(sys.argv[2], "pin_old")
tmp = pathlib.Path(tempfile.mkdtemp(prefix="pin932_")); repo = tmp / "r"; (repo / "tests").mkdir(parents=True)
def sh(*a): return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@e.invalid", *a], capture_output=True, text=True, check=True).stdout
sh("init", "-q", "-b", "main")
body = lambda n: f"def test_{n}():\n    assert {n} == {n}\n"
for n in ("keep", "gone", "old"): (repo / "tests" / f"test_{n}.py").write_text(body(n) + "\n# padding so a rename is detected as a rename\n" * 3 + "x = 1\n" * 5, encoding="utf-8")
sh("add", "-A"); sh("commit", "-q", "-m", "c0"); sh("checkout", "-q", "-b", "feat")
sh("rm", "-q", "tests/test_gone.py")
(repo / "tests" / "test_keep.py").write_text((repo / "tests" / "test_keep.py").read_text(encoding="utf-8") + "\ndef test_keep_two():\n    assert True\n", encoding="utf-8")
(repo / "tests" / "test_added.py").write_text(body("added"), encoding="utf-8")
sh("mv", "tests/test_old.py", "tests/test_renamed.py")
sh("add", "-A"); sh("commit", "-q", "-m", "feat")
base = sh("merge-base", "main", "HEAD").strip()
for label, mod in (("OLD (main's script)", old), ("NEW (the PR's script)", new)):
    mod.REPO_ROOT = repo
    got = mod.changed_test_files(base)
    print(f"{label}: changed_test_files -> {sorted(got)}")
    try:
        for p in got: mod.new_or_changed_tests(p, base)
        print("   reader over every listed path: no error")
    except Exception as e:
        print(f"   reader over every listed path: RAISED {type(e).__name__}: {str(e)[:100]}")
