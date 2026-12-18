"""The push-check script is the one writer of the per-branch push record.

Draft the_push_check_script_becomes_the_one_writer_of_the_per_branch_record_draft_2026-12-18.md; walks walk-b3119705dee1 (ten
lenses) and walk-7df926241467 (this slice); Aether's cold read of 2026-12-18. Real git, real bare remotes, the real script run with
`python -I` from the repository's own folder, so nothing is imported from an install and nothing is faked.

What these pin, each from a finding:
- three answers, never two: 0 the remote's tip is the pushed sha, 1 the remote answered and it is not, 3 the question could not
  be asked (so could-not-look is never printed as did-not-land: Aether's two-truths find in the old script and the wrapper);
- the remote is chosen in git's own order, never assumed to be origin;
- there is no default records folder (the 2026-08-18 failure: records written where nothing reads);
- the writer will not write `verified` unless the remote tip it just read equals the sha (Popper, Dijkstra);
- a short sha is never accepted as a prefix and never recorded (Carmack): it is resolved to the full sha first;
- standard library only on the writer path (Aether's attack 4);
- one record per remote and branch with the same fields the hook writes, atomically (parity with the hook);
- slice two: the script owns the replica-race retry once, prints one stable REMOTE_TIP line when the remote answered (Aether's
  request, so the wrapper reads a value and not a sentence), and survives several writers on one record file.
"""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote

import pytest

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "verify_push_landed.py"
HOOK = REPO / ".claude" / "hooks" / "verify-push-landed.sh"


def _git(cwd: Path, *args: str) -> str:
    done = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    assert done.returncode == 0, (args, done.stderr)
    return done.stdout.strip()


@pytest.fixture
def repo(tmp_path: Path):
    """`main` is on origin; `feature` (one commit ahead of main) and `aria/slashed` are not. Returns (work, records)."""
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
    _git(work, "remote", "add", "origin", remote.as_posix())
    _git(work, "push", "-q", "origin", "main")
    for name in ("feature", "aria/slashed"):
        _git(work, "checkout", "-q", "-b", name, "main")
        (work / name.replace("/", "_")).write_text(name, encoding="utf-8")
        _git(work, "add", ".")
        _git(work, "commit", "-q", "-m", name)
    _git(work, "checkout", "-q", "feature")
    records = tmp_path / "records"
    records.mkdir()
    return work, records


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


def _record(records: Path, remote: str, branch: str) -> dict | None:
    path = records / f"{quote(remote, safe='')}__{quote(branch, safe='')}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def _all_records(records: Path) -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in records.glob("*.json")]


def _write(work: Path, records: Path, *extra: str) -> subprocess.CompletedProcess:
    return _run(work, "--write-record", "--records", str(records), *extra)


def test_control_a_branch_at_the_remote_tip_exits_0_and_records_verified(repo) -> None:
    work, records = repo
    done = _write(work, records, "--branch", "main", "--remote", "origin")
    assert done.returncode == 0, done.stderr
    rec = _record(records, "origin", "main")
    tip = _git(work, "rev-parse", "refs/heads/main")
    assert rec is not None and rec["status"] == "verified"
    assert rec["sha"] == tip and rec["remote_tip"] == tip
    assert rec["branch"] == "main" and rec["remote"] == "origin" and rec["checked_at"]


def test_the_sha_is_the_branchs_own_tip_not_whatever_is_checked_out(repo) -> None:
    """`feature` is checked out; checking `main` must record main's tip, not HEAD's."""
    work, records = repo
    _write(work, records, "--branch", "main", "--remote", "origin")
    rec = _record(records, "origin", "main")
    assert rec is not None and rec["sha"] == _git(work, "rev-parse", "refs/heads/main")
    assert _git(work, "rev-parse", "HEAD") != rec["sha"]


def test_a_branch_the_remote_lacks_exits_1_and_records_not_on_remote(repo) -> None:
    work, records = repo
    done = _write(work, records, "--branch", "feature", "--remote", "origin")
    assert done.returncode == 1
    rec = _record(records, "origin", "feature")
    assert rec is not None and rec["status"] == "not_on_remote" and rec["remote_tip"] == ""


