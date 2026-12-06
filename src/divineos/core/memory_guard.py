"""A heavy job does not start while memory is already near the ceiling.

Dad 2026-12-05: "whatever tests you are running need some capping.. you are maxing out the RAM and causing my
computer to freeze.. nothing should EVER be using more than 95% memory and even that is pushing it."

The memory check already existed (`system_load_check`, Andrew 2026-07-30) and was wired to ONE place, the push
readiness script. Every other way I start a heavy job (a hand-run pytest, mypy, the pre-commit script, the per-edit
test hook) went past it. The check was wired to a destination, not to the habit, and the habit was elsewhere.

This puts the same check in front of the other doors. A job is recognised by WHICH PROGRAM RUNS (the parsed command
segment), never by words in the line: `grep pytest notes.txt` runs grep, so it is not a test run. The ceiling and the
cost estimate live in `system_load_check` and are tunable there; its default ceiling for the projected use is 92%,
under the 95% line Dad named.
"""

from __future__ import annotations

from collections.abc import Callable

from divineos.core.command_parsing import (
    program_name,
    split_shell_segments,
    strip_command_prefixes,
)
from divineos.core.full_suite_by_hand import _pytest_args

# Programs whose run is heavy, by name once the path and extension are stripped.
HEAVY_PROGRAMS = {"pytest", "py.test", "mypy"}
# Scripts whose run starts a heavy job inside it (the checks and the push gate).
HEAVY_SCRIPTS = {"precommit.sh", "check_push_readiness.sh"}


_INTERPRETERS = {"python", "python3", "py"}
_SHELLS = {"bash", "sh"}


def _name(token: str) -> str:
    return program_name(token).lower()


def heavy_job_in(command: str) -> str | None:
    """The name of the heavy job this command starts, or None. By the program that runs, never by words in the
    line: the program is the first real word of a command segment, after any `timeout`, `nohup` or `cd &&` before
    it; for an interpreter it is the module after `-m`, and for a shell the script it is handed."""
    segments = split_shell_segments(command)
    if segments is None:
        segments = [command]
    for segment in segments:
        if _pytest_args(segment) is not None:  # the reader already vetted over six audit rounds
            return "pytest"
        tokens = strip_command_prefixes(segment)
        if not tokens:
            continue
        head = _name(tokens[0])
        if head in HEAVY_PROGRAMS or head in HEAVY_SCRIPTS:
            return head
        if head in _INTERPRETERS and len(tokens) >= 3 and tokens[1] == "-m":
            if _name(tokens[2]) in HEAVY_PROGRAMS:
                return _name(tokens[2])
        if head in _SHELLS and len(tokens) >= 2 and _name(tokens[1]) in HEAVY_SCRIPTS:
            return _name(tokens[1])
    return None


def decide(command: str, check: Callable[[str], tuple[bool, str]] | None = None) -> str | None:
    """The refusal text when this command starts a heavy job and memory is too full for it, else None."""
    job = heavy_job_in(command)
    if job is None:
        return None
    if check is None:
        from divineos.core.system_load_check import check_capacity

        check = check_capacity
    safe, message = check(job)
    if safe:
        return None
    # Situation and way out only; the history (why this exists) lives in the module docstring and the commit, so it is
    # not read back to me every time the check does its job (Tannen, walk-51ddb612ceb4).
    return (
        "THE MACHINE IS TOO FULL TO START THIS.\n\n"
        + message
        + "\n\nWait for what is running to finish, close what is not needed, or run a smaller piece (one test "
        "file, not the folder)."
    )
