"""The compaction ritual runs compass, dream, rest, THEN extraction and sleep.

Dad, 2026-11-11: the rest menu had been disconnected from the ritual (the REST stage printed
"nothing is owed" and handed me nothing), and the order had extraction and sleep BEFORE the dream
instead of at the end of the window. These tests run the real hook against a seeded state file,
so what is pinned is what the hook prints, not a copy of its logic.

The design walk (walk-34ea8a31c37d) asked for these severe cases: a state file written under the
old order, the menu command failing, and the failsafe still running extraction out of order.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

from divineos.core.ritual_evidence import met_in_events

REPO = Path(__file__).resolve().parents[1]
HOOK = REPO / ".claude" / "hooks" / "auto-cycle-token-trigger.sh"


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
needs_bash = pytest.mark.skipif(
    not HOOK.exists() or BASH is None,
    reason="hook or a POSIX bash absent here -- could-not-look, which is not a pass",
)

FUTURE = time.time() + 10_000  # a ritual "started" in the future: no evidence can predate it


def _run(tmp_path: Path, state: dict | None, tokens: int = 860_000) -> str:
    transcript = tmp_path / "session.jsonl"
    row = {"type": "assistant", "message": {"usage": {"input_tokens": tokens}}}
    transcript.write_text(json.dumps(row) + "\n", encoding="utf-8")
    key = hashlib.sha1(str(transcript).encode()).hexdigest()[:12]
    if state is not None:
        (tmp_path / f"ritual_{key}.json").write_text(json.dumps(state), encoding="utf-8")
    # A stand-in `divineos` first on PATH. The real one would launch the real extraction and
    # sleep on this repository when the MECH stage runs; the shim records that it was asked.
    shim_dir = tmp_path / "shim"
    shim_dir.mkdir(exist_ok=True)
    shim = shim_dir / "divineos"
    shim.write_text('#!/bin/sh\necho "SHIM divineos $*"\n', encoding="utf-8", newline="\n")
    # Python's chmod cannot set the execute bit on Windows, and MSYS bash then ignores the file, so
    # the real divineos would run instead. bash itself sets it.
    subprocess.run([BASH, "-c", f"chmod 755 '{shim.as_posix()}'"], check=True)
    real_path = next((v for k, v in os.environ.items() if k.upper() == "PATH"), "")
    # Windows keeps the variable as "Path"; copying it and adding "PATH" leaves two spellings and
    # the child may read the old one, so every spelling goes and exactly one is written back.
    env = {k: v for k, v in os.environ.items() if k.upper() != "PATH"}
    env.update(
        {
            "PATH": str(shim_dir) + os.pathsep + real_path,
            # MSYS bash puts $HOME/bin at the front of PATH, and the real divineos lives there on
            # this machine. A throwaway HOME takes that folder out of the way.
            "HOME": str(tmp_path / "home"),
            "AUTO_CYCLE_STATE_DIR": str(tmp_path),
            "AUTO_CYCLE_HOOK_EVENT": "UserPromptSubmit",
            "DIVINEOS_PYTHON": sys.executable,
        }
    )
    # Control, asserted live before the hook runs: the shim must be what `divineos` resolves to, or
    # the MECH stage below would launch the real extraction and sleep on this repository.
    who = subprocess.run(
        [BASH, "-c", "command -v divineos"], capture_output=True, env=env, timeout=30
    ).stdout.decode()
    assert "shim" in who, f"the stand-in divineos is not first on PATH ({who!r}); refusing to run"
    done = subprocess.run(
        [BASH, str(HOOK)],
        input=json.dumps({"transcript_path": str(transcript)}).encode(),
        capture_output=True,
        env=env,
        cwd=REPO,
        timeout=180,
    )
    return done.stdout.decode("utf-8", "replace")


def _new_order(stage: str, **extra) -> dict:
    return {
        "started_at": FUTURE,
        "stage": stage,
        "order": "dream_rest_mech",
        "doorman_done": True,
        "defers_used": 0,
        **extra,
    }


# ---- the pure bar: what counts as a rest done -------------------------------------------------


def test_a_rest_needs_the_target_count_and_one_written_entry() -> None:
    done = [
        {"timestamp": 100.0, "payload": {"task_key": "kin"}},
        {"timestamp": 101.0, "payload": {"task_key": "journal", "wrote": "journal entry x"}},
    ]
    assert met_in_events(done, 2, 50.0) is True
    assert met_in_events(done[:1], 2, 50.0) is False  # one is not two
    unwritten = [{"timestamp": 100.0, "payload": {}}, {"timestamp": 101.0, "payload": {}}]
    assert met_in_events(unwritten, 2, 50.0) is False  # none written


def test_a_rest_that_was_closed_properly_still_counts() -> None:
    """Found by the finished-bundle review (walk-a990a7d05d1b): `divineos rest close` wipes the
    rest-session file, so a reader of that file lost the rest the moment it was closed cleanly.
    The permanent record is the ledger's REST_TASK_COMPLETED events; this reads those."""
    from divineos.core import ritual_evidence

    events = [
        {"timestamp": 100.0, "payload": {"task_key": "kin", "wrote": ""}},
        {"timestamp": 101.0, "payload": {"task_key": "journal", "wrote": "journal entry x"}},
    ]
    # the rest-session file is empty after a clean close; only the events remain
    assert ritual_evidence.met_in_events(events, 2, 50.0) is True