def test_a_remote_tip_that_differs_exits_1_and_names_that_tip(repo) -> None:
    work, records = repo
    main_tip = _git(work, "rev-parse", "refs/heads/main")
    _git(work, "push", "-q", "origin", "main:other")  # remote `other` sits at main, not at feature
    done = _write(
        work, records, "--branch", "other", "--local-branch", "feature", "--remote", "origin"
    )
    assert done.returncode == 1
    rec = _record(records, "origin", "other")
    assert rec is not None and rec["status"] == "not_on_remote" and rec["remote_tip"] == main_tip
    assert rec["sha"] == _git(work, "rev-parse", "refs/heads/feature")


def test_a_failed_question_exits_3_and_is_never_called_a_failed_push(repo) -> None:
    """The two-truths find: an unreachable remote used to print 'the push likely did not land'."""
    work, records = repo
    _git(work, "remote", "set-url", "origin", (work.parent / "no_such.git").as_posix())
    done = _write(work, records, "--branch", "main", "--remote", "origin")
    assert done.returncode == 3
    assert (
        "did not land" not in done.stderr.lower() and "failed silently" not in done.stderr.lower()
    )
    rec = _record(records, "origin", "main")
    assert rec is not None and rec["status"] == "could_not_check" and rec["reason"]


def test_a_remote_that_is_not_configured_is_never_contacted(repo) -> None:
    """A reachable repository that holds main but is not a configured remote: contacting it would answer verified."""
    work, records = repo
    other = (work.parent / "other.git").as_posix()
    _git(work.parent, "init", "-q", "--bare", other)
    _git(work, "push", "-q", other, "main")
    done = _write(work, records, "--branch", "main", "--remote", other)
    assert done.returncode == 3
    rec = next((r for r in _all_records(records) if r["remote"] == other), None)
    assert rec is not None
    assert rec["status"] == "could_not_check" and "not configured" in rec["reason"]


def test_no_remote_named_follows_gits_own_order_not_origin(repo) -> None:
    """Aether's seat: a branch's upstream is `vault`. Asking origin would call a landed push a miss."""
    work, records = repo
    vault = (work.parent / "vault.git").as_posix()
    _git(work.parent, "init", "-q", "--bare", vault)
    _git(work, "remote", "add", "vault", vault)
    _git(work, "push", "-q", "vault", "feature")
    _git(work, "config", "branch.feature.remote", "vault")
    _git(work, "config", "branch.feature.merge", "refs/heads/feature")
    done = _write(work, records, "--branch", "feature")
    assert done.returncode == 0, done.stderr
    rec = _record(records, "vault", "feature")
    assert rec is not None and rec["status"] == "verified"
    assert _record(records, "origin", "feature") is None


def test_no_remote_and_no_way_to_pick_one_is_could_not_check_not_a_guess(repo) -> None:
    work, records = repo
    vault = (work.parent / "vault.git").as_posix()
    _git(work.parent, "init", "-q", "--bare", vault)
    _git(work, "remote", "add", "vault", vault)  # two remotes, no upstream, no pushDefault
    done = _write(work, records, "--branch", "feature")
    assert done.returncode == 3
    rec = next((r for r in _all_records(records) if r["remote"] == ""), None)
    assert rec is not None and rec["status"] == "could_not_check"


def test_there_is_no_default_records_folder(repo) -> None:
    """Without --records the script refuses and writes nothing anywhere (the 2026-08-18 failure)."""
    work, records = repo
    before = {p for p in work.rglob("*") if p.is_file() and ".git" not in p.parts}
    done = _run(work, "--write-record", "--branch", "main", "--remote", "origin")
    assert done.returncode == 3
    assert not list(records.iterdir())
    assert {p for p in work.rglob("*") if p.is_file() and ".git" not in p.parts} == before


