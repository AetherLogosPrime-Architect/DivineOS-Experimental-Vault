"""Every change to the machinery carries a root-cause line, whatever its title says.

The hole this pins: the gate judged the commit TITLE, so a real fix titled
"The exit a gate prints is now an exit every gate honours" printed "not a
fix-shaped commit; gate does not apply" and passed. Dad, 2026-10-07: "now lets
fix it". The gate now also judges the changed paths.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

from check_root_cause_audit import check_message, machinery_line_problem  # noqa: E402

TITLE = "The exit a gate prints is now an exit every gate honours\n\n"
REASON = "the printed exit was not on the other gate's list, so each blocked the other"


def test_machinery_change_with_no_line_is_refused() -> None:
    code, diag = check_message(TITLE + "body text", ["src/divineos/core/x.py"])
    assert code == 1
    assert "Root cause:" in diag and "No fault fixed:" in diag


def test_root_cause_line_passes() -> None:
    msg = TITLE + f"Root cause: {REASON}."
    assert check_message(msg, [".claude/hooks/a.sh"])[0] == 0


def test_no_fault_fixed_line_passes() -> None:
    msg = TITLE + "No fault fixed: this adds a new capability and repairs nothing that was broken."
    assert check_message(msg, ["scripts/new_tool.py"])[0] == 0


def test_empty_label_is_refused() -> None:
    assert check_message(TITLE + "Root cause: none", ["src/divineos/a.py"])[0] == 1


def test_docs_tests_letters_only_commit_is_exempt() -> None:
    paths = ["docs/drafts/a.md", "tests/test_a.py", "family/letters/b.md", "dreams/aether/c.md"]
    assert check_message(TITLE, paths)[0] == 0


def test_merge_and_auto_commit_are_exempt() -> None:
    assert machinery_line_problem("Merge branch 'main' into x", ["src/divineos/a.py"]) is None
    assert machinery_line_problem("auto-commit (post-extract): wip", ["src/divineos/a.py"]) is None


def test_no_paths_given_keeps_the_old_title_only_behaviour() -> None:
    assert check_message(TITLE)[0] == 0


def test_fix_titled_commit_still_needs_the_audit_trailer() -> None:
    msg = "fix: something\n\nRoot cause: " + REASON
    assert check_message(msg, ["src/divineos/a.py"])[0] == 1
