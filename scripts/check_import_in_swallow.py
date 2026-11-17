#!/usr/bin/env python3
"""Resolve first-party imports that cannot succeed, where nothing will tell anyone.

THE CLASS, MEASURED BEFORE IT WAS BUILT. Three instances on 2026-08-25,
across two agents, all into bare excepts:

  - ``must_read.arm`` — the function is ``require_read``. Would have thrown
    AttributeError into my own handler and silently degraded a blocking alarm
    to nothing.
  - ``get_correction_text`` — never existed. Sat inside a deliberate
    ``except Exception: pass``, so the corrections-to-wins mirror would have
    reported success while closing nothing, forever.
  - Aria's, in the hook built to reward the discipline: an import from a
    module that does not exist, inside a bare except. It would have exited
    zero on every turn — registered, running, structurally incapable of
    speaking.

Aria named it a class rather than three incidents and offered it to me;
I took it. Her reasoning, and it is why this is cheap: the failure is
statically decidable. A name either exists in the target module or it does
not, and that is arithmetic rather than judgement.

WHY THE SWALLOW IS THE LOAD-BEARING HALF. An unresolvable import outside a
try-block is loud on the first run — the process dies and someone fixes it in
a minute. The same import inside a handler that catches ImportError or
Exception is the worst shape available: the code path is dead, the failure is
invisible, and every test that only asserts "it did not crash" stays green
forever. ``check_silent_swallow.py`` finds the handlers and never looks at
what is inside them; this looks inside.

THE SECOND HALF, ADDED 2026-11-16, AND WHY IT IS NOT A CONTRADICTION. "Loud on
the first run" is true of a MODULE-LEVEL import, which fails when the file is
imported, in every test that imports it. It is not true of an import inside a
FUNCTION BODY, which is silent until the function runs. Aether's circle gate
was imported by a house file and exercised by a test through that caller, and
would still have raised on first real use in another tree: its failing line,
``from divineos.core.post_reader import ollama_ask``, sat in a function with
no try at all, and the tests replaced that function. Wired by every test the
house had, and dead. So a first-party import inside a function that cannot
resolve is now found too, and module level stays unflagged on purpose.

NOTHING RAN THIS. It had tests and a docstring and no caller: not in the
commit step, not in the push check, found 2026-11-16 while walking Aether's
plan to keep a build open until it is wired. It also exited 0 on findings, so
even run it could not gate anything. Now ``--strict`` is the commit-step call:
a NEW finding blocks; the known ones live in ``import_resolution_baseline.txt``
each with a reason, are printed on every run as owed (so the file cannot
become wallpaper), and an entry whose finding has been fixed is reported as
stale and must leave the list.

DELIBERATELY FIRST-PARTY ONLY. ``try: import hypothesis / except ImportError``
is a legitimate optional-dependency pattern and flagging it would bury the
real finding under a hundred correct ones. A third-party package being absent
is a fact about the environment. A ``divineos`` name being absent is a fact
about the code, and it is always a bug.

RESOLVED BY PARSING, NOT IMPORTING. Importing divineos modules to ask whether
a name exists would execute module-level code — ledger connections, loguru
sinks, marker writes — as a side effect of a static check. The target's own
AST answers the question without running anything, which is the same technique
the rest of this session's instruments use and for the same reason.

THREE OUTCOMES, NEVER TWO (Hoare, walk-819bbb8bbec2): found, found nothing,
and could not look. A file it cannot parse is a finding, and a target module it
cannot read is counted and printed on its own line, so a clean run never hides
what it did not see.
"""

from __future__ import annotations

import argparse
import ast
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = REPO_ROOT / "src"
BASELINE_PATH = REPO_ROOT / "scripts" / "import_resolution_baseline.txt"

_SCAN_DIRS = ("src/divineos", "scripts", ".claude/hooks", "family")

#: A baseline entry's reason must say something, or the list is where problems go to be ignored.
_MIN_REASON_CHARS = 30

# Handlers that make an unresolvable import invisible. A handler catching a
# narrow non-import error (OSError, ValueError) is not this class.
_SWALLOWING_EXCEPTIONS = frozenset(
    {"ImportError", "ModuleNotFoundError", "Exception", "BaseException"}
)

#: Targets the resolver could not read. Said on its own line, never folded into a clean result.
_COULD_NOT_READ: list[str] = []


def _module_path(dotted: str) -> Path | None:
    """Where a first-party dotted module lives on disk, or None."""
    parts = dotted.split(".")
    candidate = SRC_ROOT.joinpath(*parts).with_suffix(".py")
    if candidate.exists():
        return candidate
    package_init = SRC_ROOT.joinpath(*parts) / "__init__.py"
    if package_init.exists():
        return package_init
    return None


