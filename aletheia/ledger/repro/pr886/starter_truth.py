"""#886: build real small git repos and compare the starter page's FACTS with git's own answers; check the repo is left untouched.
usage: <python with pytest> starter_truth.py <path to cold_read_starter.py>"""
import sys, os, pathlib, subprocess, tempfile, importlib.util, shutil, re
spec = importlib.util.spec_from_file_location("crs", sys.argv[1]); crs = importlib.util.module_from_spec(spec); sys.modules["crs"] = crs; spec.loader.exec_module(crs)
def sh(repo, *a): return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True, check=True).stdout
def mk(files, msg, repo):
    for p, t in files.items():
        f = repo / p; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(t, encoding="utf-8")
    sh(repo, "add", "-A"); sh(repo, "-c", "user.name=t", "-c", "user.email=t@e.invalid", "commit", "-q", "-m", msg)
def fresh():
    r = pathlib.Path(tempfile.mkdtemp(prefix="cr_")); sh(r, "init", "-q", "-b", "main")
    mk({"mod.py": "def f():\n    return 1\n", "tests/test_old.py": "import mod\ndef test_old():\n    assert mod.f() == 1\n"}, "c0", r); return r
def state(r): return (sh(r, "rev-parse", "HEAD").strip(), sh(r, "status", "--porcelain"), sh(r, "worktree", "list").count("\n"), sh(r, "for-each-ref").strip())
results = []
def case(name, ok, seen): results.append(ok); print(("PASS  " if ok else "FAIL  ") + name + "\n        saw: " + seen.replace("\n", " | ")[:300])

# S1/S2: a real change, then main moves on with unrelated files
r = fresh(); sh(r, "checkout", "-q", "-b", "feat")
mk({"mod.py": "def f():\n    return 2\n", "tests/test_f.py": "import mod\ndef test_f():\n    assert mod.f() == 2\n"}, "feat", r)
sh(r, "checkout", "-q", "main"); mk({"other.py": "x = 1\n", "docs/README.md": "moved on\n"}, "main moves on", r)
before = state(r); page = crs.build_starter(r, "feat", base="main"); after = state(r)
truth_files = sorted(sh(r, "diff", "--name-only", "main...feat").split())
case("S1 facts: the files listed are exactly git's own three-dot answer (not main's later changes)", f"files changed: {len(truth_files)} ({', '.join(truth_files)})" in page and "other.py" not in page, [l for l in page.splitlines() if l.startswith("- files changed")][0])
case("S2 symbols: the function the change edited is named", "mod.py: f" in page, [l for l in page.splitlines() if "mod.py:" in l][0] if "mod.py:" in page else "no symbol line")
case("S3 with the change 1 passed 0 failed; with it removed 0 passed 1 failed", "with the change: 1 passed, 0 failed; with the change removed: 0 passed, 1 failed" in page, [l for l in page.splitlines() if "the changed tests" in l][0])
case("S4 every judgement slot stays 'unfilled' (it writes none of the reader's words)", page.count("unfilled") == 5 and "Finding: unfilled" in page and "What this part got right: unfilled" in page, f"{page.count('unfilled')} unfilled slots")
case("S5 the repo is left exactly as found (HEAD, working tree, worktree list, refs)", before == after, f"before {before[0][:9]} wt={before[2]} / after {after[0][:9]} wt={after[2]}; same={before == after}")

# S6: a test that passes without the change
r = fresh(); sh(r, "checkout", "-q", "-b", "feat")
mk({"mod.py": "def f():\n    return 2\n", "tests/test_trivial.py": "def test_trivial():\n    assert True\n"}, "feat", r)
page = crs.build_starter(r, "feat", base="main")
case("S6 a test that passes without the change is called out as unable to catch it", "cannot catch the change" in page, [l for l in page.splitlines() if "the changed tests" in l][0])

