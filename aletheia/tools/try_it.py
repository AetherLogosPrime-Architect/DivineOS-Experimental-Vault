"""Run one of my own trials and write down what really happened.

Why: 2026-12-28 I signed with "all six load through the loader" written as tried, while the probe for it had crashed in the
same command (a pipeline swallowed its exit). A trial is now a record this tool made: the command, its exit, its last lines.
It grades nothing: a red result is often what I wanted to see. It only stops me writing down a trial that never ran.

    python try_it.py FILE SHA [--expect-fail] -- command args...

Any other failed trial in the file stops my yes (the same day I built this, it let me sign over one).
"""
import pathlib
import subprocess
import sys

MARK = "recorded by try_it | exit "
EXPECTED = " | expected to fail"  # a break-it-on-purpose case, said before it ran


def red(text) -> list:
    """Exit lines that failed and that I did not say would fail."""
    return [line for line in text.splitlines()
            if line.startswith(MARK) and not line.endswith(EXPECTED) and line[len(MARK):].split(" ")[0] != "0"]


def record(path, sha, command, timeout=900, expect_fail=False):
    command = list(command)
    if pathlib.Path(command[0]).is_file():  # Windows will not start "dir/python.exe" from a relative forward-slash path
        command[0] = str(pathlib.Path(command[0]).resolve())
    try:
        run = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
        code, out = run.returncode, run.stdout + run.stderr
    except (OSError, subprocess.TimeoutExpired) as exc:  # a trial that could not start is written down too
        code, out = 127, f"could not run: {exc}"
    tail = "\n".join(out.strip().splitlines()[-12:])
    with open(pathlib.Path(path), "a", encoding="utf-8", newline="\n") as f:
        f.write(f"\n## trial on {sha[:9]}\n$ {subprocess.list2cmdline(command)}\n{MARK}{code}{EXPECTED if expect_fail else ""}\n{tail}\n")
    return code, tail


if __name__ == "__main__":
    expect = "--expect-fail" in sys.argv[:4]
    if expect:
        sys.argv.remove("--expect-fail")
    if len(sys.argv) < 5 or sys.argv[3] != "--":
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    code, tail = record(sys.argv[1], sys.argv[2], sys.argv[4:], expect_fail=expect)
    print(f"exit {code}\n{tail}")
    sys.exit(code)