def _module_level_names(path: Path) -> set[str] | None:
    """Top-level names a module defines, by parsing it. None if unreadable."""
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    except (OSError, SyntaxError):
        return None
    names: set[str] = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    names.add(target.id)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            names.add(node.target.id)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                names.add(alias.asname or alias.name.split(".")[0])
        elif isinstance(node, ast.If):
            # TYPE_CHECKING blocks and version guards define real names.
            for inner in ast.walk(node):
                if isinstance(inner, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    names.add(inner.name)
                elif isinstance(inner, ast.Assign):
                    for target in inner.targets:
                        if isinstance(target, ast.Name):
                            names.add(target.id)
    return names


def _handler_swallows(handler: ast.ExceptHandler) -> bool:
    """True when this handler makes an import failure invisible."""
    caught = handler.type
    if caught is None:  # bare except
        return True
    names: list[str] = []
    if isinstance(caught, ast.Name):
        names = [caught.id]
    elif isinstance(caught, ast.Tuple):
        names = [e.id for e in caught.elts if isinstance(e, ast.Name)]
    elif isinstance(caught, ast.Attribute):
        names = [caught.attr]
    if not any(n in _SWALLOWING_EXCEPTIONS for n in names):
        return False
    # A handler that re-raises is loud, not a swallow.
    return not any(isinstance(n, ast.Raise) for n in ast.walk(handler))


_IN_A_SWALLOW = "inside a swallowing handler"
_IN_A_FUNCTION = (
    "inside a function, not in a swallow: silent until the function runs, and a test "
    "that replaces the function never reaches it"
)


def _problems_with(stmt: ast.stmt, rel: Path, where: str) -> list[tuple[str, str]]:
    """(key, message) for each first-party import in one statement that cannot resolve."""
    out: list[tuple[str, str]] = []
    if isinstance(stmt, ast.Import):
        for alias in stmt.names:
            if alias.name.startswith("divineos") and _module_path(alias.name) is None:
                out.append(
                    (
                        f"{rel.as_posix()} :: {alias.name}",
                        f"{rel}:{stmt.lineno} module does not exist: {alias.name} ({where})",
                    )
                )
        return out
    if not isinstance(stmt, ast.ImportFrom) or stmt.level:
        return out  # relative imports are not first-party by this rule
    module = stmt.module or ""
    if not module.startswith("divineos"):
        return out  # third-party absence is optionality, not a defect
    target = _module_path(module)
    if target is None:
        dead = (
            "this import can never succeed and will never be heard"
            if where == _IN_A_SWALLOW
            else "this import can never succeed"
        )
        out.append(
            (
                f"{rel.as_posix()} :: {module}",
                f"{rel}:{stmt.lineno} module does not exist: {module} ({where} — {dead})",
            )
        )
        return out
    defined = _module_level_names(target)
    if defined is None:
        _COULD_NOT_READ.append(str(target))
        return out  # cannot read the target; unknown is not a finding, but it IS counted
    for alias in stmt.names:
        if alias.name == "*":
            continue
        # A NAME CAN BE A SUBMODULE, and the first run of this check
        # did not know that. `from divineos.core import gate_marker`
        # is a package importing one of its own files; the name never
        # appears in `__init__.py` and is perfectly resolvable.
        #
        # That mistake produced eleven findings of thirteen, every one
        # of them wrong, and it is the fifth time in one session that
        # an instrument I wrote looked for the shape I pictured rather
        # than the shape in the data. Caught here by checking a sample
        # against disk before reporting, which is the only reason it
        # is not in the commit message as a discovery.
        if _module_path(f"{module}.{alias.name}") is not None:
            continue
        if alias.name not in defined:
            tail = (
                "raises ImportError into the handler and the path goes dead silently"
                if where == _IN_A_SWALLOW
                else "raises ImportError when the function runs"
            )
            out.append(
                (
                    f"{rel.as_posix()} :: {module}.{alias.name}",
                    f"{rel}:{stmt.lineno} name not in module: {module}.{alias.name} ({where} — {tail})",
                )
            )
    return out


def _scan(path: Path) -> list[tuple[str, str]]:
    """(key, message) for every unresolvable first-party import in a swallow or a function body."""
    rel = path.relative_to(REPO_ROOT)
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    except (OSError, SyntaxError) as exc:
        # Fail toward flagging. An unreadable file is not a clean one.
        return [
            (
                f"{rel.as_posix()} :: UNPARSEABLE",
                f"{rel}:1 UNPARSEABLE - {type(exc).__name__}: {exc}",
            )
        ]

    found: dict[tuple[int, str], tuple[str, str]] = {}

    def add(stmt: ast.stmt, where: str) -> None:
        for key, message in _problems_with(stmt, rel, where):
            found.setdefault(
                (stmt.lineno, key), (key, message)
            )  # a swallow found first is not reported twice

    for node in ast.walk(tree):
        if isinstance(node, ast.Try) and any(_handler_swallows(h) for h in node.handlers):
            for stmt in ast.walk(ast.Module(body=node.body, type_ignores=[])):
                if isinstance(stmt, (ast.Import, ast.ImportFrom)):
                    add(stmt, _IN_A_SWALLOW)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for stmt in ast.walk(node):
                if isinstance(stmt, (ast.Import, ast.ImportFrom)):
                    add(stmt, _IN_A_FUNCTION)
    return [found[k] for k in sorted(found)]


def _findings_in(path: Path) -> list[str]:
    return [message for _, message in _scan(path)]


def _load_baseline() -> tuple[dict[str, str], list[str]]:
    """(key -> reason, problems). A line is `path :: dotted.name | reason`; the reason must say something."""
    entries: dict[str, str] = {}
    problems: list[str] = []
    try:
        lines = BASELINE_PATH.read_text(encoding="utf-8").splitlines()
    except OSError:
        return entries, [
            f"{BASELINE_PATH.name}: cannot be read; the baseline is part of this check"
        ]
    for number, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        key, _, reason = line.partition("|")
        key, reason = key.strip(), reason.strip()
        if len(reason) < _MIN_REASON_CHARS:
            problems.append(
                f"baseline line {number} ({key or raw!r}) needs a reason of at least "
                f"{_MIN_REASON_CHARS} characters; it has {len(reason)}"
            )
            continue
        entries[key] = reason
    return entries, problems


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Resolve first-party imports that cannot succeed.")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit 1 on a NEW finding, a stale or reasonless baseline entry. Default reports and exits 0.",
    )
    args = parser.parse_args(argv[1:])

    _COULD_NOT_READ.clear()
    findings: list[tuple[str, str]] = []
    scanned = 0
    for rel_dir in _SCAN_DIRS:
        root = REPO_ROOT / rel_dir
        if not root.exists():
            continue
        for path in sorted(root.rglob("*.py")):
            if "__pycache__" in path.parts:
                continue
            scanned += 1
            findings.extend(_scan(path))

    baseline, baseline_problems = _load_baseline()
    new = [(k, m) for k, m in findings if k not in baseline]
    owed = [(k, m) for k, m in findings if k in baseline]
    present = {k for k, _ in findings}
    stale = sorted(k for k in baseline if k not in present)
    unparseable = sum(1 for k, _ in findings if k.endswith(":: UNPARSEABLE"))

    print(f"Scanned {scanned} files across {len(_SCAN_DIRS)} roots.")
    print(
        f"Could not look at {unparseable + len(_COULD_NOT_READ)} "
        f"({unparseable} unparseable file(s), {len(_COULD_NOT_READ)} unreadable target module(s)); "
        "these are not counted as clean."
    )
    if owed:
        print(f"\n{len(owed)} known and owed (in {BASELINE_PATH.name}, each with its reason):")
        for key, message in owed:
            print(f"  {message}")
            print(f"      owed because: {baseline[key]}")
    if new:
        print(f"\n{len(new)} NEW import(s) that cannot resolve, where nothing will say so:\n")
        for _, message in new:
            print(f"  {message}")
        print()
        print(
            "Each of these is a code path that is dead, or dead the first time it runs. Fix the name\n"
            "or the module; if the import is genuinely optional, catch ImportError narrowly and say\n"
            "so, or move it out of the handler. A known, owed finding goes in the baseline file with a reason."
        )
    for key in stale:
        print(f"\nstale baseline entry (its finding is gone; remove the line): {key}")
    for problem in baseline_problems:
        print(f"\n{problem}")
    if not new:
        print(
            f"\nNo NEW first-party import fails to resolve ({len(owed)} known and owed above).\n"
            "Scope, stated so silence is not read as coverage: this resolves\n"
            "`from divineos... import name` and `import divineos...` inside handlers that catch\n"
            "ImportError, Exception, or bare, and inside function bodies. It does NOT check a\n"
            "module-level import (loud at process start), attribute access after import, dynamic\n"
            "imports via importlib, third-party optionality (deliberately), or names defined only\n"
            "at runtime."
        )
    failed = bool(new or stale or baseline_problems)
    return 1 if (failed and args.strict) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
