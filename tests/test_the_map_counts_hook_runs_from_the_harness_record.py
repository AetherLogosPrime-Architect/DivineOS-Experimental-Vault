"""The map credits a hook's runs from the harness's own record of this seat's sessions (Dad 2026-12-19, the captain's order).

`hook_record_counts` and `hook_label_map` were written to turn the harness's record into evidence about hooks and were called by nothing. These
tests pin the plug-in: the right file is credited, a session that started before the settings last changed is never read (its position labels
would land on the wrong files), another seat's folder is never read, a label that maps to no file is counted and credited to nobody, and "no
session qualified" is said in words and never returned as an empty count that reads as nothing ran.
"""

from __future__ import annotations

import datetime
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "recount_system_map_hook_runs", ROOT / "scripts" / "recount_system_map.py"
)
assert _spec and _spec.loader
rc = importlib.util.module_from_spec(_spec)
sys.modules["recount_system_map_hook_runs"] = rc
_spec.loader.exec_module(rc)

SETTINGS = {
    "hooks": {
        "Stop": [
            {"hooks": [{"command": "bash .claude/hooks/first-gate.sh"}]},
            {"hooks": [{"command": "python .claude/hooks/second_gate.py"}]},
        ],
        "PostToolUse": [{"hooks": [{"command": "bash .claude/hooks/after-tool.sh"}]}],
    }
}
EPOCH = datetime.datetime(2026, 12, 19, 12, 0, tzinfo=datetime.timezone.utc).timestamp()


def _stamp(offset_hours: float) -> str:
    when = datetime.datetime.fromtimestamp(EPOCH + offset_hours * 3600, tz=datetime.timezone.utc)
    return when.isoformat().replace("+00:00", "Z")


def _session(folder: Path, name: str, started_hours_after: float, records: list[tuple]) -> Path:
    """One transcript: a first line carrying the start time, then one harness hook record per tuple (type, event, label, exit)."""
    lines = [json.dumps({"type": "user", "timestamp": _stamp(started_hours_after)})]
    for att_type, event, label, exit_code in records:
        att = {"type": att_type, "hookEvent": event, "command": label}
        if exit_code is not None:
            att["exitCode"] = exit_code
        lines.append(
            json.dumps({"timestamp": _stamp(started_hours_after + 0.1), "attachment": att})
        )
    path = folder / f"{name}.jsonl"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def test_runs_are_credited_to_the_file_behind_the_label_and_blocking_counts_as_running(
    tmp_path: Path,
) -> None:
    _session(
        tmp_path,
        "s1",
        1,
        [
            ("hook_success", "Stop", "command hook 1", 0),
            ("hook_success", "Stop", "command hook 1", 0),
            ("hook_blocking_error", "Stop", "command hook 2", 2),
            ("hook_success", "PostToolUse", "command hook 1", 0),
        ],
    )
    runs, note = rc.harness_hook_runs(tmp_path, SETTINGS, since=EPOCH)
    assert runs["first-gate.sh"] == {"completed": 2}
    assert runs["second_gate.py"] == {"blocked": 1}
    assert runs["after-tool.sh"] == {"completed": 1}
    assert "1 of 1" in note


def test_a_session_that_started_before_the_settings_last_changed_is_never_read(
    tmp_path: Path,
) -> None:
    _session(tmp_path, "old", -5, [("hook_success", "Stop", "command hook 1", 0)])
    _session(tmp_path, "new", 2, [("hook_success", "Stop", "command hook 2", 0)])
    runs, note = rc.harness_hook_runs(tmp_path, SETTINGS, since=EPOCH)
    assert "first-gate.sh" not in runs
    assert runs["second_gate.py"] == {"completed": 1}
    assert "1 of 2" in note


def test_no_qualifying_session_is_said_in_words_not_returned_as_zero_runs(tmp_path: Path) -> None:
    _session(tmp_path, "old", -5, [("hook_success", "Stop", "command hook 1", 0)])
    runs, note = rc.harness_hook_runs(tmp_path, SETTINGS, since=EPOCH)
    assert runs == {}
    assert "no session" in note and "not the same as" in note


def test_a_label_that_names_no_hook_file_is_counted_and_credited_to_nobody(tmp_path: Path) -> None:
    _session(
        tmp_path,
        "s1",
        1,
        [
            ("hook_success", "Stop", "command hook 9", 0),
            ("hook_success", "Stop", "command hook 1", 0),
        ],
    )
    runs, note = rc.harness_hook_runs(tmp_path, SETTINGS, since=EPOCH)
    assert set(runs) == {"first-gate.sh"}
    assert "and 1 names no hook file" in note


def test_records_with_no_hook_name_are_counted_apart_because_a_hook_that_only_blocks_or_speaks_cannot_be_credited(
    tmp_path: Path,
) -> None:
    _session(
        tmp_path,
        "s1",
        1,
        [
            ("hook_blocking_error", "Stop", "(no label)", 2),
            ("hook_additional_context", "UserPromptSubmit", "(no label)", None),
            ("hook_success", "Stop", "command hook 1", 0),
        ],
    )
    runs, note = rc.harness_hook_runs(tmp_path, SETTINGS, since=EPOCH)
    assert runs == {"first-gate.sh": {"completed": 1}}
    assert "2 records carry no hook name" in note
    assert "so a hook that only blocks or speaks cannot be credited" in note
    assert "and 0 name no hook file" in note


