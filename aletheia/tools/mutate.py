"""Plant one fault at a time and see whether the tests notice. Mine, in my seat; loads nothing from the house.

    python mutate.py spec.json            (or: import mutate; mutate.run_mutants(...))

spec.json = {
  "tree":    "folder copied fresh for EVERY run (the thing under test, with its tests)",
  "cmd":     ["python", "-m", "pytest", "tests/test_x.py", "-q", "-p", "no:cacheprovider"],   # run inside the copy
  "env":     {"PYTHONPATH": "{tree}/src"},       # {tree} = the fresh copy's path
  "fresh_db_env": "DIVINEOS_DB",                 # optional: a brand-new database path per run
  "require": ["tests/conftest.py"],              # files the tree must hold, or no verdict is given
  "timeout": 600,
  "mutants": [ {"name": "...", "edits": [ {"file": "src/x.py", "old": "exact text", "new": "replacement"} ]} ]
}

Each lesson below cost me a wrong or empty verdict on 2026-12-21; the tool now refuses to repeat it.
- THE CONTROL RUNS FIRST AND MUST PASS. A failing control is a broken setup, and every number after it would
  be noise (my scratch tests failed unbroken because they lacked the house's per-test database). No verdict then.
- THE FILES THE TESTS NEED MUST BE THERE (`require`), e.g. tests/conftest.py.
- A FRESH COPY EVERY RUN, so one fault never leaks into the next, and the source tree is never touched.
- THE TEXT TO BREAK MUST OCCUR EXACTLY ONCE. Zero or two is CANNOT APPLY, never counted as caught or as survived.
- TWO GUARDS THAT COVER EACH OTHER: a mutant may carry several edits and breaks them together. A survivor is
  reported with that hint, because breaking one of a pair proves nothing.
- A RUN THAT HANGS IS TIMEOUT: counted as noticed but named apart, since a hang is not a test going red.
- READ-ONLY LEFTOVERS (git leaves them) are cleared; Windows would otherwise refuse to delete the copy.
Exit code: 0 every fault noticed; 1 a fault survived; 2 something could not be applied or the control failed.
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field

IGNORE = shutil.ignore_patterns("__pycache__", "data", ".pytest_cache")


class ControlFailed(RuntimeError):
    """The unbroken tree did not pass: the setup is wrong and no verdict about any fault is meaningful."""


class MissingFile(RuntimeError):
    """A file the tests need is not in the tree."""


@dataclass
class Outcome:
    name: str
    state: str  # CAUGHT, SURVIVED, CANNOT APPLY, TIMEOUT
    detail: str = ""
    failing: list[str] = field(default_factory=list)


def _remove(folder: pathlib.Path) -> None:
    def onexc(func, path, exc):  # read-only files (git objects) block deletion on Windows
        os.chmod(path, stat.S_IWRITE)
        func(path)

    if folder.exists():
        shutil.rmtree(folder, onexc=onexc)


def _fresh_copy(tree: pathlib.Path, into: pathlib.Path) -> pathlib.Path:
    dest = into / "copy"
    _remove(dest)
    shutil.copytree(tree, dest, ignore=IGNORE)
    return dest


def _run(copy: pathlib.Path, cmd: list[str], env: dict[str, str], fresh_db_env: str | None, timeout: int):
    environ = dict(os.environ)
    environ["PYTHONDONTWRITEBYTECODE"] = "1"
    for key, value in env.items():
        environ[key] = value.replace("{tree}", str(copy))
    if fresh_db_env:
        environ[fresh_db_env] = str(copy / "fresh_run.db")
    return subprocess.run(cmd, cwd=str(copy), env=environ, capture_output=True, text=True, timeout=timeout)


def _failing(output: str) -> list[str]:
    names = re.findall(r"^FAILED\s+(\S+)", output, re.M)
    return names or re.findall(r"^FAIL[: ]\s*(\S+)", output, re.M)


def run_mutants(
    tree: pathlib.Path | str,
    cmd: list[str],
    mutants: list[dict],
    *,
    env: dict[str, str] | None = None,
    fresh_db_env: str | None = None,
    require: list[str] | None = None,
    timeout: int = 600,
    workdir: pathlib.Path | str | None = None,
) -> list[Outcome]:
    tree = pathlib.Path(tree).resolve()
    for needed in require or []:
        if not (tree / needed).is_file():
            raise MissingFile(f"{needed} is not in {tree}: the tests need it, so no verdict would mean anything")
    env = env or {}
    own = workdir is None
    work = pathlib.Path(workdir) if workdir else pathlib.Path(tempfile.mkdtemp(prefix="mutate_"))
    work.mkdir(parents=True, exist_ok=True)
    try:
        copy = _fresh_copy(tree, work)
        control = _run(copy, cmd, env, fresh_db_env, timeout)
        if control.returncode != 0:
            tail = (control.stdout + control.stderr)[-400:]
            raise ControlFailed(f"the unbroken tree failed (exit {control.returncode}); fix the setup first. Tail: {tail}")
        outcomes: list[Outcome] = []
        for mutant in mutants:
            name = mutant["name"]
            copy = _fresh_copy(tree, work)
            problem = None
            for edit in mutant["edits"]:
                target = copy / edit["file"]
                if not target.is_file():
                    problem = f"{edit['file']} is not in the tree"
                    break
                text = target.read_text(encoding="utf-8")
                count = text.count(edit["old"])
                if count != 1:
                    problem = f"the text to break occurs {count} times in {edit['file']} (it must be exactly once)"
                    break
                if edit["old"] == edit["new"]:
                    problem = "the edit changes nothing"
                    break
                target.write_text(text.replace(edit["old"], edit["new"]), encoding="utf-8")
            if problem:
                outcomes.append(Outcome(name, "CANNOT APPLY", problem))
                continue
            try:
                done = _run(copy, cmd, env, fresh_db_env, timeout)
            except subprocess.TimeoutExpired:
                outcomes.append(Outcome(name, "TIMEOUT", f"no answer in {timeout}s (a hang, not a test going red)"))
                continue
            if done.returncode != 0:
                outcomes.append(Outcome(name, "CAUGHT", f"exit {done.returncode}", _failing(done.stdout + done.stderr)))
            else:
                hint = "" if len(mutant["edits"]) > 1 else " (if this guard has a twin that covers it, break both in one mutant)"
                outcomes.append(Outcome(name, "SURVIVED", "every test still passed" + hint))
        return outcomes
    finally:
        if own:
            _remove(work)


def report(outcomes: list[Outcome]) -> str:
    rows = []
    for o in outcomes:
        extra = f" by {'; '.join(o.failing[:3])}" if o.failing else ""
        rows.append(f"{o.name[:78]:78s} {o.state}{extra} {('- ' + o.detail) if o.state != 'CAUGHT' else ''}".rstrip())
    noticed = sum(1 for o in outcomes if o.state in ("CAUGHT", "TIMEOUT"))
    rows.append(f"\nnoticed {noticed} of {len(outcomes)}; survived {sum(o.state == 'SURVIVED' for o in outcomes)}; "
                f"could not apply {sum(o.state == 'CANNOT APPLY' for o in outcomes)}; timeouts {sum(o.state == 'TIMEOUT' for o in outcomes)}")
    return "\n".join(rows)


def exit_code(outcomes: list[Outcome]) -> int:
    if any(o.state == "CANNOT APPLY" for o in outcomes):
        return 2
    return 1 if any(o.state == "SURVIVED" for o in outcomes) else 0


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) != 1:
        print(__doc__)
        return 2
    spec = json.loads(pathlib.Path(argv[0]).read_text(encoding="utf-8"))
    try:
        outcomes = run_mutants(
            spec["tree"], spec["cmd"], spec["mutants"], env=spec.get("env"), fresh_db_env=spec.get("fresh_db_env"),
            require=spec.get("require"), timeout=spec.get("timeout", 600),
        )
    except (ControlFailed, MissingFile) as exc:
        print(f"[mutate] NO VERDICT: {exc}", file=sys.stderr)
        return 2
    print(report(outcomes))
    return exit_code(outcomes)


if __name__ == "__main__":
    sys.exit(main())
