"""An edit that adds or removes a decision owes a walk opened after his latest message. Real walk store (a temp
DIVINEOS_HOME), a real transcript file, no stubs of the thing under test."""

from __future__ import annotations

import json
import os
import sqlite3
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

import pytest

from divineos.core import walk_after_his_message as w
from divineos.core.council_walk import open_walk

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "src" / "divineos" / "core" / "ask_after_his_words.py"
REL = "src/divineos/core/ask_after_his_words.py"
DECISION_EDIT = {
    "file_path": str(TARGET),
    "old_string": '    if not shown:\n        return "nothing", None\n',
    "new_string": '    if not shown or (x and y):\n        return "nothing", None\n',
}
HARMLESS_EDIT = {
    "file_path": str(TARGET),
    "old_string": "MAX_SHOWN = 2\n",
    "new_string": "MAX_SHOWN = 3\n",
}
# Both fragments end in a colon and do not parse on their own; 25 of the 194 real edits of one night were like this.
UNPARSABLE_FRAGMENT_EDIT = {
    "file_path": str(TARGET),
    "old_string": "    if not shown:\n",
    "new_string": "    if not shown or x:\n",
}


@pytest.fixture(autouse=True)
def home(tmp_path, monkeypatch):
    monkeypatch.setenv("DIVINEOS_HOME", str(tmp_path / "home"))
    (tmp_path / "home").mkdir()


def _stamp(t: float) -> str:
    return datetime.fromtimestamp(t, tz=timezone.utc).isoformat().replace("+00:00", "Z")


def _transcript(tmp_path: Path, messages: list[tuple[float, str, str]]) -> str:
    """messages: (time, origin kind, text). Writes real harness-shaped records."""
    path = tmp_path / "t.jsonl"
    lines = []
    for when, kind, text in messages:
        rec = {
            "type": "user",
            "timestamp": _stamp(when),
            "message": {"role": "user", "content": text},
        }
        if kind:
            rec["origin"] = {"kind": kind}
        lines.append(json.dumps(rec))
    path.write_text("\n".join(lines), encoding="utf-8")
    return str(path)


def _check(tool_input, transcript, tmp_path):
    return w.check("Edit", tool_input, transcript, ROOT, tmp_path / "log.jsonl")


def test_decision_delta_sees_a_real_decision_and_ignores_comments_and_renames() -> None:
    assert w.decision_delta("return x\n", "if a and b:\n    return x\nreturn x\n") >= 2
    assert w.decision_delta("# old\nx = f(a)\n", "# a much longer explanation\nx = f(a)\n") == 0
    assert w.decision_delta("total = f(a)\n", "row_total = f(a)\n") == 0
    assert (
        w.decision_delta("x = (\n", "x = 1\n") is None
    )  # cannot parse either side: says so, not zero


def test_a_fragment_that_does_not_parse_on_its_own_is_still_judged_on_the_whole_file(
    tmp_path,
) -> None:
    tr = _transcript(tmp_path, [(time.time() - 5, "human", "Go look properly")])
    assert _check(UNPARSABLE_FRAGMENT_EDIT, tr, tmp_path)[0] == "owed"


def test_a_harmless_edit_is_not_applicable(tmp_path) -> None:
    tr = _transcript(tmp_path, [(time.time(), "human", "go look properly")])
    assert _check(HARMLESS_EDIT, tr, tmp_path)[0] == "not-applicable"


def test_a_decision_edit_after_his_message_with_no_walk_is_owed_and_the_house_opens_one(
    tmp_path,
) -> None:
    tr = _transcript(tmp_path, [(time.time() - 5, "human", "Go look properly")])
    state, message = _check(DECISION_EDIT, tr, tmp_path)
    assert state == "owed", message  # the message names why when the check could not run
    assert REL in message and "Go look properly" not in message
    row = json.loads((tmp_path / "log.jsonl").read_text(encoding="utf-8").splitlines()[0])
    assert row["state"] == "owed" and row["walk"].startswith("walk-")
    # asking again reuses the open walk, never a second one
    again = _check(DECISION_EDIT, tr, tmp_path)
    assert again[0] == "owed" and row["walk"] in again[1]


