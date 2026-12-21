"""Tests for stack_test.py, on tiny REAL git repos. Run: <venv python> -m pytest -q aletheia_seat/tools/test_stack_test.py
Each test names the real mistake it pins."""
import pathlib
import subprocess
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import stack_test as st  # noqa: E402


# ---------- the number-reading rules ----------
@pytest.mark.parametrize(
    "text, want",
    [
        ("3 passed in 0.50s", (3, 0, 0)),
        ("2 failed, 7 passed in 1.55s", (7, 2, 0)),
        ("1 failed, 1 passed, 1 skipped in 2.00s", (1, 1, 0)),
        ("8 passed, 9 errors in 0.66s", (8, 0, 9)),
        ("1 error in 0.10s", (0, 0, 1)),
        ("=== 5 passed, 1 warning in 3.1s ===", (5, 0, 0)),
    ],
)
def test_the_result_line_is_read_into_counts(text, want):
    c = st.parse_summary("noise\n" + text + "\n")
    assert (c.passed, c.failed, c.errors) == want


@pytest.mark.parametrize(
    "text",
    [
        "",
        "no tests ran in 6.32s",
        "ERROR: file or directory not found: tests/x.py\n\nno tests ran in 6.32s",  # 2026-12-21: this read as 0 failures, twice
        "Traceback (most recent call last):\n  boom",
    ],
)
def test_a_run_with_no_result_line_gives_no_number_never_zero_failures(text):
    with pytest.raises(st.NoSummary):
        st.parse_summary(text)


def test_failing_ids_are_collected_without_their_messages_and_without_duplicates():
    out = "FAILED tests/a.py::t1 - assert 1 == 2\nERROR tests/b.py::t2\nFAILED tests/a.py::t1 - again\nnot a failure line\n"
    assert st.failing_ids(out) == {"FAILED tests/a.py::t1", "ERROR tests/b.py::t2"}


