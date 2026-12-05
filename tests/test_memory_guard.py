"""A heavy job does not start while memory is near the ceiling (Dad 2026-12-05, after a run froze his computer).

The memory check existed and was wired to the push script only. These pin the other doors: which commands count as
a heavy job (by the program that runs, never by words in the line) and what the refusal says.
"""

import pytest

from divineos.core import memory_guard


def _full(job):
    return (
        False,
        f"[system_load_check] REFUSED: only 1.0 GB available for {job}; machine at 97% used.",
    )


def _roomy(job):
    return True, "[system_load_check] Memory OK"


@pytest.mark.parametrize(
    "command, job",
    [
        ("pytest tests/test_x.py -q", "pytest"),
        ("python -m pytest tests/test_x.py", "pytest"),
        ("PYTHONPATH=src python -m pytest tests/test_x.py -q", "pytest"),
        ("timeout 300 pytest tests/test_x.py", "pytest"),
        ("python -m mypy src/divineos", "mypy"),
        ("mypy src", "mypy"),
        ("bash scripts/precommit.sh", "precommit.sh"),
        ("cd /tmp/x && bash scripts/check_push_readiness.sh", "check_push_readiness.sh"),
    ],
)
def test_a_command_that_runs_a_heavy_program_is_found(command, job):
    assert memory_guard.heavy_job_in(command) == job


@pytest.mark.parametrize(
    "command",
    [
        "ls tests/pytest_notes",
        "grep -n pytest scripts/precommit.sh",
        "git commit -m 'pytest and mypy are slow'",
        "echo mypy",
        "cat scripts/precommit.sh",
        "python -c 'print(1)'",
        "git status",
    ],
)
def test_a_command_that_only_mentions_a_heavy_program_is_not_one(command):
    assert memory_guard.heavy_job_in(command) is None


def test_a_full_machine_refuses_a_heavy_job_with_the_numbers():
    reason = memory_guard.decide("pytest tests/test_x.py", check=_full)
    assert reason is not None
    assert "97% used" in reason and "95 percent" in reason


def test_a_roomy_machine_lets_a_heavy_job_through():
    assert memory_guard.decide("pytest tests/test_x.py", check=_roomy) is None


def test_a_command_that_is_not_heavy_never_asks_the_machine():
    def boom(job):
        raise AssertionError("the memory check must not run for a light command")

    assert memory_guard.decide("git status", check=boom) is None
