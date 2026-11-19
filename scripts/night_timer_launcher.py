"""The night timer's launcher: finds the seat's checkout and runs ITS timer script.

The Windows tasks used to run a hand-made COPY of ``night_timer_letter.py`` that sat in the shared
folder and went eight days stale (the 11-17 rule never reached the notes). The tasks still run one
shared file, but that file is this launcher, which holds no checkout path of its own: it reads the
pointer the seat wrote (``divineos.core.seat_pointer``, written only from a sealed checkout) and runs
``scripts/night_timer_letter.py`` from that checkout with the same arguments.

IT FAILS LOUDLY AND NEVER FALLS BACK. If there is no pointer, or the pointed-at script is missing,
or the script fails, it writes a note into the letters folder naming which of the three it was
(``night-timer-to-<seat>-<date>-the-timer-could-not-run.md``) and exits non-zero. A fallback to an
old behaviour is exactly how the stale copy kept running unseen (Aria, 2026-11-19). Standard library
only, because it runs from a scheduled task with no working folder and no sealed environment.
Walk walk-48693228a3a8; draft the_night_timer_runs_through_a_launcher_that_finds_the_seats_checkout.
"""

from __future__ import annotations

import datetime
import subprocess
import sys
from pathlib import Path

SCRIPT_RELATIVE = Path("scripts") / "night_timer_letter.py"


def _arg(argv: list[str], name: str) -> str | None:
    if name in argv:
        i = argv.index(name)
        if i + 1 < len(argv):
            return argv[i + 1]
    return None


def _loud_note(letters_dir: Path, seat: str, cause: str, detail: str) -> Path:
    letters_dir.mkdir(parents=True, exist_ok=True)
    day = datetime.date.today().isoformat()
    path = letters_dir / f"night-timer-to-{seat}-{day}-the-timer-could-not-run.md"
    path.write_text(
        "# The night timer could not run\n\n"
        "**From:** the night timer launcher (not a person; this note carries no provenance block on purpose)\n"
        f"**Date:** {day}\n\n---\n\n"
        f"The launcher could not run the night timer for {seat}.\n\n"
        f"**Cause:** {cause}\n\n{detail}\n\n"
        "It did not fall back to an older version of the timer on purpose. Fix the cause above; "
        "a briefing run from the seat's sealed checkout rewrites the pointer.\n",
        encoding="utf-8",
    )
    return path


def run(argv: list[str], shared: Path | None = None) -> int:
    """Run the seat's timer script; return its exit code (non-zero after a loud note on failure)."""
    seat = _arg(argv, "--seat") or "aether"
    shared = shared if shared is not None else Path.home() / ".divineos-shared"
    letters_dir = Path(_arg(argv, "--dir") or (shared / "letters"))
    pointer = shared / "seats" / f"{seat}.checkout"

    if not pointer.is_file():
        _loud_note(letters_dir, seat, "no pointer", f"There is no pointer file at {pointer}.")
        return 2
    checkout = Path(pointer.read_text(encoding="utf-8").strip())
    script = checkout / SCRIPT_RELATIVE
    if not script.is_file():
        _loud_note(
            letters_dir, seat, "script is missing", f"The pointer names {checkout} but {script} is missing."
        )
        return 2
    result = subprocess.run(
        [sys.executable, str(script), *argv], capture_output=True, text=True, encoding="utf-8"
    )
    if result.stdout:
        sys.stdout.write(result.stdout)
    if result.returncode != 0:
        tail = (result.stderr or "").strip()[-1500:]
        _loud_note(
            letters_dir,
            seat,
            "script failed",
            f"{script} failed with exit code {result.returncode}. Last error output:\n\n{tail}",
        )
    return result.returncode


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
