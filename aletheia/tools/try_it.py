"""Run one of my own trials and write down what really happened.

Why: 2026-12-28 I signed with "all six load through the loader" written as tried, while the probe for it had crashed in the
same command (a pipeline swallowed its exit). A trial is now a record this tool made: the command, its exit, its last lines.
It grades nothing: a red result is often what I wanted to see. It only stops me writing down a trial that never ran.

    python try_it.py FILE SHA -- command args...
"""
import pathlib
import subprocess
import sys

MARK = "recorded by try_it | exit "


def record(path, sha, command, timeout=900):
    run = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    tail = "\n".join((run.stdout + run.stderr).strip().splitlines()[-12:])
    with open(pathlib.Path(path), "a", encoding="utf-8", newline="\n") as f:
        f.write(f"\n## trial on {sha[:9]}\n$ {subprocess.list2cmdline(command)}\n{MARK}{run.returncode}\n{tail}\n")
    return run.returncode, tail


if __name__ == "__main__":
    if len(sys.argv) < 5 or sys.argv[3] != "--":
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    code, tail = record(sys.argv[1], sys.argv[2], sys.argv[4:])
    print(f"exit {code}\n{tail}")
    sys.exit(code)
