"""The full suite is the push's job: a hand-run of the whole tests folder is
refused, named files and narrowed runs pass (Dad, four times, latest 2026-10-03)."""

from __future__ import annotations

import pytest

from divineos.core.full_suite_by_hand import decide

REFUSED = [
    "pytest tests/ -q --tb=short",
    "pytest tests/ -q -n auto",
    "python -m pytest tests/ -q -n auto --tb=line -p no:cacheprovider",
    'cd C:/wcopy && PYTHONPATH=src "/c/DIVINE OS/DivineOS-Experimental/.venv/Scripts/python.exe" -m pytest tests/ -q -n auto',
    "pytest",
    "pytest -q",
    "pytest tests",
    "pytest tests/ tests/test_a.py",
    ".venv/Scripts/pytest.exe tests/",
    # Aletheia's five, 2026-10-03: the same folder, spelled differently.
    "pytest .",
    "pytest ./tests/../tests",
    "pytest $(pwd)/tests",
    "pytest tests//",
    "uv run pytest tests",
    "poetry run pytest tests/ -q",
    "python3 -m pytest tests",
    # Aria's three, 2026-10-04. A cd moves where the shell stands.
    "cd src && pytest ../tests",
    "cd tests && pytest",
    "cd tests && pytest .",
    'cd "src" && pytest ../tests -q',
    "cd $SOMEWHERE && pytest tests/test_a.py",
    # A glob is expanded by the shell after this check reads it.
    "pytest tests/*",
    "pytest tests/test_*.py",
    "pytest tests/test_[a-z]*.py",
    # An expression that selects nothing out, or everything.
    'pytest tests/ -k ""',
    'pytest tests/ -k "not zzz"',
    "pytest tests/ -k=",
    'pytest -m ""',
    'pytest tests/ -m "not slow"',
    "pytest tests/ -k",
    "cd ~ && pytest tests/test_a.py",
    "cd - && pytest tests/test_a.py",
    "pushd src && pytest ../tests",
    # Aletheia's fourth door, 2026-10-04: a run inside something the check
    # cannot see into counts as everything.
    "(cd src; pytest ../tests)",
    "{ cd src; pytest ../tests; }",
    'bash -c "cd src && pytest ../tests"',
    'sh -c "pytest"',
    'bash -lc "pytest tests/"',
    "python -c 'import pytest; pytest.main()'",
    # Aletheia's fifth, 2026-10-04: runner words in front of pytest.
    "timeout 600 pytest",
    "nohup pytest tests/",
    "time pytest",
    "exec pytest",
    "command pytest",
    "nice -n 10 pytest tests",
    "sudo pytest",
    "eval pytest",
    "xargs pytest",
    "timeout 600 python -m pytest tests/",
    # Aletheia's sixth, 2026-10-04: "readers" that can run their argument, and
    # pipes into an interpreter.
    "sed -n '1e pytest' README.md",
    "awk 'BEGIN{system(\"pytest\")}'",
    "git bisect run pytest",
    "git -c alias.t='!pytest' t",
    "man -P pytest ls",
    "find . -name conftest.py -exec pytest {} +",
    "echo pytest | sh",
    "printf 'pytest' | bash",
    "echo pytest | xargs -I{} sh -c {}",
    "git rebase -x pytest main",
    "git submodule foreach pytest",
    # The price of failing closed, pinned so it stays a choice: a named file
    # inside a wrapper is refused too. Run it unwrapped.
    "(pytest tests/test_a.py)",
    'bash -c "pytest tests/test_a.py"',
]

