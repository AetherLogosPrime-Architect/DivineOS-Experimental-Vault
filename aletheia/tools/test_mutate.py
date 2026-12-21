"""Tests for mutate.py, on a tiny real project. Run: <venv python> -m pytest -q aletheia_seat/tools/test_mutate.py
Each test names the real mistake it pins."""
import hashlib
import os
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import mutate as mu  # noqa: E402

MODULE = '''def door(path, exists):
    """Refuse a write to the shared file. TWO GUARDS that each cover the other: the name test and the exists test."""
    if path.endswith(".md") and exists:        # guard A
        return "refuse"
    if path.endswith(".md") and exists is True:  # guard B (a twin of A)
        return "refuse"
    return "allow"

def label(n):
    return "big" if n > 10 else "small"   # an equivalent-looking spot
'''
CHECK = '''import sys
sys.path.insert(0, "src")
from mod import door, label
fails = []
def check(name, got, want):
    if got != want:
        fails.append(name)
check("test_refuses_existing_md", door("a.md", True), "refuse")
check("test_allows_new_md", door("a.md", False), "allow")
check("test_allows_other_files", door("a.txt", True), "allow")
check("test_label_big", label(50), "big")
for n in fails:
    print("FAILED", n)
sys.exit(1 if fails else 0)
'''


@pytest.fixture()
def tree(tmp_path):
    t = tmp_path / "proj"
    (t / "src").mkdir(parents=True)
    (t / "src" / "mod.py").write_text(MODULE, encoding="utf-8")
    (t / "check.py").write_text(CHECK, encoding="utf-8")
    return t


def run(tree, mutants, **kw):
    return mu.run_mutants(tree, [sys.executable, "check.py"], mutants, **kw)


def edit(old, new, file="src/mod.py"):
    return {"file": file, "old": old, "new": new}


def test_a_broken_guard_the_tests_see_is_caught_and_the_failing_test_is_named(tree):
    out = run(tree, [{"name": "label flipped", "edits": [edit('return "big" if n > 10 else "small"', 'return "small" if n > 10 else "big"')]}])
    assert out[0].state == "CAUGHT" and "test_label_big" in out[0].failing and mu.exit_code(out) == 0


def test_two_guards_that_cover_each_other_are_only_caught_when_both_are_broken(tree):
    # 2026-12-21: the watcher and the bell each check one thing in two places; one break proves nothing
    a = edit('if path.endswith(".md") and exists:        # guard A', 'if False:        # guard A')
    b = edit('if path.endswith(".md") and exists is True:  # guard B (a twin of A)', 'if False:  # guard B (a twin of A)')
    out = run(tree, [{"name": "A only", "edits": [a]}, {"name": "B only", "edits": [b]}, {"name": "both", "edits": [a, b]}])
    assert [o.state for o in out] == ["SURVIVED", "SURVIVED", "CAUGHT"]
    assert "test_refuses_existing_md" in out[2].failing
    assert "twin" in out[0].detail and "twin" not in out[2].detail


def test_a_guard_nothing_pins_survives(tree):
    out = run(tree, [{"name": "label threshold", "edits": [edit("n > 10", "n > 11")]}])
    assert out[0].state == "SURVIVED"  # label(50) is big either way: the tests never look at the boundary


def test_text_that_is_not_there_is_cannot_apply_never_caught(tree):
    out = run(tree, [{"name": "typo", "edits": [edit("this text is not in the file", "x")]}])
    assert out[0].state == "CANNOT APPLY" and "0 times" in out[0].detail


def test_text_that_occurs_twice_is_cannot_apply(tree):
    out = run(tree, [{"name": "ambiguous", "edits": [edit('return "refuse"', 'return "allow"')]}])
    assert out[0].state == "CANNOT APPLY" and "2 times" in out[0].detail


def test_an_edit_that_changes_nothing_is_cannot_apply(tree):
    out = run(tree, [{"name": "noop", "edits": [edit("n > 10", "n > 10")]}])
    assert out[0].state == "CANNOT APPLY" and "nothing" in out[0].detail


def test_a_missing_file_is_cannot_apply(tree):
    out = run(tree, [{"name": "wrong file", "edits": [edit("x", "y", file="src/nope.py")]}])
    assert out[0].state == "CANNOT APPLY"


def test_a_failing_control_gives_no_verdict_at_all(tree):
    # 2026-12-21: my scratch tests failed UNBROKEN for lack of the house's setup, and the numbers after it were noise
    (tree / "check.py").write_text("import sys\nprint('FAILED test_setup')\nsys.exit(1)\n", encoding="utf-8")
    with pytest.raises(mu.ControlFailed, match="unbroken"):
        run(tree, [{"name": "any", "edits": [edit("n > 10", "n > 11")]}])