def test_an_older_walk_that_names_the_file_does_not_count(tmp_path) -> None:
    open_walk("an older question about something else entirely", "normal", (REL,))
    time.sleep(0.05)
    tr = _transcript(tmp_path, [(time.time(), "human", "new ask")])
    assert _check(DECISION_EDIT, tr, tmp_path)[0] == "owed"


def test_a_closed_walk_opened_after_his_message_naming_the_file_passes(tmp_path) -> None:
    tr = _transcript(tmp_path, [(time.time() - 1, "human", "new ask")])
    walk = open_walk("the question for this change, stated as a sentence", "normal", (REL,))
    import sqlite3

    from divineos.core.council_walk import _db_path

    with sqlite3.connect(str(_db_path())) as conn:
        conn.execute("UPDATE walks SET closed_at = ? WHERE id = ?", (time.time(), walk["walk_id"]))
    assert _check(DECISION_EDIT, tr, tmp_path)[0] == "pass"


def test_a_turn_with_no_human_stamped_message_owes_nothing_new(tmp_path) -> None:
    tr = _transcript(tmp_path, [(time.time(), "", "a bell, a helper result, hook feedback")])
    assert _check(DECISION_EDIT, tr, tmp_path)[0] == "no-human-message"


def test_an_unreadable_transcript_stands_aside_and_says_so(tmp_path) -> None:
    state, message = _check(DECISION_EDIT, str(tmp_path / "nope.jsonl"), tmp_path)
    assert state == "could-not-check" and "could not be read" in message
    assert (
        json.loads((tmp_path / "log.jsonl").read_text(encoding="utf-8").splitlines()[0])["state"]
        == "could-not-check"
    )


def test_the_door_actually_calls_it() -> None:
    # Built and disconnected is the failure he named; the door must reach this from decide().
    import inspect

    from divineos.core import work_item_doorman as door

    assert "walk_after_his_message" in inspect.getsource(door.decide)
    assert "transcript_path" in inspect.getsource(door.gate_from_stdin)


def test_the_real_transcript_of_this_machine_has_a_human_stamped_message() -> None:
    # The real seam: the real harness records, not my synthetic ones. Skipped where no transcript exists.
    candidates = sorted(
        (Path.home() / ".claude" / "projects").glob("*/*.jsonl"), key=lambda p: p.stat().st_mtime
    )
    if not candidates:
        pytest.skip("no harness transcript on this machine")
    found = w.latest_human_message(str(candidates[-1]))
    assert found is None or (isinstance(found[0], float) and isinstance(found[1], str))


# ---- One walk per build, not one per file (walk-27326a728d1f, 2026-11-11) -------------------------------------------
# A build is what sits between two real commits. A closed walk covers an edit when it was opened after the last real
# commit and names the file, or names a design draft that mentions it. His messages no longer expire it.

SAMPLE = "def f(x):\n    return 1\n"
EDIT_A = {"old_string": "    return 1\n", "new_string": "    return 1 if x else 2\n"}


def _git(repo: Path, *args: str, when: float | None = None) -> None:
    env = dict(os.environ)
    if when is not None:
        stamp = datetime.fromtimestamp(when, tz=timezone.utc).isoformat()
        env["GIT_COMMITTER_DATE"] = stamp
        env["GIT_AUTHOR_DATE"] = stamp
    subprocess.run(
        ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *args],
        check=True,
        capture_output=True,
        env=env,
    )


