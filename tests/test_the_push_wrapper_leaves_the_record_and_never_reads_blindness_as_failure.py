"""The push wrapper leaves the per-branch record, and a remote it could not ask is not a failed push.

2026-12-18 (Aether, with Aria's one record writer, scripts/verify_push_landed.py). Found by reading the wrapper's own
after-push block: `git ls-remote ... 2>/dev/null | awk` threw away ls-remote's exit status, so an unreachable remote, a
failed login and a branch that is truly absent were one empty string and one exit 22 (PUSH_FAILED_silently). The
wrapper is also the path my pushes actually take, and the hook that writes the per-branch record never sees it.

Real repositories, real pushes, the real wrapper and the real writer. To make the wrapper's ask fail while its push
lands, a remote is given a `pushurl` that works and a `url` that does not (git push uses pushurl, git ls-remote uses
url). The control rebuilds the wrapper with the old awk pipe and asserts the old verdict, so the passing case proves
more than self-agreement; if the control cannot be built the test fails rather than skips.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
WRAPPER = REPO_ROOT / "scripts" / "divineos_push.sh"


def _working_bash() -> str | None:
    candidates = []
    git = shutil.which("git")
    if git:
        candidates.append(str(Path(git).with_name("bash.exe")))
        candidates.append(str(Path(git).parents[1] / "bin" / "bash.exe"))
    found = shutil.which("bash")
    if found:
        candidates.append(found)
    for candidate in candidates:
        if not os.path.exists(candidate):
            continue
        try:
            probe = subprocess.run(
                [candidate, "-c", "echo ok"], capture_output=True, text=True, timeout=20
            )
        except (OSError, subprocess.SubprocessError):
            continue
        if probe.returncode == 0 and probe.stdout.strip() == "ok":
            return candidate
    return None


BASH = _working_bash()

pytestmark = [
    pytest.mark.skipif(not WRAPPER.exists(), reason="wrapper absent from this checkout"),
    pytest.mark.skipif(BASH is None, reason="no working bash on this platform"),
    pytest.mark.skipif(shutil.which("git") is None, reason="no git on this platform"),
]


def _git(*args: str, cwd: Path) -> str:
    done = subprocess.run(
        ["git", *args], cwd=str(cwd), check=True, capture_output=True, text=True, timeout=120
    )
    return done.stdout.strip()


def _bare(path: Path) -> Path:
    subprocess.run(
        ["git", "init", "--bare", "--initial-branch=main", str(path)],
        check=True,
        capture_output=True,
        timeout=120,
    )
    return path


@pytest.fixture()
def repo(tmp_path: Path) -> Path:
    """A local repo with two bare remotes: origin (the house) and vault (the other repo)."""
    local = tmp_path / "local"
    subprocess.run(
        ["git", "init", "--initial-branch=main", str(local)],
        check=True,
        capture_output=True,
        timeout=120,
    )
    _git("config", "user.email", "test@test", cwd=local)
    _git("config", "user.name", "test", cwd=local)
    (local / "README.md").write_text("hello\n", encoding="utf-8")
    _git("add", "README.md", cwd=local)
    _git("commit", "-m", "initial", cwd=local)
    _git("remote", "add", "origin", str(_bare(tmp_path / "origin.git")), cwd=local)
    _git("remote", "add", "vault", str(_bare(tmp_path / "vault.git")), cwd=local)
    return local


def _run(
    repo: Path, args: list[str], script_text: str | None = None
) -> subprocess.CompletedProcess:
    assert BASH is not None
    script = WRAPPER
    if script_text is not None:
        script = REPO_ROOT / "scripts" / "_old_wrapper_for_the_control.sh"
        script.write_text(script_text, encoding="utf-8", newline="\n")
    env = dict(os.environ)
    env["DIVINEOS_HOME"] = str(repo.parent / "home")
    env["DIVINEOS_SKIP_TESTS"] = "1"
    try:
        return subprocess.run(
            [BASH, str(script), *args],
            capture_output=True,
            text=True,
            env=env,
            cwd=str(repo),
            timeout=300,
        )
    finally:
        if script_text is not None:
            script.unlink(missing_ok=True)


def _record(repo: Path, remote: str, branch: str) -> dict:
    path = repo.parent / "home" / "push_verified" / f"{remote}__{branch}.json"
    held = list(path.parent.glob("*")) if path.parent.exists() else "nothing"
    assert path.exists(), f"no record at {path}; the folder holds {held}"
    return json.loads(path.read_text(encoding="utf-8"))


def _blind_the_ask_but_not_the_push(repo: Path, tmp_path: Path, remote: str = "vault") -> None:
    """The push still lands (pushurl is real); the ask cannot be made (url is a folder that does not exist)."""
    real = _git("config", "--get", f"remote.{remote}.url", cwd=repo)
    _git("config", f"remote.{remote}.pushurl", real, cwd=repo)
    _git("config", f"remote.{remote}.url", str(tmp_path / "no_such_remote.git"), cwd=repo)


def test_a_wrapper_push_leaves_a_verified_record_for_the_remote_it_pushed_to(repo: Path):
    result = _run(repo, ["vault", "main"])
    assert "PUSHED+VERIFIED" in result.stdout, result.stdout + result.stderr
    assert result.returncode == 0
    record = _record(repo, "vault", "main")
    assert record["status"] == "verified"
    assert record["source"] == "wrapper"
    assert record["sha"] == _git("rev-parse", "main", cwd=repo)
    assert record["remote_tip"] == record["sha"]


def test_a_remote_the_wrapper_could_not_ask_is_unverified_and_not_a_failed_push(
    repo: Path, tmp_path: Path
):
    _blind_the_ask_but_not_the_push(repo, tmp_path)
    result = _run(repo, ["vault", "main"])
    assert "PUSH_FAILED_silently" not in result.stdout, result.stdout + result.stderr
    assert "PUSHED+UNVERIFIED" in result.stdout, result.stdout + result.stderr
    assert result.returncode == 0, result.stdout + result.stderr
    assert _record(repo, "vault", "main")["status"] == "could_not_check"


def test_the_old_wrapper_calls_the_same_push_a_failure(repo: Path, tmp_path: Path):
    """The control: the old awk pipe loses ls-remote's exit status, so the blind ask reads as a missing ref."""
    _blind_the_ask_but_not_the_push(repo, tmp_path)
    text = WRAPPER.read_text(encoding="utf-8")
    assert "verify_push_landed.py" in text, (
        "the wrapper does not call the writer, so there is nothing to compare"
    )
    start = text.index("LOCAL_SHA=")
    old_tail = (
        'LOCAL_SHA="$(git rev-parse "$PUSH_SOURCE" 2>/dev/null)"\n'
        'REMOTE_SHA="$(git ls-remote "$PUSH_REMOTE" "refs/heads/$TARGET_BRANCH" 2>/dev/null | awk \'{print $1}\')"\n'
        'if [[ -z "$REMOTE_SHA" ]]; then\n'
        '    echo "[divineos-push] result: exit=22 (PUSH_FAILED_silently)"\n'
        "    exit 22\n"
        "fi\n"
        "exit 0\n"
    )
    result = _run(repo, ["vault", "main"], text[:start] + old_tail)
    assert "new branch" in result.stdout + result.stderr, "the push did not actually land"
    assert result.returncode == 22, result.stdout + result.stderr