# S7: a test that cannot even load without the change (imports a module the change adds)
r = fresh(); sh(r, "checkout", "-q", "-b", "feat")
mk({"newmod.py": "def g():\n    return 7\n", "tests/test_g.py": "import newmod\ndef test_g():\n    assert newmod.g() == 7\n"}, "feat", r)
page = crs.build_starter(r, "feat", base="main")
case("S7 a test that cannot load without the change counts as FAILED there", "with the change: 1 passed, 0 failed; with the change removed: 0 passed, 1 failed" in page, [l for l in page.splitlines() if "the changed tests" in l][0])

# S8: a change with no test at all
r = fresh(); sh(r, "checkout", "-q", "-b", "feat"); mk({"mod.py": "def f():\n    return 2\n"}, "feat", r)
page = crs.build_starter(r, "feat", base="main")
case("S8 a change that touches no tests says 'not run' and why", "not run: the change touches no tests" in page, [l for l in page.splitlines() if "the changed tests" in l][0])

# S9: skipping the run needs a reason
r = fresh(); sh(r, "checkout", "-q", "-b", "feat"); mk({"mod.py": "def f():\n    return 2\n"}, "feat", r)
try: crs.build_starter(r, "feat", base="main", ablate=False); ok = False; msg = "no error"
except ValueError as e: ok = "needs a reason" in str(e); msg = str(e)
case("S9 skipping the with-and-without run without a reason is refused", ok, msg)
page = crs.build_starter(r, "feat", base="main", ablate=False, skip_reason="machine busy")
case("S9b ...and with a reason the page says 'not run: <reason>'", "not run: machine busy" in page, [l for l in page.splitlines() if "the changed tests" in l][0])

# S10: a test that FAILS even with the change (honest report)
r = fresh(); sh(r, "checkout", "-q", "-b", "feat"); mk({"mod.py": "def f():\n    return 2\n", "tests/test_bad.py": "import mod\ndef test_bad():\n    assert mod.f() == 99\n"}, "feat", r)
page = crs.build_starter(r, "feat", base="main")
case("S10 a test that fails with the change is reported as failing with it", "with the change: 0 passed, 1 failed" in page, [l for l in page.splitlines() if "the changed tests" in l][0])

# S11: a branch name that does not exist
r = fresh()
try: crs.build_starter(r, "no-such-branch", base="main"); ok = False; msg = "no error"
except ValueError as e: ok = True; msg = str(e)[:140]
case("S11 an unknown branch is an error, not an empty page", ok, msg)

# S12: a SKIPPED test is not a pass
r = fresh(); sh(r, "checkout", "-q", "-b", "feat")
mk({"mod.py": "def f():\n    return 2\n", "tests/test_skip.py": "import pytest\n@pytest.mark.skip(reason='x')\ndef test_skipped():\n    assert False\n"}, "feat", r)
page = crs.build_starter(r, "feat", base="main")
case("S12 a skipped test is not counted as a pass", "with the change: 0 passed, 0 failed" in page, [l for l in page.splitlines() if "the changed tests" in l][0])

# S13: main changes ANOTHER function after the branch was cut: the symbols must be the branch's own
r = pathlib.Path(tempfile.mkdtemp(prefix="cr_")); sh(r, "init", "-q", "-b", "main")
mk({"mod.py": "def f():\n    return 1\n\n\ndef g():\n    return 10\n", "tests/test_old.py": "import mod\ndef test_old():\n    assert mod.f() == 1\n"}, "c0", r)
sh(r, "checkout", "-q", "-b", "feat")
mk({"mod.py": "def f():\n    return 2\n\n\ndef g():\n    return 10\n", "tests/test_f.py": "import mod\ndef test_f():\n    assert mod.f() == 2\n"}, "feat", r)
sh(r, "checkout", "-q", "main"); mk({"mod.py": "def f():\n    return 1\n\n\ndef g():\n    return 99\n"}, "main changes g", r)
page = crs.build_starter(r, "feat", base="main", ablate=False, skip_reason="not needed here")
sym = [l for l in page.splitlines() if l.strip().startswith("- mod.py:")]
case("S13 the symbols named are the branch's own (f), not main's later change (g)", sym == ["  - mod.py: f"], str(sym))
print(f"\n{sum(results)} of {len(results)} passed"); sys.exit(0 if all(results) else 1)
