"""The keyword-enforcement doorman must REFUSE an Edit that adds a regex to a registered gate (Aria, 2026-12-05;
walk-48f8d8ac5616).

Found by running it, the morning after the doorman failed to stop an edit that it exists to stop: for an Edit the
hook computed the pattern delta and then crashed on ``baseline_read`` (set only on the Write branch) at the line
that builds the refusal message. The hook's contract is fail-open on error, so the crash read as "nothing to
block" and exit 0 let the edit through, for every Edit that adds a regex, from the day that line was added
(2026-08-25) until now. No test ran the hook at all; the only test naming it is about another gate's stderr.

These tests are that missing proof, run through Git Bash resolved the way the house resolves it
(tests/_bash_resolver.py; bare ``bash`` is the WSL stub here). They hold the doorman to its three jobs:

- an Edit that ADDS a regex to a registered gate file is refused (exit 2, with the doorman's message);
- an Edit that adds nothing, to the same file, passes, and an Edit to an unregistered file passes (the controls
  that prove a refusal is a decision and not a crash that happens to exit non-zero);
- a crash inside the hook's Python is never mistaken for a pass in these tests: the refusal text must be present.
"""

import json
import subprocess
from pathlib import Path

import pytest

from tests._bash_resolver import bash_executable

REPO = Path(__file__).resolve().parent.parent
HOOK = REPO / ".claude" / "hooks" / "keyword-enforcement-doorman.sh"
REGISTERED = REPO / "src" / "divineos" / "core" / "correction_shape.py"
UNREGISTERED = REPO / "README.md"
BASH = bash_executable()

pytestmark = pytest.mark.skipif(BASH is None, reason="no working bash on this machine")

ADDS_A_PATTERN = 'extra = re.compile(r"some new regex pattern here")'


def _run(file_path: Path, old: str, new: str) -> subprocess.CompletedProcess:
    payload = {
        "tool_name": "Edit",
        "tool_input": {"file_path": str(file_path), "old_string": old, "new_string": new},
    }
    return subprocess.run(
        [BASH, str(HOOK)], input=json.dumps(payload), capture_output=True, text=True, cwd=str(REPO)
    )


def test_the_registered_file_really_is_registered_so_the_controls_below_mean_something():
    from divineos.core.keyword_enforcement_registry import matches_registry

    assert matches_registry("src/divineos/core/correction_shape.py", REPO) is not None
    assert matches_registry("README.md", REPO) is None


def test_an_edit_that_adds_a_regex_to_a_registered_gate_is_refused():
    out = _run(REGISTERED, "x = 1", ADDS_A_PATTERN)
    assert out.returncode == 2, out.stderr[-400:]
    assert "KEYWORD-ENFORCEMENT-DOORMAN" in out.stderr
    assert "NameError" not in out.stderr


def test_an_edit_that_adds_no_pattern_to_the_same_file_passes():
    out = _run(REGISTERED, "x = 1", "x = 2")
    assert out.returncode == 0, out.stderr[-400:]
    assert out.stderr.strip() == ""


def test_an_edit_that_adds_a_regex_to_an_unregistered_file_passes():
    out = _run(UNREGISTERED, "a", ADDS_A_PATTERN)
    assert out.returncode == 0, out.stderr[-400:]
    assert out.stderr.strip() == ""
