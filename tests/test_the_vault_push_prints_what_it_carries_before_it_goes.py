"""A push to the public vault prints a look at what it carries, by itself, before the upload, and never changes whether it goes.

2026-12-14, walk-d8ed17b04203. The pre-push step for the vault printed "no checks run ... nothing is scanned here" and
nothing more, so the scanner (`scripts/scan_vault_push.py`) was a step only someone who remembered it would run. I ran it
by hand today because I happened to find it; the 2026-11-30 design had the push do it. This runs the REAL pre-push hook,
generated from `setup/setup-hooks.sh` the way the installer writes it, inside a throwaway repository with real commits.

The scan is a spyglass and not a gate (Dad, 2026-11-15: the vault takes no checks): every test that looks at what the hook
PRINTS also asserts it exits zero. Tokens are built from parts, so this file carries no credential shape itself.
"""

from __future__ import annotations

import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

import pytest

from divineos.core.git_hooks_drift import setup_hooks

REPO = Path(__file__).resolve().parents[1]
SETUP = REPO / "setup" / "setup-hooks.sh"
VAULT_URL = "https://github.com/AetherLogosPrime-Architect/DivineOS-Experimental-Vault.git"
MAIN_URL = "https://github.com/AetherLogosPrime-Architect/DivineOS-Experimental.git"
ZEROS = "0" * 40
PLANTED = "gh" + "p_" + "q" * 36


def _bash() -> str:
    found = shutil.which("bash")
    assert found, "bash is needed to run a git hook"
    return found


def _git(repo: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
        capture_output=True,
        text=True,
        check=True,
    )
    return done.stdout.strip()


def _commit(repo: Path, name: str, text: str) -> str:
    (repo / name).write_text(text, encoding="utf-8")
    _git(repo, "add", name)
    _git(repo, "commit", "-q", "-m", f"add {name}")
    return _git(repo, "rev-parse", "HEAD")


def _repo(tmp_path: Path, *, with_scanner: bool = True, scanner_text: str | None = None) -> Path:
    """A real repository with the scanner and the house's python resolver in it, and a .venv that runs this python."""
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q")
    (repo / "scripts").mkdir()
    (repo / ".claude" / "hooks").mkdir(parents=True)
    shutil.copy(REPO / ".claude" / "hooks" / "_lib.sh", repo / ".claude" / "hooks" / "_lib.sh")
    if with_scanner:
        target = repo / "scripts" / "scan_vault_push.py"
        if scanner_text is None:
            shutil.copy(REPO / "scripts" / "scan_vault_push.py", target)
        else:
            target.write_text(scanner_text, encoding="utf-8")
    venv_bin = repo / ".venv" / "bin"
    venv_bin.mkdir(parents=True)
    wrapper = venv_bin / "python"
    wrapper.write_text(
        f'#!/bin/bash\nexec "{Path(sys.executable).as_posix()}" "$@"\n', encoding="utf-8"
    )
    wrapper.chmod(wrapper.stat().st_mode | stat.S_IEXEC)
    return repo


def _run_hook(repo: Path, tmp_path: Path, url: str, stdin: str) -> subprocess.CompletedProcess[str]:
    hook = tmp_path / "pre-push"
    hook.write_bytes(setup_hooks(SETUP.read_text(encoding="utf-8"))["pre-push"].encode("utf-8"))
    env = dict(os.environ, DIVINEOS_SKIP_TESTS="1", DIVINEOS_SKIP_FRESHNESS_CHECK="1")
    return subprocess.run(
        [_bash(), str(hook), "vault", url],
        input=stdin,
        capture_output=True,
        text=True,
        timeout=180,
        env=env,
        cwd=str(repo),
    )


def _ref(local_sha: str, remote_sha: str) -> str:
    return f"refs/heads/work {local_sha} refs/heads/work {remote_sha}\n"


def test_a_planted_token_in_the_pushed_range_is_named_and_the_push_still_goes(
    tmp_path: Path,
) -> None:
    repo = _repo(tmp_path)
    base = _commit(repo, "a.txt", "nothing here\n")
    _commit(repo, "b.txt", "key = " + PLANTED + "\n")
    tip = _commit(repo, "c.txt", "also nothing\n")

    result = _run_hook(repo, tmp_path, VAULT_URL, _ref(tip, base))

    assert result.returncode == 0, result.stderr
    assert "github-token" in result.stderr, result.stderr
    assert "b.txt" in result.stderr, result.stderr
    assert PLANTED not in result.stderr, "the full value must never be printed"


def test_a_token_below_the_remote_tip_is_not_reported_as_carried(tmp_path: Path) -> None:
    """The range comes from the hook's own input, not from HEAD: what the vault already has is not what this push adds."""
    repo = _repo(tmp_path)
    _commit(repo, "old.txt", "key = " + PLANTED + "\n")
    base = _commit(repo, "a.txt", "clean\n")
    tip = _commit(repo, "c.txt", "clean too\n")

    result = _run_hook(repo, tmp_path, VAULT_URL, _ref(tip, base))

    assert result.returncode == 0, result.stderr
    assert "github-token" not in result.stderr, result.stderr