def test_a_records_folder_that_cannot_be_written_is_loud_and_exit_3(repo, tmp_path: Path) -> None:
    work, _ = repo
    blocker = tmp_path / "a_file_not_a_folder"
    blocker.write_text("x", encoding="utf-8")
    done = _write(work, blocker, "--branch", "main", "--remote", "origin")
    assert done.returncode == 3 and "could not write" in done.stderr.lower()


def test_a_short_sha_is_resolved_to_the_full_sha_and_never_recorded_short(repo) -> None:
    work, records = repo
    tip = _git(work, "rev-parse", "refs/heads/main")
    done = _write(
        work, records, "--branch", "main", "--remote", "origin", "--expected-sha", tip[:7]
    )
    assert done.returncode == 0, done.stderr
    rec = _record(records, "origin", "main")
    assert rec is not None and rec["sha"] == tip


def test_a_one_character_sha_never_passes(repo) -> None:
    """The old script accepted any prefix in either direction, so a single hex character could pass."""
    work, records = repo
    tip = _git(work, "rev-parse", "refs/heads/main")
    done = _write(work, records, "--branch", "main", "--remote", "origin", "--expected-sha", tip[0])
    # exit 3 with a reason naming the sha: a bare non-zero would also be the argument parser rejecting an unknown option,
    # which is what made this test pass vacuously before the options existed.
    assert done.returncode == 3 and "sha" in done.stderr.lower()
    assert all(r["status"] != "verified" for r in _all_records(records))


def test_a_wrong_sha_is_not_verified_even_when_the_branch_exists(repo) -> None:
    work, records = repo
    feature_tip = _git(work, "rev-parse", "refs/heads/feature")
    done = _write(
        work, records, "--branch", "main", "--remote", "origin", "--expected-sha", feature_tip
    )
    assert done.returncode == 1
    rec = _record(records, "origin", "main")
    assert rec is not None and rec["status"] == "not_on_remote"


