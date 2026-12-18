"""The push-check script's original duties, now tested against a real git remote instead of a faked subprocess.

2026-12-18 (Aria; walks walk-b3119705dee1 and walk-7df926241467): this file used to replace `subprocess.run` and pinned three
behaviours that were wrong in a way a fake cannot show: an unreachable remote was printed as a failed push, the remote defaulted
to origin, and any prefix of the remote's tip passed in either direction. The same duties are kept here (exit 0 on a match, exit 1
on a miss, --print-only, a short sha being accepted) and each now says what is actually true. The record-writing mode is
tested in test_the_push_check_script_writes_the_record_and_never_a_false_verified.py.
"""

from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "verify_push_landed.py"


def _git(cwd: Path, *args: str) -> str:
    done = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    assert done.returncode == 0, (args, done.stderr)
    return done.stdout.strip()


@pytest.fixture
def work(tmp_path: Path) -> Path:
    """`main` is on origin; `feature` is one commit ahead and not on the remote."""
    remote = tmp_path / "remote.git"
    _git(tmp_path, "init", "-q", "--bare", str(remote))
    repo = tmp_path / "work"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    _git(repo, "config", "user.email", "t@t")
    _git(repo, "config", "user.name", "t")
    (repo / "a").write_text("a", encoding="utf-8")
    _git(repo, "add", ".")
    _git(repo, "commit", "-q", "-m", "one")
    _git(repo, "remote", "add", "origin", remote.as_posix())
    _git(repo, "push", "-q", "origin", "main")
    _git(repo, "checkout", "-q", "-b", "feature")
    (repo / "b").write_text("b", encoding="utf-8")
    _git(repo, "add", ".")
    _git(repo, "commit", "-q", "-m", "two")
    return repo


def _run(work: Path, *args: str) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    return subprocess.run(
        [sys.executable, "-I", str(SCRIPT), *args],
        cwd=str(work),
        capture_output=True,
        text=True,
        env=env,
        timeout=120,
    )


def _module():
    spec = importlib.util.spec_from_file_location("verify_push_landed_old_duties", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_ask_remote_returns_the_first_field_of_the_remotes_answer(work: Path, monkeypatch) -> None:
    module = _module()
    monkeypatch.chdir(work)
    assert module.ask_remote("origin", "main") == _git(work, "rev-parse", "refs/heads/main")


def test_ask_remote_returns_empty_when_the_remote_answered_and_the_ref_is_absent(
    work: Path, monkeypatch
) -> None:
    module = _module()
    monkeypatch.chdir(work)
    assert module.ask_remote("origin", "feature") == ""


def test_ask_remote_raises_when_the_remote_could_not_be_asked_and_is_not_empty(
    work: Path, monkeypatch
) -> None:
    """The old function returned None for both, which is how 'could not look' became 'did not land'."""
    module = _module()
    monkeypatch.chdir(work)
    _git(work, "remote", "set-url", "origin", (work.parent / "no_such.git").as_posix())
    with pytest.raises(module.CouldNotCheck):
        module.ask_remote("origin", "main")


def test_main_returns_0_when_the_remote_matches_the_local_branch(work: Path) -> None:
    done = _run(work, "--branch", "main", "--remote", "origin")
    assert done.returncode == 0 and "VERIFY-OK" in done.stdout


def test_main_returns_1_when_the_branch_is_not_on_the_remote(work: Path) -> None:
    done = _run(work, "--branch", "feature", "--remote", "origin")
    assert done.returncode == 1 and "VERIFY-FAIL" in done.stderr


def test_main_returns_1_when_the_remote_tip_differs(work: Path) -> None:
    _git(work, "push", "-q", "origin", "main:other")  # remote `other` sits at main
    done = _run(work, "--branch", "other", "--local-branch", "feature", "--remote", "origin")
    assert done.returncode == 1


def test_main_honors_an_explicit_expected_sha(work: Path) -> None:
    main_tip = _git(work, "rev-parse", "refs/heads/main")
    feature_tip = _git(work, "rev-parse", "refs/heads/feature")
    assert (
        _run(work, "--branch", "main", "--remote", "origin", "--expected-sha", main_tip).returncode
        == 0
    )
    assert (
        _run(
            work, "--branch", "main", "--remote", "origin", "--expected-sha", feature_tip
        ).returncode
        == 1
    )


def test_main_accepts_a_short_sha_by_resolving_it_not_by_prefix_matching(work: Path) -> None:
    """The old test pinned prefix matching in both directions. A short sha is still welcome, but it is resolved to the
    one full sha locally first; the remote's tip is only ever compared with a full sha."""
    main_tip = _git(work, "rev-parse", "refs/heads/main")
    done = _run(work, "--branch", "main", "--remote", "origin", "--expected-sha", main_tip[:7])
    assert done.returncode == 0


def test_print_only_emits_the_remote_sha_and_exits_0(work: Path) -> None:
    done = _run(work, "--branch", "main", "--remote", "origin", "--print-only")
    assert done.returncode == 0
    assert done.stdout.strip() == _git(work, "rev-parse", "refs/heads/main")


def test_print_only_returns_2_when_the_remote_answered_and_the_ref_is_missing(work: Path) -> None:
    done = _run(work, "--branch", "feature", "--remote", "origin", "--print-only")
    assert done.returncode == 2 and "REMOTE_REF_MISSING" in done.stderr


def test_a_remote_that_could_not_be_asked_is_exit_3_and_not_a_failed_push(work: Path) -> None:
    _git(work, "remote", "set-url", "origin", (work.parent / "no_such.git").as_posix())
    done = _run(work, "--branch", "main", "--remote", "origin")
    assert done.returncode == 3
    assert (
        "did not land" not in done.stderr.lower() and "failed silently" not in done.stderr.lower()
    )