def test_tests_are_chosen_by_the_modules_they_mention(tmp_path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_a.py").write_text("import command_parsing\n", encoding="utf-8")
    (tmp_path / "tests" / "test_b.py").write_text("import something_else\n", encoding="utf-8")
    (tmp_path / "tests" / "helper.py").write_text("command_parsing\n", encoding="utf-8")  # not a test file
    assert st.select_files(tmp_path, ["command_parsing"]) == ["tests/test_a.py"]


# ---------- on real repos ----------
def sh(repo, *a):
    return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@e.invalid", *a], capture_output=True, text=True, check=True).stdout.strip()


def commit(repo, files, msg):
    for name, text in files.items():
        f = repo / name
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
    sh(repo, "add", "-A")
    sh(repo, "commit", "-q", "-m", msg)
    return sh(repo, "rev-parse", "HEAD")


@pytest.fixture()
def repo(tmp_path):
    r = tmp_path / "r"
    r.mkdir()
    sh(r, "init", "-q", "-b", "main")
    commit(r, {"src/mod.py": "def f():\n    return 1\n", "tests/test_mod.py": "import mod\ndef test_f():\n    assert mod.f() == 1\n", ".claude/hooks/x.sh": "echo hi\n"}, "c0")
    return r


def head(repo, name, files):
    sh(repo, "checkout", "-q", "-b", name, "main")
    h = commit(repo, files, name)
    sh(repo, "checkout", "-q", "main")
    return h


def run(repo, tmp_path, heads, needles=("mod",)):
    return st.stack_test(repo, "main", heads, sys.executable, list(needles), tmp_path / "work", jobs=1)


def test_heads_that_do_not_disturb_each_other_pass_together_and_their_new_tests_are_counted(repo, tmp_path):
    a = head(repo, "a", {"tests/test_a.py": "import mod\ndef test_a():\n    assert mod.f() == 1\n"})
    b = head(repo, "b", {"src/other.py": "x = 1\n", "tests/test_b.py": "import mod\ndef test_b():\n    assert mod.f() == 1\n"})
    r = run(repo, tmp_path, [a, b])
    assert r.state == "OK" and r.exit_code == 0 and r.new_failures == []
    assert (r.main.passed, r.stack.passed) == (1, 3)  # the control ran only what exists on main; the stack ran the two new tests too
    assert r.stack_files == 3 and r.main_files == 1
    assert "new tests the heads bring: 2" in st.render(r)


def test_two_heads_that_each_pass_alone_but_break_each_other_are_found(repo, tmp_path):
    # the point of the tool: 'merges clean' and 'passes alone' are not 'passes together'
    a = head(repo, "a", {"tests/test_a.py": "import mod\ndef test_a_pins_one():\n    assert mod.f() == 1\n"})
    b = head(repo, "b", {"src/mod.py": "def f():\n    return 2\n", "tests/test_mod.py": "import mod\ndef test_f():\n    assert mod.f() == 2\n"})
    alone_a = run(repo, tmp_path / "x", [a])
    alone_b = run(repo, tmp_path / "y", [b])
    assert alone_a.state == "OK" and alone_b.state == "OK"
    together = run(repo, tmp_path / "z", [a, b])
    assert together.state == "NEW FAILURES" and together.exit_code == 1
    assert any("test_a_pins_one" in i for i in together.new_failures), together.new_failures


def test_a_head_that_conflicts_with_the_ones_before_it_stops_the_run_and_is_named(repo, tmp_path):
    b = head(repo, "b", {"src/mod.py": "def f():\n    return 2\n"})
    d = head(repo, "d", {"src/mod.py": "def f():\n    return 3\n"})
    r = run(repo, tmp_path, [b, d])
    assert r.state == "DOES NOT COMBINE" and d[:9] in r.detail and r.exit_code == 1


def test_a_head_that_does_not_exist_is_could_not_tell(repo, tmp_path):
    r = run(repo, tmp_path, ["0" * 40])
    assert r.state == "COULD NOT TELL" and r.exit_code == 2


def test_no_test_file_mentioning_the_needles_is_could_not_tell_not_ok(repo, tmp_path):
    a = head(repo, "a", {"src/other.py": "x = 1\n"})
    r = run(repo, tmp_path, [a], needles=("a_module_nothing_mentions",))
    assert r.state == "COULD NOT TELL" and "nothing to run" in r.detail


def test_failures_that_are_mains_own_are_not_blamed_on_the_heads(repo, tmp_path):
    commit(repo, {"tests/test_broken_on_main.py": "def test_main_is_already_red():\n    assert False\n"}, "main has a red test")
    a = head(repo, "a", {"src/other.py": "x = 1\n"})
    r = run(repo, tmp_path, [a], needles=("def test_", "assert"))
    assert r.state == "OK" and r.new_failures == [] and r.main.failed == 1 and r.stack.failed == 1


def test_the_whole_tree_is_extracted_not_just_src_and_tests(repo, tmp_path):
    # 2026-12-21: tests read .claude/hooks; a src+tests extract gave 50 false failures
    a = head(repo, "a", {"src/other.py": "x = 1\n"})
    run(repo, tmp_path, [a])
    assert (tmp_path / "work" / "stack" / ".claude" / "hooks" / "x.sh").is_file()
    assert (tmp_path / "work" / "main" / ".claude" / "hooks" / "x.sh").is_file()


def test_no_branch_and_no_worktree_is_left_behind_in_the_repository(repo, tmp_path):
    a = head(repo, "a", {"src/other.py": "x = 1\n"})
    before = (sh(repo, "for-each-ref"), sh(repo, "worktree", "list"), sh(repo, "status", "--porcelain"))
    run(repo, tmp_path, [a])
    assert (sh(repo, "for-each-ref"), sh(repo, "worktree", "list"), sh(repo, "status", "--porcelain")) == before