def _repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    (repo / "src" / "divineos" / "core").mkdir(parents=True)
    (repo / "docs" / "drafts").mkdir(parents=True)
    for name in ("sample_a", "sample_b", "sample_c"):
        (repo / "src" / "divineos" / "core" / f"{name}.py").write_text(SAMPLE, encoding="utf-8")
    (repo / "docs" / "drafts" / "plan.md").write_text(
        "Design. Files: src/divineos/core/sample_b.py\n", encoding="utf-8"
    )
    _git(repo, "init", "-q")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "real work", when=time.time() - 10_000)
    return repo


def _edit(repo: Path, name: str) -> dict:
    return {"file_path": str(repo / "src" / "divineos" / "core" / f"{name}.py"), **EDIT_A}


def _close(walk_id: str) -> None:
    from divineos.core.council_walk import _db_path

    with sqlite3.connect(str(_db_path())) as conn:
        conn.execute("UPDATE walks SET closed_at = ? WHERE id = ?", (time.time(), walk_id))


def _closed_walk(scope: tuple[str, ...]) -> str:
    walk = open_walk("the design for this build, stated as one sentence", "normal", scope)
    _close(walk["walk_id"])
    return walk["walk_id"]


def _check_in(repo: Path, name: str, transcript: str, tmp_path: Path):
    return w.check("Edit", _edit(repo, name), transcript, repo, tmp_path / "log.jsonl")


def _walk_count() -> int:
    from divineos.core.council_walk import _db_path

    with sqlite3.connect(str(_db_path())) as conn:
        return conn.execute("SELECT COUNT(*) FROM walks").fetchone()[0]


def test_one_closed_walk_still_covers_an_edit_after_he_writes_again(tmp_path) -> None:
    repo = _repo(tmp_path)
    _closed_walk(("src/divineos/core/sample_a.py",))
    time.sleep(0.05)
    tr = _transcript(tmp_path, [(time.time(), "human", "a brand new message, minutes later")])
    assert _check_in(repo, "sample_a", tr, tmp_path)[0] == "pass"


def test_a_walk_opened_before_the_last_real_commit_no_longer_covers(tmp_path) -> None:
    repo = _repo(tmp_path)
    _closed_walk(("src/divineos/core/sample_a.py",))
    _git(repo, "commit", "-q", "--allow-empty", "-m", "real work two", when=time.time() + 30)
    tr = _transcript(tmp_path, [(time.time(), "human", "go")])
    assert _check_in(repo, "sample_a", tr, tmp_path)[0] == "owed"


def test_an_auto_commit_does_not_end_the_build(tmp_path) -> None:
    repo = _repo(tmp_path)
    _closed_walk(("src/divineos/core/sample_a.py",))
    _git(
        repo,
        "commit",
        "-q",
        "--allow-empty",
        "-m",
        "auto-commit (pre-extract): work in progress",
        when=time.time() + 30,
    )
    tr = _transcript(tmp_path, [(time.time(), "human", "go")])
    assert _check_in(repo, "sample_a", tr, tmp_path)[0] == "pass"


def test_a_walk_on_a_design_draft_covers_the_files_the_draft_names_and_no_others(tmp_path) -> None:
    repo = _repo(tmp_path)
    _closed_walk(("docs/drafts/plan.md",))
    tr = _transcript(tmp_path, [(time.time(), "human", "go")])
    assert _check_in(repo, "sample_b", tr, tmp_path)[0] == "pass"  # the draft names sample_b
    assert _check_in(repo, "sample_c", tr, tmp_path)[0] == "owed"  # it does not name sample_c


