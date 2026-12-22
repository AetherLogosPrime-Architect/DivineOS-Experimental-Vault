"""Say a number WITH how many things stand behind it. Mine, in my seat; loads nothing from the house.

    python say_numbers.py 1.1 0.9 1.4 9.9 ...   (or numbers on stdin)
        -> only n=4: too few to call anything typical (values: 0.9, 1.1, 1.4, 9.9)

Why (2026-12-21, Dad's shoulda-coulda-woulda): I told him the push watcher looked every 4 to 5 seconds, from the two newest reports.
Across all 79 reports the median was 1.14 s. SHOULD: measure the whole record first. COULD: count how many values I was looking at.
WOULD make it impossible: a helper that never prints a typical value without its n, and says so plainly when n is too small to
call anything typical. Use `describe` for every rate, time or count of a kind that I say to anyone.

(The file is `say_numbers`, not `numbers`: a first draft was named `numbers.py`, which shadows the standard library's module of that
name in this folder and broke `statistics`; `test_no_tool_shadows_the_standard_library.py` now guards that.)
"""
from __future__ import annotations

import statistics
import sys

MIN_N = 10


def describe(values: list[float], unit: str = "", min_n: int = MIN_N) -> str:
    vals = [float(v) for v in values]
    if not vals:
        return "no values: nothing to say"
    u = f" {unit}" if unit else ""
    n = len(vals)
    spread = f"min {min(vals):g}{u}, max {max(vals):g}{u}"
    if n < min_n:
        raw = ", ".join(f"{v:g}" for v in sorted(vals))
        return f"only n={n}: too few to call anything typical (values: {raw}{u})"
    return f"median {statistics.median(vals):g}{u} (mean {statistics.mean(vals):.3g}{u}; {spread}; n={n})"


def rate(k: int, n: int) -> str:
    """'28 of 30 (93%)': a count is always said with its whole."""
    if n <= 0:
        return f"{k} of {n}: no whole to measure against"
    if k < 0 or k > n:
        raise ValueError(f"{k} of {n} is not a count of a whole")
    return f"{k} of {n} ({k / n:.0%})"


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    tokens = args if args else sys.stdin.read().split()
    try:
        values = [float(t) for t in tokens]
    except ValueError as exc:
        print(f"[say_numbers] not a number: {exc}", file=sys.stderr)
        return 2
    print(describe(values))
    return 0


if __name__ == "__main__":
    sys.exit(main())