def test_the_range_is_the_pushed_sha_and_not_the_checked_out_head(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    base = _commit(repo, "a.txt", "clean\n")
    pushed = _commit(repo, "b.txt", "key = " + PLANTED + "\n")
    _git(repo, "reset", "-q", "--hard", base)  # HEAD is now behind what is being pushed

    result = _run_hook(repo, tmp_path, VAULT_URL, _ref(pushed, base))

    assert result.returncode == 0, result.stderr
    assert "github-token" in result.stderr, result.stderr


def test_a_new_branch_is_scanned_against_what_the_vault_is_known_to_have(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    _commit(repo, "a.txt", "clean\n")
    tip = _commit(repo, "b.txt", "key = " + PLANTED + "\n")

    result = _run_hook(repo, tmp_path, VAULT_URL, _ref(tip, ZEROS))

    assert result.returncode == 0, result.stderr
    assert "github-token" in result.stderr, result.stderr


def test_a_deleted_ref_has_nothing_to_scan_and_still_exits_zero(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    base = _commit(repo, "a.txt", "clean\n")

    result = _run_hook(
        repo, tmp_path, VAULT_URL, f"refs/heads/work {ZEROS} refs/heads/work {base}\n"
    )

    assert result.returncode == 0, result.stderr
    assert "github-token" not in result.stderr


def test_a_zero_result_says_listed_shapes_and_never_clean_or_safe(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    base = _commit(repo, "a.txt", "clean\n")
    tip = _commit(repo, "b.txt", "still clean\n")

    result = _run_hook(repo, tmp_path, VAULT_URL, _ref(tip, base))

    assert result.returncode == 0, result.stderr
    assert "No LISTED shape matched" in result.stderr, result.stderr
    lowered = result.stderr.lower()
    for forbidden in ("all clear", "is clean", "looks clean", "safe to push"):
        assert forbidden not in lowered, f"a zero must not read as safety: {forbidden!r}"


def test_the_output_says_the_push_goes_ahead_and_not_that_it_is_the_readers_to_decide(
    tmp_path: Path,
) -> None:
    repo = _repo(tmp_path)
    base = _commit(repo, "a.txt", "clean\n")
    tip = _commit(repo, "b.txt", "still clean\n")

    result = _run_hook(repo, tmp_path, VAULT_URL, _ref(tip, base))

    assert "goes ahead" in result.stderr, result.stderr
    assert "Whether it goes is yours" not in result.stderr, (
        "inside the hook the push is not waiting on anyone"
    )


def test_the_vault_line_says_it_is_public_on_purpose_and_no_longer_says_nothing_is_scanned(
    tmp_path: Path,
) -> None:
    repo = _repo(tmp_path)
    base = _commit(repo, "a.txt", "clean\n")
    tip = _commit(repo, "b.txt", "still clean\n")

    result = _run_hook(repo, tmp_path, VAULT_URL, _ref(tip, base))

    assert "push to the Vault: no checks run" in result.stderr, result.stderr
    assert "public on purpose" in result.stderr, result.stderr
    assert "nothing is scanned here" not in result.stderr, "the old sentence is false now"


def test_a_missing_scanner_is_said_and_the_push_still_goes(tmp_path: Path) -> None:
    repo = _repo(tmp_path, with_scanner=False)
    base = _commit(repo, "a.txt", "clean\n")
    tip = _commit(repo, "b.txt", "key = " + PLANTED + "\n")

    result = _run_hook(repo, tmp_path, VAULT_URL, _ref(tip, base))

    assert result.returncode == 0, result.stderr
    assert "did not run" in result.stderr and "Nothing was looked at" in result.stderr, (
        result.stderr
    )


def test_a_scanner_that_crashes_is_said_and_the_push_still_goes(tmp_path: Path) -> None:
    repo = _repo(tmp_path, scanner_text="raise SystemExit(7)\n")
    base = _commit(repo, "a.txt", "clean\n")
    tip = _commit(repo, "b.txt", "key = " + PLANTED + "\n")

    result = _run_hook(repo, tmp_path, VAULT_URL, _ref(tip, base))

    assert result.returncode == 0, result.stderr
    assert "did not finish" in result.stderr and "Nothing was looked at" in result.stderr, (
        result.stderr
    )


@pytest.mark.parametrize(
    "url",
    [
        MAIN_URL,
        "https://github.com/AetherLogosPrime-Architect/DivineOS-Experimental-Vault-fork.git",
        "https://evil.example/AetherLogosPrime-Architect/DivineOS-Experimental-Vault.git",
    ],
)
def test_anything_that_is_not_the_vault_gets_neither_the_skip_nor_a_scan(
    tmp_path: Path, url: str
) -> None:
    repo = _repo(tmp_path)
    base = _commit(repo, "a.txt", "clean\n")
    tip = _commit(repo, "b.txt", "key = " + PLANTED + "\n")

    result = _run_hook(repo, tmp_path, url, _ref(tip, base))

    assert "push to the Vault" not in result.stderr
    assert "No LISTED shape matched" not in result.stderr and "github-token" not in result.stderr


def test_the_scanner_in_hook_mode_ends_with_the_going_ahead_line_and_default_mode_keeps_its_old_one(
    tmp_path: Path,
) -> None:
    repo = _repo(tmp_path)
    _commit(repo, "a.txt", "clean\n")
    script = repo / "scripts" / "scan_vault_push.py"

    hook_mode = subprocess.run(
        [sys.executable, str(script), "--repo", str(repo), "--going-ahead", "HEAD"],
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    default_mode = subprocess.run(
        [sys.executable, str(script), "--repo", str(repo), "HEAD"],
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )

    assert hook_mode.returncode == 0 and default_mode.returncode == 0
    assert hook_mode.stdout.rstrip().splitlines()[-1].startswith("This push goes ahead"), (
        hook_mode.stdout
    )
    assert default_mode.stdout.rstrip().splitlines()[-1] == (
        "The push has not happened. Whether it goes is yours and Dad's to decide."
    )