def test_a_branch_the_remote_answered_without_is_exit_22_and_leaves_a_record(
    repo: Path, tmp_path: Path
):
    """The remote answers, and says it does not have the branch: that is the one case 22 is for."""
    other = _bare(tmp_path / "other_empty.git")
    real = _git("config", "--get", "remote.vault.url", cwd=repo)
    _git("config", "remote.vault.pushurl", real, cwd=repo)
    _git("config", "remote.vault.url", str(other), cwd=repo)
    result = _run(repo, ["vault", "main"])
    assert "PUSH_FAILED_silently" in result.stdout, result.stdout + result.stderr
    assert result.returncode == 22, result.stdout + result.stderr
    record = _record(repo, "vault", "main")
    assert record["status"] == "not_on_remote"
    assert record["remote_tip"] == ""


def test_a_remote_at_another_tip_is_exit_23_and_leaves_a_record(repo: Path, tmp_path: Path):
    """The first test that pins 23: the remote answered, and its tip is not the pushed commit."""
    other = tmp_path / "other_clone"
    subprocess.run(
        ["git", "init", "--initial-branch=main", str(other)],
        check=True,
        capture_output=True,
        timeout=120,
    )
    _git("config", "user.email", "t@t", cwd=other)
    _git("config", "user.name", "t", cwd=other)
    (other / "x.txt").write_text("different\n", encoding="utf-8")
    _git("add", "x.txt", cwd=other)
    _git("commit", "-m", "elsewhere", cwd=other)
    elsewhere = _bare(tmp_path / "elsewhere.git")
    _git("push", str(elsewhere), "main", cwd=other)
    real = _git("config", "--get", "remote.vault.url", cwd=repo)
    _git("config", "remote.vault.pushurl", real, cwd=repo)
    _git("config", "remote.vault.url", str(elsewhere), cwd=repo)
    result = _run(repo, ["vault", "main"])
    assert result.returncode == 23, result.stdout + result.stderr
    record = _record(repo, "vault", "main")
    assert record["status"] == "not_on_remote"
    assert record["remote_tip"] and record["remote_tip"] != record["sha"]


def test_a_refspec_destination_in_full_form_leaves_a_record_for_the_short_name(repo: Path):
    result = _run(repo, ["vault", "HEAD:refs/heads/work"])
    assert "PUSHED+VERIFIED" in result.stdout, result.stdout + result.stderr
    assert _record(repo, "vault", "work")["status"] == "verified"


def test_the_record_folder_is_the_seats_own_folder_even_when_the_env_variable_is_unset(
    repo: Path, tmp_path: Path
):
    """Aria's attack 2: one resolver. With DIVINEOS_HOME unset, the marker file the hook also honours decides."""
    # The seat folder is made OUTSIDE the test tmp tree on purpose: this checkout lives under a folder with a space in
    # its name, and the hook resolver strips whitespace from the marker value (tr -d), which turns a spaced path into a
    # different one. That is a defect of the resolver, filed in the 12-18 draft; this test checks the wrapper uses the
    # resolver, not the resolver's handling of spaces.
    seat = Path(tempfile.mkdtemp(prefix="seat_"))
    (repo / ".divineos_data_home").write_text(str(seat) + "\n", encoding="utf-8")
    assert BASH is not None
    env = {k: v for k, v in os.environ.items() if k != "DIVINEOS_HOME"}
    env["DIVINEOS_SKIP_TESTS"] = "1"
    result = subprocess.run(
        [BASH, str(WRAPPER), "vault", "main"],
        capture_output=True,
        text=True,
        env=env,
        cwd=str(repo),
        timeout=300,
    )
    assert "PUSHED+VERIFIED" in result.stdout, result.stdout + result.stderr
    written = seat / "push_verified" / "vault__main.json"
    held = list(seat.rglob("*"))
    try:
        assert written.exists(), (
            f"the record did not land in the marked seat folder; it holds {held}"
        )
    finally:
        shutil.rmtree(seat, ignore_errors=True)