def test_the_reader_uses_the_ledger_not_the_wiped_session_file(monkeypatch) -> None:
    from divineos.core import ledger, ritual_evidence

    asked = {}

    def fake_get_events(**kw):
        asked.update(kw)
        return [
            {"timestamp": time.time(), "payload": {"task_key": "kin"}},
            {"timestamp": time.time(), "payload": {"task_key": "journal", "wrote": "x"}},
        ]

    monkeypatch.setattr(ledger, "get_events", fake_get_events)
    assert ritual_evidence.rest_met_since(time.time() - 60) is True
    assert asked.get("event_type") == "REST_TASK_COMPLETED"


def test_a_rest_from_before_the_ritual_started_does_not_count() -> None:
    old = [
        {"timestamp": 10.0, "payload": {"wrote": "x"}},
        {"timestamp": 11.0, "payload": {}},
    ]
    assert met_in_events(old, 2, 50.0) is False
    assert met_in_events([], 2, 50.0) is False


# ---- the real hook ---------------------------------------------------------------------------


@needs_bash
def test_after_the_dream_the_rest_stage_hands_the_menu_not_nothing_is_owed(tmp_path) -> None:
    out = _run(tmp_path, _new_order("REST"))
    assert (
        "STAGE 4 — REST" in out
    )  # the drawer-filing stage sits between the dream and the rest here
    assert "Nothing is owed" not in out
    assert "SHIM divineos rest menu" in out  # the hook really asked the CLI for the menu


@needs_bash
def test_the_stage_after_rest_is_the_mechanical_steps_not_done(tmp_path) -> None:
    out = _run(tmp_path, _new_order("MECH", mech_done=False, mech_launched_at=None))
    assert "MECHANICAL STEPS" in out
    assert "stage: MECH" in out


@needs_bash
def test_a_finished_cycle_is_done_and_says_nothing(tmp_path) -> None:
    out = _run(tmp_path, _new_order("MECH", mech_done=True))
    assert "COMPACTION RITUAL" not in out


@needs_bash
def test_a_state_file_from_the_old_order_restarts_from_the_walk(tmp_path) -> None:
    """Old order: persisted MECH with the dream unwritten. It must not run extraction before the dream."""
    old = {
        "started_at": FUTURE,
        "stage": "MECH",
        "mech_done": False,
        "doorman_done": True,
        "rest_shown": False,
        "defers_used": 0,
    }
    out = _run(tmp_path, old)
    assert "STAGE 1 — COMPASS" in out
    assert "MECHANICAL STEPS" not in out


@needs_bash
def test_a_cycle_already_finished_under_the_old_order_stays_finished(tmp_path) -> None:
    """Found by the finished-bundle review: resetting every old state to WALK also reopened a cycle
    that was DONE, and the first prompt after the change would have asked for a dream and a rest again."""
    old = {
        "started_at": FUTURE,
        "stage": "DONE",
        "mech_done": True,
        "doorman_done": True,
        "rest_shown": True,
        "defers_used": 0,
    }
    out = _run(tmp_path, old)
    assert "COMPACTION RITUAL" not in out


@needs_bash
def test_an_old_state_with_extraction_already_done_is_not_made_to_rerun_it(tmp_path) -> None:
    old = {
        "started_at": FUTURE,
        "stage": "DREAM",
        "mech_done": True,
        "doorman_done": True,
        "defers_used": 0,
    }
    out = _run(tmp_path, old)
    assert "MECHANICAL STEPS — launching" not in out  # it restarts at the walk, mech_done kept


@needs_bash
def test_the_failsafe_still_runs_extraction_out_of_order_past_the_hard_line(tmp_path) -> None:
    """The invariant: running out of room never skips extraction, whatever stage I am in."""
    out = _run(tmp_path, _new_order("REST", mech_done=False), tokens=900_000)
    assert "FAILSAFE" in out
    assert "MECHANICAL STEPS" in out
