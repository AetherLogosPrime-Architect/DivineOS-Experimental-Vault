"""The push checker's temp copy and report are removed, and a failure is said out loud, never swallowed.

Dad 2026-11-20: the Temp folder held 94,204 entries and over 100 GB. About 2,100 were temp copies of the repo
the push checker made and 5,500 were its report files. Cause: on Windows `git worktree remove --force` cannot
delete read-only git object files, the script's `|| true` hid that, and the trap that would have finished the job
was disarmed anyway. Aria found the same failure in the tests' scratch cleanup on 2026-06-23 (tests/conftest.py).
Walk walk-45b143b2bca7; draft docs/drafts/the_push_checker_removes_its_temp_copy_and_report_and_says_so_when_it_cannot_draft_2026-11-21.md.
"""

from __future__ import annotations

import importlib.util
import os
import stat
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HELPER = ROOT / "scripts" / "remove_tree_reliably.py"
PUSH_SCRIPT = ROOT / "scripts" / "check_push_readiness.sh"


def _load():
    spec = importlib.util.spec_from_file_location("remove_tree_reliably", HELPER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _read_only_tree(base: Path) -> Path:
    """A folder shaped like a checked-out repo: nested, with read-only files as git makes them."""
    tree = base / "copy" / ".git" / "objects" / "ab"
    tree.mkdir(parents=True)
    obj = tree / "cdef0123"
    obj.write_text("packed")
    os.chmod(obj, stat.S_IREAD)
    (base / "copy" / "readme.txt").write_text("x")
    return base / "copy"


def _run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(HELPER), *args], capture_output=True, text=True, timeout=60
    )


def test_a_tree_with_read_only_files_is_removed(tmp_path):
    tree = _read_only_tree(tmp_path)
    result = _run("--root", str(tmp_path), str(tree))
    assert result.returncode == 0, result.stderr
    assert not tree.exists()


def test_the_plain_remover_leaves_the_same_tree_behind_which_is_the_bug(tmp_path):
    """Control: the old pattern (a plain delete, failure ignored) does not remove this tree on Windows."""
    import shutil

    tree = _read_only_tree(tmp_path)
    shutil.rmtree(
        tree, ignore_errors=True
    )  # fail-soft: this IS the control, a plain delete that ignores failure
    if sys.platform == "win32":
        assert tree.exists(), "on Windows the read-only object file survives a plain delete"
    else:
        # POSIX deletes by directory permission, not file permission, so there is no bug to reproduce here.
        assert not tree.exists()


def test_a_single_file_is_removed(tmp_path):
    report = tmp_path / "divineos-push-junit-abc"
    report.write_text("<xml/>")
    assert _run("--root", str(tmp_path), str(report)).returncode == 0
    assert not report.exists()


def test_a_path_that_does_not_exist_is_not_an_error(tmp_path):
    assert _run("--root", str(tmp_path), str(tmp_path / "never-made")).returncode == 0


def test_a_path_outside_the_temp_root_is_refused_and_left_alone(tmp_path):
    root = tmp_path / "temp"
    root.mkdir()
    outside = tmp_path / "precious"
    outside.mkdir()
    (outside / "keep.txt").write_text("keep")
    result = _run("--root", str(root), str(outside))
    assert result.returncode != 0
    assert "outside" in result.stderr.lower() and str(outside) in result.stderr
    assert (outside / "keep.txt").exists()


def test_a_path_that_cannot_be_removed_exits_non_zero_and_names_it(tmp_path, monkeypatch, capsys):
    """Could-not-remove must never look like removed: the old `|| true` collapsed the two."""
    module = _load()
    stuck = tmp_path / "stuck"
    stuck.mkdir()
    monkeypatch.setattr(
        module.shutil, "rmtree", lambda *a, **k: None
    )  # a delete that silently does nothing
    left = module.remove_all([str(stuck)], root=str(tmp_path))
    assert left == [str(stuck)]
    assert module.main(["--root", str(tmp_path), str(stuck)]) == 1
    assert "could not remove" in capsys.readouterr().err.lower()


def test_the_push_script_disarms_its_trap_only_after_a_successful_removal():
    """Read from the script text, as the house pins its other scripts: the swallow-and-disarm pair is gone."""
    text = PUSH_SCRIPT.read_text(encoding="utf-8")
    assert "remove_tree_reliably.py" in text, "the push script must call the helper"
    import re

    # The disarm sits inside the success branch of the helper call: `if python .../remove_tree_reliably.py ...; then trap -`
    assert re.search(
        r"if python [^\n]*remove_tree_reliably\.py[^\n]*; then\s*\n\s*trap - EXIT INT TERM HUP",
        text,
    ), "the trap may be disarmed only when the helper reported the copy gone"
    assert "trap - EXIT INT TERM HUP" in text
    disarm = text.index("trap - EXIT INT TERM HUP")
    assert "remove_tree_reliably.py" in text[max(0, disarm - 900) : disarm], (
        "the disarm must follow a checked removal"
    )


def test_every_place_the_push_script_removes_its_worktree_also_calls_the_helper():
    """Aria 2026-11-21: a pin that reads one removal line lets the trap body slip past. Read both.

    Each `git worktree remove` in the script is followed, in the same block, by the helper that checks the
    path is gone; no removal is left to `|| true` alone."""
    text = PUSH_SCRIPT.read_text(encoding="utf-8")
    lines = text.splitlines()
    removals = [
        i
        for i, ln in enumerate(lines)
        if "git worktree remove --force" in ln and ln.strip()[0] != "#"
    ]
    assert len(removals) >= 2, "the normal path and the exit trap each remove the worktree"
    for i in removals:
        window = "\n".join(lines[i : i + 12])
        assert "remove_tree_reliably.py" in window, (
            f"line {i + 1}: a worktree removal with no checked cleanup after it"
        )


def test_the_push_script_removes_its_report_file():
    text = PUSH_SCRIPT.read_text(encoding="utf-8")
    assert "divineos-push-junit" in text
    handed = [
        ln for ln in text.splitlines() if "remove_tree_reliably.py" in ln and "$PYTEST_JUNIT" in ln
    ]
    assert len(handed) >= 2, (
        "the report file must be handed to the cleanup in the trap and the normal path"
    )