PASSED = [
    "pytest tests/test_a.py -q",
    "pytest tests/test_a.py tests/test_b.py::test_c -x",
    "pytest tests/ -k doorbell -q",
    "pytest tests/ --collect-only -q",
    "python -m pytest tests/test_a.py -q -n 4",
    'git commit -m "run pytest tests/ later"',
    "echo pytest tests/",
    "ls tests/",
    "pytest -m slow -q",
    "pytest tests/integration -q",
    "uv run pytest tests/test_a.py",
    # The other side of Aria's three.
    "cd docs && pytest ../tests/test_a.py",
    "cd src && pytest ../tests/test_a.py -q",
    "cd tests && pytest test_a.py",
    "pytest tests/test_a.py -k doorbell",
    "pytest tests/ -k=doorbell",
    'pytest tests/ -k "doorbell and not slow"',
    "pytest tests/test_not_star.py",
    # A runner in front of a named file is still a named file.
    "timeout 600 pytest tests/test_a.py",
    # Text that names pytest is data, not a run.
    "grep -rn pytest tests/",
    "cat tests/pytest.ini",
    # git only reads unless one of its run forms is present.
    "git log --grep pytest",
    'git commit -m "pytest tests/ belongs to the push"',
    "echo pytest tests/ belongs to the push",
    "head -5 tests/pytest.ini",
    "rg pytest tests",
    "ls tests/pytest_plugins.py",
    # Wrappers with no test run in them are not this check's business.
    "(cd docs; ls)",
    'bash -c "echo hi"',
    "python -c 'print(1)'",
    # An unmatched bracket must not make later commands refuse.
    "echo ) && pytest tests/test_a.py",
    # These print and exit; no test runs (2026-12-17: refused as a bare run, twice, on Aether's seat).
    "pytest --version",
    "python -m pytest --version",
    "pytest --help",
    "python -m pytest -h",
]


@pytest.mark.parametrize("cmd", REFUSED)
def test_a_hand_run_of_the_whole_suite_is_refused(cmd):
    reason = decide(cmd)
    assert reason and "THE FULL SUITE IS THE PUSH'S JOB" in reason
    assert "15-20 mins" in reason


def test_the_tests_folder_of_another_checkout_is_the_whole_suite_too(tmp_path):
    # 2026-11-17: a hand run of the tests folder of a work copy ran 18,000 tests past this gate, because the
    # check only knew the tests folder of the checkout it stood in. A work copy's tests folder is the same suite.
    other = tmp_path / "other_checkout"
    (other / "tests").mkdir(parents=True)
    (other / "pyproject.toml").write_text("", encoding="utf-8")
    (other / "tests" / "test_one.py").write_text("", encoding="utf-8")
    here = tmp_path / "here"
    here.mkdir()
    root = other.as_posix()
    for target in (f"{root}/tests", f"{root}/tests/", root):
        assert decide(f"pytest '{target}' -q", repo=here), target
    # A named file or a test id inside that other checkout still passes.
    assert decide(f"pytest '{root}/tests/test_one.py' -q", repo=here) is None
    assert decide(f"pytest '{root}/tests/test_one.py::test_a' -q", repo=here) is None


@pytest.mark.parametrize("cmd", PASSED)
def test_named_files_narrowed_runs_and_other_commands_pass(cmd):
    assert decide(cmd) is None


def _house_with_tests(tmp_path, names):
    (tmp_path / "tests").mkdir()
    for name in names:
        (tmp_path / "tests" / name).write_text("", encoding="utf-8")
    return tmp_path


def test_a_glob_that_names_a_few_real_test_files_is_a_narrowed_run(tmp_path):
    """2026-12-17: tests/test_letter_clock* was refused as the whole suite because the door could not place a
    glob. The shell expands it against the real folder before pytest sees it, and so can the door."""
    house = _house_with_tests(tmp_path, ["test_alpha_one.py", "test_alpha_two.py", "test_beta.py"])
    assert decide("pytest tests/test_alpha* -q", repo=house) is None
    assert decide("python -m pytest tests/test_alpha*.py tests/test_beta.py -q", repo=house) is None


def test_a_glob_that_reaches_more_than_the_cap_is_still_the_suite(tmp_path):
    """Yudkowsky's lens, walk-01b7fedc1bfc: tests/test_*.py names files and is the whole suite. The narrowing is
    by how many files the expansion reaches, not by the glob having a name in it."""
    import divineos.core.full_suite_by_hand as fs

    names = [f"test_n{i:03d}.py" for i in range(fs._GLOB_NARROWS_UP_TO + 1)]
    house = _house_with_tests(tmp_path, names)
    assert decide("pytest tests/test_n*.py -q", repo=house)
    # One file fewer than the cap narrows, so the cap is where the line is and not a refusal of every glob.
    second = tmp_path / "second"
    second.mkdir()
    few = _house_with_tests(second, names[: fs._GLOB_NARROWS_UP_TO])
    assert decide("pytest tests/test_n*.py -q", repo=few) is None


def test_a_glob_that_matches_nothing_still_counts_as_everything(tmp_path):
    """A pattern the door cannot place fails closed, as it always has."""
    house = _house_with_tests(tmp_path, ["test_alpha.py"])
    assert decide("pytest tests/test_nothing_here* -q", repo=house)


