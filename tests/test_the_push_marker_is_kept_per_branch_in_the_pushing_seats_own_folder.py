"""The push verifier writes one record per branch, in the PUSHING seat's own folder, and only a real push can write it.

Walk walk-71c49cc81a7a (2026-12-17); draft the_push_marker_goes_to_the_right_seats_folder_per_branch_and_a_quoted_push_cannot_overwrite_it_draft_2026-12-17.md.

Found by reading the hook: it built ~/.divineos-aether by hand (both seats wrote one sticky note in the one folder nothing reads),
it wrote `skipped` over a real result whenever any command merely NAMED a push, and it read the target of `git push > file` as the
remote and branch. Real git, real bare remote, the real hook. A missing record is could-not-look and fails the assertion; it is
never read as a pass.

The three states are the walk's Tannen finding: verified; not_on_remote (the remote answered and the tip is absent or differs);
could_not_check (the question failed or the push was not understood). Each record names the sha it describes (walk Lamport), so a
late older write can cost a lookup and can never produce a false `verified`.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from urllib.parse import quote

import pytest

REPO = Path(__file__).resolve().parents[1]
HOOK = REPO / ".claude" / "hooks" / "verify-push-landed.sh"


def _bash() -> str | None:
    for candidate in (
        r"C:\Program Files\Git\bin\bash.exe",
        "/usr/bin/bash",
        shutil.which("bash") or "",
    ):
        if candidate and Path(candidate).exists() and "System32" not in candidate:
            return candidate
    return None


BASH = _bash()

pytestmark = pytest.mark.skipif(
    not HOOK.exists() or BASH is None,
    reason="hook or a POSIX bash absent here -- could-not-look, which is not a pass",
)


def _git(cwd: Path, *args: str) -> None:
    done = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    assert done.returncode == 0, (args, done.stderr)


@pytest.fixture
def seat(tmp_path: Path):
    """A work repo with `main` on the remote, `feature` and `aria/slashed` not; a temp HOME and a temp seat folder."""
    remote = tmp_path / "remote.git"
    _git(tmp_path, "init", "-q", "--bare", str(remote))
    work = tmp_path / "work"
    work.mkdir()
    _git(work, "init", "-q", "-b", "main")
    _git(work, "config", "user.email", "t@t")
    _git(work, "config", "user.name", "t")
    (work / "a").write_text("a", encoding="utf-8")
    _git(work, "add", ".")
    _git(work, "commit", "-q", "-m", "one")
    _git(work, "remote", "add", "origin", str(remote))
    _git(work, "push", "-q", "origin", "main")
    for name in ("feature", "aria/slashed"):
        _git(work, "checkout", "-q", "-b", name, "main")
        (work / name.replace("/", "_")).write_text(name, encoding="utf-8")
        _git(work, "add", ".")
        _git(work, "commit", "-q", "-m", name)
    _git(work, "checkout", "-q", "feature")
    home = tmp_path / "home"
    home.mkdir()
    seat_dir = tmp_path / "seat"
    seat_dir.mkdir()
    return work, home, seat_dir


def _run(
    work: Path, home: Path, seat_dir: Path, command: str, extra_env: dict | None = None
) -> subprocess.CompletedProcess:
    env = dict(
        os.environ,
        HOME=str(home),
        DIVINEOS_HOME=str(seat_dir),
        PUSH_VERIFY_SLEEP="0",
        PUSH_VERIFY_MAX_RETRIES="1",
        **(extra_env or {}),
    )
    return subprocess.run(
        [BASH, str(HOOK)],
        input=json.dumps({"tool_name": "Bash", "tool_input": {"command": command}}),
        capture_output=True,
        text=True,
        cwd=str(work),
        env=env,
        timeout=180,
    )


def _record(seat_dir: Path, branch: str, remote: str = "origin") -> dict | None:
    path = seat_dir / "push_verified" / f"{quote(remote, safe='')}__{quote(branch, safe='')}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def _record_for_remote(seat_dir: Path, remote: str) -> dict | None:
    """Find a record by the remote written INSIDE it: a file name is only a handle, and long names are fingerprints."""
    folder = seat_dir / "push_verified"
    for path in folder.glob("*.json") if folder.exists() else []:
        rec = json.loads(path.read_text(encoding="utf-8"))
        if rec.get("remote") == remote:
            return rec
    return None


def test_control_a_real_push_is_recorded_verified_in_the_seats_own_folder(seat) -> None:
    work, home, seat_dir = seat
    _run(work, home, seat_dir, "git push origin main")
    rec = _record(seat_dir, "main")
    assert rec is not None and rec["status"] == "verified"
    assert (
        rec["sha"] and rec["branch"] == "main" and rec["remote"] == "origin" and rec["checked_at"]
    )


def test_nothing_is_written_into_the_folder_named_for_aether(seat) -> None:
    work, home, seat_dir = seat
    _run(work, home, seat_dir, "git push origin main")
    assert not (home / ".divineos-aether").exists()


def test_a_branch_the_remote_lacks_is_not_on_remote(seat) -> None:
    work, home, seat_dir = seat
    _run(work, home, seat_dir, "git push origin feature")
    rec = _record(seat_dir, "feature")
    assert rec is not None and rec["status"] == "not_on_remote"


def test_a_branch_with_a_slash_in_its_name_gets_its_own_record(seat) -> None:
    work, home, seat_dir = seat
    _run(work, home, seat_dir, "git push -u origin aria/slashed")
    rec = _record(seat_dir, "aria/slashed")
    assert rec is not None and rec["branch"] == "aria/slashed" and rec["status"] == "not_on_remote"


def test_a_failed_question_is_could_not_check_not_not_on_remote(seat) -> None:
    work, home, seat_dir = seat
    _git(work, "remote", "set-url", "origin", str(work.parent / "no_such_remote.git"))
    _run(work, home, seat_dir, "git push origin main")
    rec = _record(seat_dir, "main")
    assert rec is not None and rec["status"] == "could_not_check" and rec["reason"]


def test_a_remote_that_is_not_configured_is_never_contacted(seat) -> None:
    """The control that can tell 'never asked' from 'asked and it failed': a REACHABLE repository that holds `main`.

    Contacting it would answer `verified`; the hook must say it could not check, because that remote is not one this
    repository has configured. (An unreachable address cannot tell the two apart: asking fails either way. Found when the
    first version of this test, written with a made-up web address, still passed with the check removed.)
    """
    work, home, seat_dir = seat
    other = (work.parent / "other.git").as_posix()
    _git(work.parent, "init", "-q", "--bare", other)
    _git(work, "push", "-q", other, "main")
    # Quoted, because this repository's own folder name has a space in it and an unquoted path is two words.
    done = _run(work, home, seat_dir, f"git push '{other}' main")
    rec = _record_for_remote(seat_dir, other)
    saw = (done.stderr, sorted(p.name for p in (seat_dir / "push_verified").glob("*")))
    assert rec is not None and rec["status"] == "could_not_check", saw
    assert "not configured" in rec["reason"]


def test_an_unreachable_unconfigured_address_is_could_not_check(seat) -> None:
    work, home, seat_dir = seat
    _run(work, home, seat_dir, "git push https://example.invalid/x.git main")
    rec = _record_for_remote(seat_dir, "https://example.invalid/x.git")
    assert rec is not None and rec["status"] == "could_not_check"


def test_a_very_long_remote_still_gets_a_record_and_a_short_file_name(seat) -> None:
    """Found by the reachable-repository test above: pytest's folders are long, a path used as a remote expanded under
    encoding past what Windows will create, and the record silently did not exist. A file name is only a handle; the whole
    remote lives inside the record."""
    work, home, seat_dir = seat
    long_remote = "https://example.invalid/" + "a" * 250 + ".git"
    _run(work, home, seat_dir, f"git push {long_remote} main")
    rec = _record_for_remote(seat_dir, long_remote)
    assert rec is not None and rec["remote"] == long_remote
    assert all(len(p.name) < 120 for p in (seat_dir / "push_verified").iterdir())


def test_a_command_that_only_names_a_push_writes_nothing_and_leaves_a_real_record(seat) -> None:
    work, home, seat_dir = seat
    _run(work, home, seat_dir, "git push origin main")
    before = _record(seat_dir, "main")
    assert before is not None and before["status"] == "verified"
    _run(work, home, seat_dir, 'echo "git push origin feature"')
    _run(
        work,
        home,
        seat_dir,
        'divineos reach open "a hook after every git push that asks the remote"',
    )
    assert _record(seat_dir, "main") == before
    assert _record(seat_dir, "feature") is None


@pytest.mark.parametrize(
    "mention", ["echo git push origin other", "cat notes about git push origin other"]
)
def test_an_unquoted_mention_of_a_push_is_not_a_push(seat, mention: str) -> None:
    """Quoted mentions end in a stray quote and are given up on as unreadable, so they pass for the wrong reason.
    An UNQUOTED mention has no such accident: only the reader that asks 'is `git push` the command' stops it."""
    work, home, seat_dir = seat
    _run(work, home, seat_dir, "git push origin main")
    before = _record(seat_dir, "main")
    assert before is not None and before["status"] == "verified"
    _run(work, home, seat_dir, mention)
    assert _record(seat_dir, "main") == before
    assert sorted(p.name for p in (seat_dir / "push_verified").iterdir()) == ["origin__main.json"]


def test_a_redirected_push_reads_the_branch_not_the_redirect_target(seat) -> None:
    work, home, seat_dir = seat
    _run(work, home, seat_dir, "git push origin main > /tmp/p1.log 2>&1")
    rec = _record(seat_dir, "main")
    assert rec is not None and rec["status"] == "verified"
    assert not list((seat_dir / "push_verified").glob("*p1.log*"))
    assert _record(seat_dir, "/tmp/p1.log", remote=">") is None


@pytest.mark.parametrize("tail", [" && echo done", "; echo done", " | tee out.log", " || true"])
def test_what_follows_the_push_on_the_line_is_not_read_as_its_arguments(seat, tail: str) -> None:
    work, home, seat_dir = seat
    _run(work, home, seat_dir, "git push origin main" + tail)
    rec = _record(seat_dir, "main")
    assert rec is not None and rec["status"] == "verified", tail


@pytest.mark.parametrize(
    "command",
    [
        "git push && echo main",
        "git push; echo main",
        "git push origin && echo main",
        "git push | tee out.log",
        "git push > /tmp/p1.log 2>&1",
        "git push origin > /tmp/p1.log 2>&1",
    ],
)
def test_a_push_with_nothing_before_the_operator_is_read_as_the_current_branch(
    seat, command: str
) -> None:
    """The tests above all put `origin main` BEFORE the operator, and only the first two words are ever read, so junk after
    them never mattered and the stop-at-the-operator and drop-the-redirect fixes could be removed unseen (found by breaking
    each once). Here nothing precedes the operator, so a leak turns `&&`, `echo` or `>` into the remote or the branch."""
    work, home, seat_dir = seat
    _run(work, home, seat_dir, command)
    assert sorted(p.name for p in (seat_dir / "push_verified").iterdir()) == [
        "origin__feature.json"
    ]
    assert _record(seat_dir, "feature")["status"] == "not_on_remote"


def test_push_to_head_is_read_as_the_branch_that_is_checked_out(seat) -> None:
    work, home, seat_dir = seat
    _run(work, home, seat_dir, "git push -u origin HEAD")
    rec = _record(seat_dir, "feature")
    assert rec is not None and rec["status"] == "not_on_remote"
    assert _record(seat_dir, "HEAD") is None


def test_an_unparseable_push_never_overwrites_a_real_record(seat) -> None:
    work, home, seat_dir = seat
    _run(work, home, seat_dir, "git push origin main")
    before = _record(seat_dir, "main")
    assert (
        before is not None and before["status"] == "verified"
    )  # nothing-equals-nothing is not a test
    _run(work, home, seat_dir, "git push 'origin main")
    assert _record(seat_dir, "main") == before


def test_two_branches_pushed_in_turn_each_keep_their_own_record(seat) -> None:
    work, home, seat_dir = seat
    _run(work, home, seat_dir, "git push origin main")
    _run(work, home, seat_dir, "git push origin feature")
    assert _record(seat_dir, "main")["status"] == "verified"
    assert _record(seat_dir, "feature")["status"] == "not_on_remote"


def test_no_temporary_file_is_left_and_every_record_is_valid_json(seat) -> None:
    work, home, seat_dir = seat
    _run(work, home, seat_dir, "git push origin main")
    _run(work, home, seat_dir, "git push origin feature")
    files = list((seat_dir / "push_verified").iterdir())
    assert files and all(p.suffix == ".json" for p in files)
    for p in files:
        json.loads(p.read_text(encoding="utf-8"))


def _add_remote_holding(work: Path, name: str, branches: tuple[str, ...]) -> str:
    """A second bare remote that holds the given branches (as the vault does on Aether's seat)."""
    bare = (work.parent / f"{name}.git").as_posix()
    _git(work.parent, "init", "-q", "--bare", bare)
    _git(work, "remote", "add", name, bare)
    for branch in branches:
        _git(work, "push", "-q", name, branch)
    return bare


def test_a_bare_push_is_checked_against_the_remote_the_branch_goes_to_not_origin(seat) -> None:
    """Aether's cold read, 2026-12-18: a plain `git push` goes to the branch's upstream (his seat's is `vault`), and the
    hook asked origin, found no ref and wrote not_on_remote for a push that landed: the 12-05 failure again."""
    work, home, seat_dir = seat
    _add_remote_holding(work, "vault", ("feature",))
    _git(work, "config", "branch.feature.remote", "vault")
    _git(work, "config", "branch.feature.merge", "refs/heads/feature")
    _run(work, home, seat_dir, "git push")
    rec = _record_for_remote(seat_dir, "vault")
    assert rec is not None and rec["status"] == "verified" and rec["branch"] == "feature"
    assert _record(seat_dir, "feature", remote="origin") is None


def test_a_bare_push_with_no_way_to_tell_the_remote_is_could_not_check_not_a_guess(seat) -> None:
    work, home, seat_dir = seat
    _add_remote_holding(
        work, "vault", ()
    )  # two remotes, no upstream, no pushDefault: git itself would refuse
    _run(work, home, seat_dir, "git push")
    rec = _record_for_remote(seat_dir, "")
    assert rec is not None and rec["status"] == "could_not_check"
    assert not (seat_dir / "push_verified" / "origin__feature.json").exists()


def test_head_to_a_named_branch_keeps_the_name_it_was_pushed_to(seat) -> None:
    """`git push origin HEAD:other` while on `feature` wrote to `other`; the hook threw the name away and checked
    `feature`, which could read a false not_on_remote, or a false verified if `feature` happened to sit at that tip."""
    work, home, seat_dir = seat
    _run(work, home, seat_dir, "git push origin HEAD:other")
    rec = _record(seat_dir, "other")
    assert rec is not None and rec["status"] == "not_on_remote" and rec["branch"] == "other"
    assert _record(seat_dir, "feature") is None


def test_the_record_names_the_remotes_own_tip_so_a_descendant_can_be_told_from_a_miss(seat) -> None:
    """If a bot or a reviewer's merge added a commit after the push, the remote tip is a descendant of the pushed sha and
    the work DID land; a reader can only see that with the remote's tip as a field, not buried in the reason text."""
    work, home, seat_dir = seat
    _run(work, home, seat_dir, "git push origin main")
    ok = _record(seat_dir, "main")
    assert ok["remote_tip"] == ok["sha"]
    _run(work, home, seat_dir, "git push origin feature")
    missing = _record(seat_dir, "feature")
    assert missing["remote_tip"] == ""
    main_tip = subprocess.run(
        ["git", "rev-parse", "main"], cwd=work, capture_output=True, text=True
    ).stdout.strip()
    _git(
        work, "push", "-q", "origin", "main:other"
    )  # remote `other` now sits at main, not at feature
    _run(work, home, seat_dir, "git push origin feature:other")
    differs = _record(seat_dir, "other")
    assert differs["status"] == "not_on_remote" and differs["remote_tip"] == main_tip


def test_the_hook_hands_the_check_to_the_one_script_with_these_arguments(
    seat, tmp_path: Path
) -> None:
    """Slice two: the hook keeps no checker or writer of its own. A stand-in script records what it was asked."""
    work, home, seat_dir = seat
    log = tmp_path / "stub_args.txt"
    stub = tmp_path / "stub_check.py"
    stub.write_text(
        "import os, sys, pathlib\n"
        "pathlib.Path(os.environ['STUB_LOG']).write_text(' '.join(sys.argv[1:]), encoding='utf-8')\n",
        encoding="utf-8",
    )
    _run(
        work,
        home,
        seat_dir,
        "git push origin main",
        {"VERIFY_PUSH_LANDED_SCRIPT": str(stub), "STUB_LOG": str(log)},
    )
    asked = log.read_text(encoding="utf-8").replace("\\", "/")
    for piece in (
        "--write-record",
        f"--records {seat_dir.as_posix()}/push_verified",
        "--branch main",
        "--local-branch main",
        "--remote origin",
        "--source hook",
        "--retries 1",
        "--retry-sleep 0",
    ):
        assert piece in asked, (piece, asked)


def test_a_missing_check_script_is_loud_and_writes_nothing(seat, tmp_path: Path) -> None:
    """No second writer to fall back on: a fallback would be two truths again."""
    work, home, seat_dir = seat
    done = _run(
        work,
        home,
        seat_dir,
        "git push origin main",
        {"VERIFY_PUSH_LANDED_SCRIPT": str(tmp_path / "no_such_script.py")},
    )
    assert "check script is missing" in done.stderr
    assert not (seat_dir / "push_verified").exists() or not list(
        (seat_dir / "push_verified").iterdir()
    )


def test_the_hook_builds_no_seat_folder_path_by_hand() -> None:
    """A rule in a header rots (walk Breaker). The house has one resolver for a seat's folder; this hook asks it."""
    text = HOOK.read_text(encoding="utf-8")
    code = "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("#"))
    assert not re.search(r"\.divineos-(?:aether|aria)\b", code)
    assert "$HOME/.divineos" not in code
