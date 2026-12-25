"""Run a command once no seat is uploading and there is memory to spare.

    python when_free.py [--gb 8] -- <command ...>      (run in the BACKGROUND)

Why (2026-12-24): my hand-written wait loop asked the system for any process whose command line named the upload
run, and the asking process named it too, so it waited for itself for an hour and said nothing. Here only python
processes are looked at, this one is left out, and every wait says why it is waiting.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time

UPLOAD_MARK = "divineos-push-junit"
ASK = (
    "$o=Get-CimInstance Win32_OperatingSystem; 'free ' + $o.FreePhysicalMemory; "
    "Get-CimInstance Win32_Process -Filter \"Name like 'python%'\" | %{ 'proc ' + $_.ProcessId + ' ' + $_.CommandLine }"
)


def why_wait(report: str, need_gb: float, me: int) -> str:
    """"" when it is time to go. A report with no memory line was not a look, so it waits."""
    free = None
    for line in report.splitlines():
        kind, _, rest = line.partition(" ")
        if kind == "free" and rest.strip().isdigit():
            free = int(rest) / (1024 * 1024)
        elif kind == "proc":
            pid, _, command = rest.partition(" ")
            if pid != str(me) and UPLOAD_MARK in command:
                return "an upload's test run is going"
    if free is None:
        return "could not look at the machine"
    return "" if free >= need_gb else f"only {free:.1f} GB free"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--gb", type=float, default=8)
    ap.add_argument("--every", type=float, default=60)
    ap.add_argument("command", nargs="+")
    a = ap.parse_args(argv)
    while True:
        got = subprocess.run(["powershell", "-NoProfile", "-Command", ASK], capture_output=True, text=True,
                             errors="replace", timeout=120)
        why = why_wait(got.stdout, a.gb, os.getpid())
        if not why:
            break
        print(f"waiting {time.strftime('%H:%M')}: {why}", flush=True)
        time.sleep(a.every)
    print(f"starting {time.strftime('%H:%M')}", flush=True)
    return subprocess.run(a.command).returncode


if __name__ == "__main__":
    sys.exit(main())