def test_a_glob_that_matches_a_folder_collects_everything_under_it(tmp_path):
    """A match that is a folder is every test inside it, so only a glob whose every match is a file narrows."""
    house = _house_with_tests(tmp_path, ["test_alpha.py"])
    (house / "tests" / "subsuite").mkdir()
    assert decide("pytest tests/sub* -q", repo=house)
    assert decide("pytest tests/test_alpha.py tests/sub* -q", repo=house)


def test_a_glob_that_expands_to_the_tests_folder_or_the_house_is_the_suite(tmp_path):
    house = _house_with_tests(tmp_path, ["test_alpha.py"])
    assert decide("pytest test* -q", repo=house)
    assert decide("pytest tes[t]s -q", repo=house)
    assert decide("pytest ./* -q", repo=house)


def test_the_refusal_hands_over_the_tests_for_what_changed(tmp_path, monkeypatch):
    import divineos.core.full_suite_by_hand as fs

    monkeypatch.setattr(fs, "changed_tests", lambda repo: ["tests/test_a.py", "tests/test_b.py"])
    reason = decide("pytest tests/ -q", repo=tmp_path)
    assert "pytest tests/test_a.py tests/test_b.py -q" in reason


def test_a_long_list_is_cut_to_twelve_and_says_how_many_were_left_out(tmp_path, monkeypatch):
    # 2026-11-17: on a dirty tree the refusal named about 250 test files, so its remedy was the whole suite
    # typed out. The list is bounded; the count left out is stated so the cut is not silent.
    import divineos.core.full_suite_by_hand as fs

    names = [f"tests/test_n{i:02d}.py" for i in range(40)]
    monkeypatch.setattr(fs, "changed_tests", lambda repo: names)
    reason = decide("pytest tests/ -q", repo=tmp_path)
    assert "tests/test_n11.py" in reason and "tests/test_n12.py" not in reason
    assert "28 more" in reason


def test_a_short_list_is_named_whole_and_says_nothing_about_more(tmp_path, monkeypatch):
    import divineos.core.full_suite_by_hand as fs

    monkeypatch.setattr(fs, "changed_tests", lambda repo: ["tests/test_a.py", "tests/test_b.py"])
    assert "more" not in decide("pytest tests/ -q", repo=tmp_path).split("-q", 1)[1]


def test_what_is_uncommitted_comes_before_the_branch_history(tmp_path):
    # The real finder against a real repo, not a patched list: the file I touched just now leads.
    import subprocess

    import divineos.core.full_suite_by_hand as fs

    def git(*args):
        subprocess.run(["git", "-C", str(tmp_path), *args], check=True, capture_output=True)

    git("init", "-q", "-b", "main")
    git("config", "user.email", "a@b.c")
    git("config", "user.name", "t")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_old.py").write_text("", encoding="utf-8")
    git("add", ".")
    git("commit", "-q", "-m", "old")
    git("update-ref", "refs/remotes/origin/main", "HEAD")
    (tmp_path / "tests" / "test_branch.py").write_text("", encoding="utf-8")
    git("add", ".")
    git("commit", "-q", "-m", "branch")
    (tmp_path / "tests" / "test_fresh.py").write_text("", encoding="utf-8")
    found = fs.changed_tests(tmp_path)
    assert found.index("tests/test_fresh.py") < found.index("tests/test_branch.py")


def test_with_nothing_mapped_it_says_so_rather_than_an_empty_command(tmp_path, monkeypatch):
    import divineos.core.full_suite_by_hand as fs

    monkeypatch.setattr(fs, "changed_tests", lambda repo: [])
    assert "No changed file maps to a test file" in decide("pytest tests/", repo=tmp_path)


def test_it_is_registered_before_every_command():
    from divineos.core import hook_router, hook_surfaces

    hook_router.clear()
    hook_surfaces.install()
    assert "full_suite_by_hand" in hook_router.registered("PreToolUse")


def test_the_router_refuses_through_the_real_dispatch():
    from divineos.core import hook_router, hook_surfaces

    hook_router.clear()
    hook_surfaces.install()
    payload = {"tool_name": "Bash", "tool_input": {"command": "pytest tests/ -q"}}
    result = hook_router.dispatch("PreToolUse", payload)
    assert any(o.name == "full_suite_by_hand" for o in result.refusals)
