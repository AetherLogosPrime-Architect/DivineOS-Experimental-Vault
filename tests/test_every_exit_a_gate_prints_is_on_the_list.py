"""The way out a gate prints must be a way out every other gate honours.

Dad, 2026-08-18: "no gate should ever be blocking its own remedy."

On 2026-10-07 the overdue-review gate printed `divineos prereg reviewing` as the
way to go and get evidence, and neither copy of the exit list held it. The
council gate refused it; the overdue gate refused the walks the council gate
wanted; Dad's bypass was the only door. The shell library says of itself that it
runs one incident behind and that the survey which would fix that has been
named as unrun three times. This is that survey, for the gate where it locked.

WHAT IT CANNOT SEE: it reads the text the overdue gate prints. A gate that builds
its message from parts, or prints an exit in only some branch, is not seen, and
only this one gate is surveyed. It also does not check that every gate CONSULTS
the list. Two hand-kept copies of the list exist (python and shell); both are
read, because blessing one and missing the other is how this stayed hidden.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from divineos.core.remedy_allowlist import is_remedy

REPO = Path(__file__).resolve().parents[1]
GATE = REPO / "src" / "divineos" / "hooks" / "pre_tool_use_gate.py"
SHELL_LIB = REPO / ".claude" / "hooks" / "lib" / "remedy_allowlist.sh"


def _bash() -> str:
    for candidate in (
        "C:/Program Files/Git/bin/bash.exe",
        "C:/Program Files/Git/usr/bin/bash.exe",
        "/bin/bash",
    ):
        if Path(candidate).exists():
            return candidate
    found = shutil.which("bash")
    if not found:
        pytest.skip("no bash available to exercise the hook library")
    return found


def _exits_the_overdue_gate_prints() -> list[str]:
    """Every `divineos prereg <verb>` the overdue gate's refusal names as a way out."""
    source = GATE.read_text(encoding="utf-8")
    start = source.index("def _check_overdue_prereg_block")
    end = source.index("def _check_ownership_block")
    verbs = sorted(set(re.findall(r"divineos prereg (\w+)", source[start:end])))
    return [f"divineos prereg {v}" for v in verbs]


def test_the_survey_finds_the_exits_it_should() -> None:
    """The probe can see: the exits it reads include ones everyone agrees are exits."""
    printed = _exits_the_overdue_gate_prints()
    assert "divineos prereg assess" in printed
    assert "divineos prereg reviewing" in printed


@pytest.mark.parametrize("command", _exits_the_overdue_gate_prints())
def test_the_python_list_honours_every_exit_the_overdue_gate_prints(command: str) -> None:
    assert is_remedy(command + " x --purpose y"), (
        f"python list refuses its own gate's exit: {command}"
    )


@pytest.mark.skipif(not SHELL_LIB.exists(), reason="the shell library is absent here")
@pytest.mark.parametrize("command", _exits_the_overdue_gate_prints())
def test_the_shell_list_honours_every_exit_the_overdue_gate_prints(command: str) -> None:
    """The council gate sources the SHELL copy, so this is the copy that locked."""
    # A match is signalled by `exit 0` from inside the sourced library, so the
    # marker after it prints only on a miss -- the same way test_remedy_allowlist
    # drives it. Git Bash is named outright: bare `bash` on this machine resolves
    # to the WSL relay and fails before the library is read, which made every
    # exit look refused on the first run of this very test.
    script = f'. "{SHELL_LIB.as_posix()}"\nremedy_pass_through "$(cat)"\necho NO_MATCH\n'
    result = subprocess.run(
        [_bash(), "-c", script],
        input=json.dumps({"tool_input": {"command": f"{command} x"}}),
        capture_output=True,
        text=True,
        cwd=str(REPO),
        timeout=60,
    )
    assert "NO_MATCH" not in result.stdout, f"shell list refuses its own gate's exit: {command}"