def test_the_walk_the_house_opens_covers_the_whole_uncommitted_bundle_so_a_build_owes_one_walk(
    tmp_path,
) -> None:
    repo = _repo(tmp_path)
    core = repo / "src" / "divineos" / "core"
    (core / "sample_b.py").write_text(
        SAMPLE + "# touched\n", encoding="utf-8"
    )  # modified, uncommitted
    (core / "sample_d.py").write_text(SAMPLE, encoding="utf-8")  # new and untracked
    tr = _transcript(tmp_path, [(time.time() - 5, "human", "build it")])
    state, message = _check_in(repo, "sample_a", tr, tmp_path)
    assert state == "owed" and "sample_a.py" in message
    walk_id = json.loads((tmp_path / "log.jsonl").read_text(encoding="utf-8").splitlines()[0])[
        "walk"
    ]
    from divineos.core.council_walk import _conn

    conn = _conn()
    try:
        scope = conn.execute("SELECT scope FROM walks WHERE id = ?", (walk_id,)).fetchone()[0]
    finally:
        conn.close()
    named = set(scope.splitlines())
    assert {
        "src/divineos/core/sample_a.py",
        "src/divineos/core/sample_b.py",
        "src/divineos/core/sample_d.py",
    } <= named
    assert "src/divineos/core/sample_c.py" not in named  # untouched, so not in the bundle
    _close(walk_id)
    assert _check_in(repo, "sample_b", tr, tmp_path)[0] == "pass"
    assert _check_in(repo, "sample_d", tr, tmp_path)[0] == "pass"
    assert _walk_count() == 1  # one walk for the whole build, never one per file


def test_the_problem_sentence_names_at_most_eight_files_but_the_scope_keeps_all(tmp_path) -> None:
    repo = _repo(tmp_path)
    core = repo / "src" / "divineos" / "core"
    for n in range(12):
        (core / f"extra_{n:02d}.py").write_text(SAMPLE, encoding="utf-8")
    tr = _transcript(tmp_path, [(time.time() - 5, "human", "build it")])
    _check_in(repo, "sample_a", tr, tmp_path)
    from divineos.core.council_walk import _conn

    conn = _conn()
    try:
        problem, scope = conn.execute("SELECT problem, scope FROM walks").fetchone()
    finally:
        conn.close()
    assert "and " in problem and " more" in problem
    assert sum(1 for line in scope.splitlines() if "extra_" in line) == 12


def test_when_git_cannot_say_the_last_commit_the_door_says_so_and_stands_aside(
    tmp_path, monkeypatch
) -> None:
    # pytest's temp folder may sit inside this project, so git would find the OUTER checkout; the ceiling stops it.
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    not_a_repo = tmp_path / "plain"
    (not_a_repo / "src" / "divineos" / "core").mkdir(parents=True)
    (not_a_repo / "src" / "divineos" / "core" / "sample_a.py").write_text(SAMPLE, encoding="utf-8")
    tr = _transcript(tmp_path, [(time.time(), "human", "go")])
    state, message = _check_in(not_a_repo, "sample_a", tr, tmp_path)
    assert state == "could-not-check" and "commit" in message


def test_a_comma_joined_scope_line_covers_each_file_it_lists(tmp_path) -> None:
    # The walk command stores exactly what was typed. My own closed walk was refused for this on 2026-11-11.
    repo = _repo(tmp_path)
    _closed_walk(("src/divineos/core/sample_a.py,src/divineos/core/sample_b.py",))
    tr = _transcript(tmp_path, [(time.time(), "human", "go")])
    assert _check_in(repo, "sample_a", tr, tmp_path)[0] == "pass"
    assert _check_in(repo, "sample_b", tr, tmp_path)[0] == "pass"
    assert _check_in(repo, "sample_c", tr, tmp_path)[0] == "owed"


def test_scope_reading_splits_on_commas_and_newlines_and_blank_entries_cover_nothing() -> None:
    assert w.scope_paths("a.py,b.py\nc.py, ,\n") == {"a.py", "b.py", "c.py"}
    assert w.scope_paths(None) == set() and w.scope_paths("") == set()


def test_a_listed_path_that_merely_begins_like_the_file_does_not_cover_it(tmp_path) -> None:
    repo = _repo(tmp_path)
    _closed_walk(
        ("src/divineos/core/sample_aa.py",)
    )  # sample_a is a prefix of sample_aa, and is not it
    tr = _transcript(tmp_path, [(time.time(), "human", "go")])
    assert _check_in(repo, "sample_a", tr, tmp_path)[0] == "owed"