def _load_script():
    spec = importlib.util.spec_from_file_location("verify_push_landed_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_writer_refuses_to_write_verified_when_the_tips_do_not_match(tmp_path: Path) -> None:
    """An invariant inside the writer, so a bug elsewhere cannot produce a false verified (Popper, Dijkstra)."""
    module = _load_script()
    target = (
        tmp_path / "records"
    )  # a fresh folder: the test setup puts its own files in tmp_path itself
    with pytest.raises(ValueError):
        module.write_record(
            target,
            remote="origin",
            branch="main",
            status="verified",
            reason="forced",
            sha="a" * 40,
            remote_tip="b" * 40,
            source="hand",
            pr_state="unknown",
        )
    assert not target.exists() or not list(target.iterdir())


def test_the_writer_path_uses_only_the_standard_library() -> None:
    """It must not import divineos: that would reopen the two-interpreters question (Aether's attack 4)."""
    text = SCRIPT.read_text(encoding="utf-8")
    assert "import divineos" not in text and "from divineos" not in text


def test_the_script_runs_in_isolated_mode_from_a_folder_with_no_install(repo) -> None:
    work, records = repo
    done = _write(work, records, "--branch", "main", "--remote", "origin")
    assert done.returncode == 0, done.stderr


def test_the_record_carries_source_and_pr_state(repo) -> None:
    work, records = repo
    _write(
        work,
        records,
        "--branch",
        "feature",
        "--remote",
        "origin",
        "--source",
        "wrapper",
        "--pr-state",
        "merged",
    )
    rec = _record(records, "origin", "feature")
    assert rec is not None and rec["source"] == "wrapper" and rec["pr_state"] == "merged"


def test_source_and_pr_state_have_honest_defaults(repo) -> None:
    work, records = repo
    _write(work, records, "--branch", "main", "--remote", "origin")
    rec = _record(records, "origin", "main")
    assert rec is not None and rec["source"] == "hand" and rec["pr_state"] == "unknown"


def test_a_slash_in_the_branch_makes_a_file_not_a_folder_and_a_long_remote_gets_a_short_name(
    repo,
) -> None:
    work, records = repo
    _write(work, records, "--branch", "aria/slashed", "--remote", "origin")
    assert (records / f"origin__{quote('aria/slashed', safe='')}.json").is_file()
    assert not [p for p in records.iterdir() if p.is_dir()]
    long_remote = "https://example.invalid/" + "a" * 250 + ".git"
    _write(work, records, "--branch", "main", "--remote", long_remote)
    assert all(len(p.name) < 120 for p in records.iterdir())
    assert any(r["remote"] == long_remote for r in _all_records(records))


def test_no_temporary_file_is_left_and_every_record_is_valid_json(repo) -> None:
    work, records = repo
    _write(work, records, "--branch", "main", "--remote", "origin")
    _write(work, records, "--branch", "feature", "--remote", "origin")
    files = list(records.iterdir())
    assert files and all(p.suffix == ".json" for p in files)
    for p in files:
        json.loads(p.read_text(encoding="utf-8"))


def _remote_tip_lines(done: subprocess.CompletedProcess) -> list[str]:
    return [line for line in done.stdout.splitlines() if line.startswith("REMOTE_TIP=")]


def test_a_verified_answer_prints_one_stable_remote_tip_line(repo) -> None:
    """Aether's request: the wrapper reads a value, never a sentence, to tell its 22 from its 23."""
    work, records = repo
    tip = _git(work, "rev-parse", "refs/heads/main")
    done = _run(work, "--branch", "main", "--remote", "origin")
    assert done.returncode == 0
    assert _remote_tip_lines(done) == [f"REMOTE_TIP={tip}"]


def test_an_absent_branch_prints_an_empty_remote_tip_line(repo) -> None:
    work, records = repo
    done = _run(work, "--branch", "feature", "--remote", "origin")
    assert done.returncode == 1
    assert _remote_tip_lines(done) == ["REMOTE_TIP="]


def test_a_differing_tip_prints_that_tip_on_the_line(repo) -> None:
    work, records = repo
    main_tip = _git(work, "rev-parse", "refs/heads/main")
    _git(work, "push", "-q", "origin", "main:other")
    done = _write(
        work, records, "--branch", "other", "--local-branch", "feature", "--remote", "origin"
    )
    assert done.returncode == 1
    assert _remote_tip_lines(done) == [f"REMOTE_TIP={main_tip}"]


def test_a_question_that_could_not_be_asked_prints_no_remote_tip_line_at_all(repo) -> None:
    """No line means it could not ask; an empty value would be read as 'the remote said there is no such branch'."""
    work, records = repo
    _git(work, "remote", "set-url", "origin", (work.parent / "no_such.git").as_posix())
    done = _write(work, records, "--branch", "main", "--remote", "origin")
    assert done.returncode == 3
    assert _remote_tip_lines(done) == []


def test_the_script_retries_a_lagging_answer_and_finds_the_push_that_lands_midway(repo) -> None:
    """Replica lag cannot be faked by a local remote, but a push that lands AFTER the script starts asking can."""
    work, records = repo
    pusher = threading.Thread(
        target=lambda: (
            time.sleep(1.5),
            subprocess.run(
                ["git", "push", "-q", "origin", "feature"],
                cwd=work,
                capture_output=True,
                check=False,
            ),
        )
    )
    pusher.start()
    done = _write(
        work,
        records,
        "--branch",
        "feature",
        "--remote",
        "origin",
        "--retries",
        "6",
        "--retry-sleep",
        "1",
    )
    pusher.join()
    assert done.returncode == 0, done.stderr
    rec = _record(records, "origin", "feature")
    assert rec is not None and rec["status"] == "verified"


def test_a_real_miss_is_only_called_a_miss_after_the_last_try(repo) -> None:
    work, records = repo
    started = time.monotonic()
    done = _write(
        work,
        records,
        "--branch",
        "feature",
        "--remote",
        "origin",
        "--retries",
        "3",
        "--retry-sleep",
        "1",
    )
    elapsed = time.monotonic() - started
    assert done.returncode == 1 and elapsed >= 2.0, (done.returncode, elapsed)
    rec = _record(records, "origin", "feature")
    assert rec is not None and rec["status"] == "not_on_remote"


def test_a_failed_ask_is_never_retried(repo) -> None:
    """A network failure will not clear in a couple of seconds, and a retry loop would hide it."""
    work, records = repo
    _git(work, "remote", "set-url", "origin", (work.parent / "no_such.git").as_posix())
    started = time.monotonic()
    done = _write(
        work,
        records,
        "--branch",
        "main",
        "--remote",
        "origin",
        "--retries",
        "5",
        "--retry-sleep",
        "3",
    )
    assert done.returncode == 3
    assert time.monotonic() - started < 6.0  # five tries with three-second sleeps would take twelve


def test_several_writers_on_one_record_file_leave_one_valid_record_and_no_litter(repo) -> None:
    """The Windows rename-over-a-file-another-process-holds case: eight writers for one branch at once."""
    work, records = repo
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(
            pool.map(
                lambda _: _write(work, records, "--branch", "main", "--remote", "origin"), range(8)
            )
        )
    assert [r.returncode for r in results] == [0] * 8, [r.stderr for r in results if r.returncode]
    rec = _record(records, "origin", "main")
    assert rec is not None and rec["status"] == "verified"
    assert [p.name for p in records.iterdir()] == ["origin__main.json"]


def test_a_record_file_held_open_for_a_moment_is_waited_for_not_failed(repo) -> None:
    """Deterministic version of the race (the eight-writer test above only sometimes catches a missing wait): on Windows a
    file another process holds open cannot be renamed over, so hold the record open for a moment and require the writer to
    wait it out. On other systems the rename simply works, and the test passes."""
    work, records = repo
    assert _write(work, records, "--branch", "main", "--remote", "origin").returncode == 0
    holder = open(records / "origin__main.json", "rb")
    threading.Timer(0.6, holder.close).start()
    done = _write(work, records, "--branch", "main", "--remote", "origin")
    holder.close()
    assert done.returncode == 0, done.stderr
    rec = _record(records, "origin", "main")
    assert rec is not None and rec["status"] == "verified"
    assert [p.name for p in records.iterdir()] == ["origin__main.json"]


def test_the_check_only_mode_writes_nothing(repo) -> None:
    """The old behaviour stays: without --write-record it is a check that prints and leaves nothing behind."""
    work, records = repo
    done = _run(work, "--branch", "main", "--remote", "origin")
    assert done.returncode == 0
    assert not list(records.iterdir())


@pytest.mark.skipif(
    shutil.which("bash") is None or not HOOK.exists(), reason="no bash or hook here"
)
def test_the_script_and_the_hook_write_the_same_record_for_the_same_push(
    repo, tmp_path: Path
) -> None:
    """Peirce's cheapest disproof of 'one writer is enough': two paths must not disagree about one push."""
    work, records = repo
    seat = tmp_path / "seat"
    seat.mkdir()
    bash = next(
        (
            c
            for c in (
                r"C:\Program Files\Git\bin\bash.exe",
                "/usr/bin/bash",
                shutil.which("bash") or "",
            )
            if c and Path(c).exists() and "System32" not in c
        ),
        None,
    )
    if bash is None:
        pytest.skip("no POSIX bash")
    (tmp_path / "home").mkdir()
    env = dict(
        os.environ,
        HOME=str(tmp_path / "home"),
        DIVINEOS_HOME=str(seat),
        PUSH_VERIFY_SLEEP="0",
        PUSH_VERIFY_MAX_RETRIES="1",
    )
    subprocess.run(
        [bash, str(HOOK)],
        input=json.dumps({"tool_name": "Bash", "tool_input": {"command": "git push origin main"}}),
        capture_output=True,
        text=True,
        cwd=str(work),
        env=env,
        timeout=180,
    )
    _write(work, records, "--branch", "main", "--remote", "origin", "--source", "hook")
    from_hook = json.loads(
        (seat / "push_verified" / "origin__main.json").read_text(encoding="utf-8")
    )
    from_script = _record(records, "origin", "main")
    assert from_script is not None
    for field in ("status", "sha", "remote_tip", "branch", "remote"):
        assert from_hook[field] == from_script[field], field
    assert set(from_hook) <= set(from_script)