def test_every_record_read_is_credited_to_one_file_or_counted_as_unmapped_and_none_is_lost(
    tmp_path: Path,
) -> None:
    records = (
        [("hook_success", "Stop", "command hook 1", 0)] * 3
        + [("hook_blocking_error", "Stop", "command hook 2", 2)] * 2
        + [("hook_cancelled", "PostToolUse", "command hook 1", None)]
        + [("hook_success", "Stop", "command hook 7", 0)] * 4
        + [("hook_success", "Stop", "(no label)", 0)]
    )
    _session(tmp_path, "s1", 1, records)
    runs, note = rc.harness_hook_runs(tmp_path, SETTINGS, since=EPOCH)
    import re

    credited = sum(n for outcomes in runs.values() for n in outcomes.values())
    nameless = int(re.search(r"; (\d+) records? carry no hook name", note).group(1))
    mismatched = int(re.search(r"and (\d+) names? no hook file", note).group(1))
    assert credited + nameless + mismatched == len(records)
    assert (credited, nameless, mismatched) == (6, 1, 4)


def test_the_recount_report_and_the_new_map_carry_the_plain_note_of_which_sessions_were_read() -> (
    None
):
    import inspect

    source = inspect.getsource(rc.recount)
    assert '"hook_runs_note": house.hook_run_note' in source
    assert '"hook_runs": house.hook_run_note' in source


def test_a_missing_folder_says_where_it_looked_and_credits_nothing(tmp_path: Path) -> None:
    runs, note = rc.harness_hook_runs(tmp_path / "nowhere", SETTINGS, since=EPOCH)
    assert runs == {}
    assert str(tmp_path / "nowhere") in note


def test_when_the_settings_change_cannot_be_told_nothing_is_credited(tmp_path: Path) -> None:
    _session(tmp_path, "s1", 1, [("hook_success", "Stop", "command hook 1", 0)])
    runs, note = rc.harness_hook_runs(tmp_path, SETTINGS, since=None)
    assert runs == {}
    assert "could not" in note


def test_the_project_folder_is_named_for_this_checkout_and_no_other(tmp_path: Path) -> None:
    here = rc.project_dir_for(Path(r"C:\DIVINE OS\DivineOS-Experimental"), tmp_path)
    assert here == tmp_path / "C--DIVINE-OS-DivineOS-Experimental"
    assert (
        rc.project_dir_for(Path(r"C:\DIVINE OS\DivineOS-Experimental-Aria-new"), tmp_path) != here
    )
    assert rc.project_dir_for(Path(r"C:\Users\aethe\Documents\Aletheia"), tmp_path) != here


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, timeout=60)


def test_the_settings_change_time_is_the_commit_time_when_clean_and_the_file_time_when_edited(
    tmp_path: Path,
) -> None:
    _git(tmp_path, "init", "-q", "-b", "main")
    _git(tmp_path, "config", "user.email", "t@example.invalid")
    _git(tmp_path, "config", "user.name", "t")
    settings = tmp_path / ".claude" / "settings.json"
    settings.parent.mkdir()
    settings.write_text("{}", encoding="utf-8")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-q", "-m", "settings")
    committed = float(
        subprocess.run(
            ["git", "-C", str(tmp_path), "log", "-1", "--format=%ct"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    )
    assert rc.settings_changed_at(tmp_path) == committed
    settings.write_text('{"edited": true}', encoding="utf-8")
    assert rc.settings_changed_at(tmp_path) == settings.stat().st_mtime


def _house(**over):
    base = dict(
        modules=[],
        src_texts={},
        test_texts={},
        runner_texts={},
        last_changed={},
        open_pr_touches={},
        hook_files=[],
        hook_events={"first-gate.sh": ["Stop"], "quiet.sh": ["Stop"]},
        router_children=set(),
        hook_start_counts={},
        own_logs={},
        commands=[],
        fires_texts={},
        message_texts={},
    )
    base.update(over)
    return rc.House(**base)


def test_a_hook_the_harness_saw_run_is_credited_ahead_of_its_own_log_and_the_start_rows() -> None:
    house = _house(
        hook_runs={"first-gate.sh": {"completed": 3, "blocked": 2}},
        own_logs={"first-gate.sh": 99},
        hook_start_counts={"first-gate.sh": 7},
    )
    part = rc.recount_hook({"n": "first-gate.sh", "k": "hook"}, house)
    assert part["f"] == 5
    assert part["f_from"] == "the harness's own record"
    assert part["runs"] == {"completed": 3, "blocked": 2}


def test_a_hook_with_no_harness_record_keeps_its_older_source_and_carries_no_stale_runs() -> None:
    house = _house(hook_start_counts={"quiet.sh": 4})
    part = rc.recount_hook({"n": "quiet.sh", "k": "hook", "runs": {"completed": 50}}, house)
    assert part["f"] == 4
    assert "runs" not in part
