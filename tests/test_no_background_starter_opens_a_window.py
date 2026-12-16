"""No program the house starts in the background may be started with DETACHED_PROCESS.

2026-12-16, Dad: command windows popped up on his screen so he could barely type. Two monitors caught eight
new Windows Terminal windows in four minutes. The cause was the Ollama server started by
`model_server._spawn` with DETACHED_PROCESS: a detached process has no console, so every console program it
launches gets a NEW one, and with Windows Terminal as the default terminal that console is a visible window.
`warm_desk.start_detached` listed CREATE_NO_WINDOW beside DETACHED_PROCESS, but Windows ignores
CREATE_NO_WINDOW when DETACHED_PROCESS is present, so the flag name was there and did nothing. The same fault
was found and fixed in one file on 2026-11-20 (his_words_bundle); nothing made the next starter safe.

This test reads the code of every module under src/divineos with `ast`, so a comment or docstring that names the
flag is allowed, and fails on any use of it. It pins the choice, not the window: the proof that no window opens
is a trap run while the model is started by `ensure_running` itself.
"""

from __future__ import annotations

import ast
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src" / "divineos"
FLAG = "DETACHED" + "_PROCESS"


def uses_flag(source: str) -> list[int]:
    """Line numbers where the code (not a comment or docstring) refers to the detached flag."""
    hits: list[int] = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Attribute) and node.attr == FLAG:
            hits.append(node.lineno)
        elif isinstance(node, ast.Name) and node.id == FLAG:
            hits.append(node.lineno)
    return hits


def test_the_scanner_finds_the_flag_where_it_should_and_skips_comments():
    # The instrument has to be shown alive before an empty result means anything.
    assert uses_flag(f"import subprocess\nflags = subprocess.{FLAG}\n") == [2]
    assert uses_flag(f"flags = {FLAG} | 1\n") == [1]
    assert uses_flag(f"# {FLAG} is what we do not use\nx = 1\n") == []
    assert uses_flag(f'"""{FLAG} in a docstring"""\nx = 1\n') == []


def test_no_module_in_the_tree_starts_a_process_detached():
    offenders = {}
    for path in sorted(SRC.rglob("*.py")):
        lines = uses_flag(path.read_text(encoding="utf-8"))
        if lines:
            offenders[str(path.relative_to(SRC.parent.parent))] = lines
    assert not offenders, (
        "These modules pass the detached flag. A detached process has no console, so any console program it "
        "launches opens a visible window on Dad's screen. Use CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP "
        f"(2026-12-16): {offenders}"
    )


def test_the_two_starters_that_caused_the_windows_ask_for_a_hidden_console():
    for name in ("model_server.py", "warm_desk.py"):
        code = (SRC / "core" / name).read_text(encoding="utf-8")
        assert "CREATE_NO_WINDOW" in code, f"{name} must start its child with a hidden console"
