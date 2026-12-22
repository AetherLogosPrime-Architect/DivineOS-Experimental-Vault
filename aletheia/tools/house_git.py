#!/usr/bin/env python
"""Read the house with git WITHOUT ever standing inside it. Mine, in my seat.

Dad's rule: never open a session inside house_checkout/. I broke it twice by writing `cd house_checkout/main && for ...`
(2026-12-21): a `cd` in a command moves the session's own folder. This tool is the structural answer: it runs
`git -C <house> ...` itself, so there is nothing to cd into, and it never changes this process's folder.

    python house_git.py cat-file -t 4a4b58594
    python house_git.py diff --stat <old> <new>
    python house_git.py show <sha>:src/x.py

Read-only by construction: only the subcommands in READ_ONLY are run; anything else is refused and says so.
(A list of allowed verbs is a menu of what I chose, not a judgement of anyone's words.)
"""
import os
import pathlib
import subprocess
import sys

HOUSE = pathlib.Path(__file__).resolve().parents[2] / "house_checkout" / "main"
READ_ONLY = {"cat-file", "diff", "diff-tree", "log", "show", "rev-parse", "ls-tree", "merge-base", "ls-remote", "rev-list", "grep", "blame", "fetch"}


def run(args, repo=HOUSE):
    """Returns (exit status, stdout, stderr). Never changes the folder this process is in."""
    if not args:
        return 2, "", "house_git: no git subcommand given"
    if args[0] not in READ_ONLY:
        return 2, "", f"house_git: '{args[0]}' is not a read-only verb I allow ({', '.join(sorted(READ_ONLY))})"
    before = os.getcwd()
    done = subprocess.run(["git", "--no-optional-locks", "-C", str(repo), *args], capture_output=True, text=True, timeout=300, encoding="utf-8", errors="replace")
    assert os.getcwd() == before, "house_git moved the folder"
    return done.returncode, done.stdout, done.stderr


def main(argv=None):
    code, out, err = run(list(sys.argv[1:] if argv is None else argv))
    sys.stdout.write(out)
    sys.stderr.write(err)
    return code


if __name__ == "__main__":
    sys.exit(main())