def test_a_file_the_tests_need_must_be_in_the_tree(tree):
    with pytest.raises(mu.MissingFile, match="conftest"):
        run(tree, [], require=["tests/conftest.py"])
    (tree / "tests").mkdir()
    (tree / "tests" / "conftest.py").write_text("", encoding="utf-8")
    run(tree, [], require=["tests/conftest.py"])


def _digest(folder):
    h = hashlib.sha256()
    for p in sorted(folder.rglob("*")):
        if p.is_file():
            h.update(p.relative_to(folder).as_posix().encode() + p.read_bytes())
    return h.hexdigest()


def test_the_source_tree_is_never_touched(tree):
    before = _digest(tree)
    run(tree, [{"name": "m", "edits": [edit("n > 10", "n > 11")]}, {"name": "m2", "edits": [edit('if path.endswith(".md") and exists:        # guard A', "if False:")]}])
    assert _digest(tree) == before


def test_each_fault_starts_from_a_clean_copy(tree):
    # a fault must not leak into the next run: a file the first run drops into its copy must be gone for the second
    (tree / "check.py").write_text(CHECK + "\nimport pathlib\np = pathlib.Path('leak.txt')\nif p.exists():\n    print('FAILED leaked'); sys.exit(1)\np.write_text('x')\n", encoding="utf-8")
    out = run(tree, [{"name": "one", "edits": [edit("n > 10", "n > 11")]}, {"name": "two", "edits": [edit("n > 10", "n > 12")]}])
    assert all("leaked" not in " ".join(o.failing) for o in out)


def test_a_hang_is_a_timeout_named_apart_from_caught(tree):
    (tree / "check.py").write_text(CHECK.replace("fails = []", "fails = []\nimport time\nif 'n > 99' in open('src/mod.py').read():\n    time.sleep(30)"), encoding="utf-8")
    out = run(tree, [{"name": "hang", "edits": [edit("n > 10", "n > 99")]}], timeout=3)
    assert out[0].state == "TIMEOUT" and mu.exit_code(out) == 0
    assert "noticed 1 of 1" in mu.report(out)


def test_read_only_leftovers_do_not_stop_the_cleanup(tree):
    # git leaves read-only object files; Windows then refuses to delete the copy. The run must still finish.
    (tree / "check.py").write_text(CHECK + "\nimport os, stat, pathlib\nd = pathlib.Path('objs'); d.mkdir(exist_ok=True)\nf = d / 'ro'; f.write_text('x'); os.chmod(f, stat.S_IREAD)\n", encoding="utf-8")
    out = run(tree, [{"name": "a", "edits": [edit("n > 10", "n > 11")]}, {"name": "b", "edits": [edit("n > 10", "n > 12")]}])
    assert len(out) == 2


def test_a_fresh_database_path_is_given_to_every_run(tree):
    (tree / "check.py").write_text(CHECK + "\nimport os, pathlib\nprint('DB=' + os.environ['MY_DB'])\nassert not pathlib.Path(os.environ['MY_DB']).exists()\npathlib.Path(os.environ['MY_DB']).write_text('x')\n", encoding="utf-8")
    out = run(tree, [{"name": "a", "edits": [edit("n > 10", "n > 11")]}, {"name": "b", "edits": [edit("n > 10", "n > 12")]}], fresh_db_env="MY_DB")
    assert [o.state for o in out] == ["SURVIVED", "SURVIVED"]  # no run found a previous run's database


def test_the_tree_placeholder_reaches_the_environment(tree):
    (tree / "check.py").write_text("import os, sys\nsys.exit(0 if os.environ['WHERE'].endswith('copy') else 5)\n", encoding="utf-8")
    run(tree, [], env={"WHERE": "{tree}"})


def test_exit_codes_and_report(tree):
    caught = run(tree, [{"name": "c", "edits": [edit('if path.endswith(".md") and exists:        # guard A', "if False:"), edit('if path.endswith(".md") and exists is True:  # guard B (a twin of A)', "if False:")]}])
    surv = run(tree, [{"name": "s", "edits": [edit("n > 10", "n > 11")]}])
    bad = run(tree, [{"name": "x", "edits": [edit("nope", "y")]}])
    assert (mu.exit_code(caught), mu.exit_code(surv), mu.exit_code(bad)) == (0, 1, 2)
    assert "noticed 1 of 1" in mu.report(caught) and "SURVIVED" in mu.report(surv)


def test_the_command_line_reads_a_spec_file(tree, tmp_path, capsys):
    import json
    spec = {"tree": str(tree), "cmd": [sys.executable, "check.py"], "mutants": [{"name": "label", "edits": [edit("n > 10", "n > 11")]}]}
    f = tmp_path / "spec.json"
    f.write_text(json.dumps(spec), encoding="utf-8")
    assert mu.main([str(f)]) == 1
    assert "SURVIVED" in capsys.readouterr().out
