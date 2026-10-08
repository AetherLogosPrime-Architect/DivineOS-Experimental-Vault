"""Stamping a pull request no longer rewrites the branch's commits.

Dad, 2026-10-07: "yes retire it", about the routine that went back through every
commit on a branch touching the reviewed files, stamped each with the review
note, rewrote history and force-pushed. His rule (Hard Rule 8, said five times):
commits never need the trailer, only the merge does. The server-side check
already reads a trailer from the PR body when a commit has none
(scripts/ci_check_guardrail_trailer.sh), so the rewrite changed every commit's
identity for nothing, and twice put old history over newer.

These pin that it is gone and cannot come back through the stamp command.
"""

from __future__ import annotations

import ast
import importlib.util
import inspect

import pytest

from divineos.cli import stamp_ready_command


def _code_names_and_imports() -> tuple[set[str], set[str], set[str]]:
    tree = ast.parse(inspect.getsource(stamp_ready_command))
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    imports = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.ImportFrom) and n.module:
            imports.add(n.module)
        elif isinstance(n, ast.Import):
            imports.update(a.name for a in n.names)
    strings = {
        n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)
    }
    return names, imports, strings


def test_the_stamp_command_does_not_reach_the_rewrite_routine() -> None:
    names, imports, _strings = _code_names_and_imports()
    assert "divineos.core.push_ready" not in imports
    assert "run_push_ready" not in names


def _executable_strings(source: str | None = None) -> list[str]:
    """Every string constant in the command's code, docstrings left out.

    Aria's cold read, 2026-10-07: the first version tested equality against
    short strings, so "git push --force-with-lease origin x" as ONE string
    slipped past it. Substring over everything that is not a docstring.
    """
    tree = ast.parse(source if source is not None else inspect.getsource(stamp_ready_command))
    docstrings = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef)):
            first = node.body[0] if node.body else None
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
                docstrings.add(id(first.value))
    return [
        n.value
        for n in ast.walk(tree)
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docstrings
    ]


@pytest.mark.parametrize(
    "forbidden", ["filter-branch", "--force", "git push", "git commit --amend"]
)
def test_the_stamp_command_never_asks_git_to_rewrite_history(forbidden: str) -> None:
    offenders = [s for s in _executable_strings() if forbidden in s]
    assert offenders == []


def test_the_pin_goes_red_when_the_rewrite_is_put_back() -> None:
    # The sabotage run, as a test: the same function over the real source with the
    # call put back as ONE long string. A pin that cannot see this cannot pass.
    sabotaged = inspect.getsource(stamp_ready_command) + (
        '\n_BROKEN = ["git", "-c", "x=y", "push --force-with-lease origin some/branch"]\n'
        '_ALSO = "git push --force-with-lease origin x"\n'
    )
    offenders = [s for s in _executable_strings(sabotaged) if "--force" in s]
    assert "git push --force-with-lease origin x" in offenders


def test_a_docstring_that_explains_the_retirement_is_not_an_offender() -> None:
    sourced = '"""We used to run git push --force-with-lease."""\nx = 1\n'
    assert _executable_strings(sourced) == []


def test_the_rewrite_routine_is_gone() -> None:
    assert importlib.util.find_spec("divineos.core.push_ready") is None


def test_the_command_over_it_is_gone() -> None:
    from divineos.cli import cli

    assert "push-ready" not in cli.commands
