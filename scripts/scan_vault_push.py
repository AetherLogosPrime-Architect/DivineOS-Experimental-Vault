#!/usr/bin/env python3
"""Before a push to the public vault: print which credential SHAPES appear on the lines the push ADDS.

A spyglass, not a gate. It prints, it never blocks, and it always exits 0. The decision to push stays with whoever
reads this, and Dad. Design: docs/drafts/a_vault_push_looks_at_what_it_carries_draft_2026-11-30.md (walks
bdb38eef4335, c201930ce44c, 5f10d81e4319, 2946d46c273b).

It reads the shapes from ``divineos.core.secret_redactor`` (one list, not a fourth), takes only the lines each commit
ADDS (merges as the diff against each parent), and prints commit, file, line, shape names and a MASKED fragment (at most
a quarter of the value). Emails and phone numbers are counted by shape, never shown. It has no quiet flag, no ignore
file, and no word that says everything is fine: a zero means only that no LISTED shape matched on the lines examined.
It names the tip it examined and when, so a reader can tell a scan that is STALE (newer commits went out after it).
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

# Run from a checkout: the repository's own source first, so a different editable install cannot shadow it.
_SRC = Path(__file__).resolve().parent.parent / "src"
if _SRC.is_dir() and str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from divineos.core.secret_redactor import secret_spans_in  # noqa: E402

# Shapes that name a provider come first when printed; the generic ones come last, so the likely-real are met first.
_GENERIC = ("openai-api-key", "bearer-token", "url-embedded-credential")

# Files whose JOB is to hold fake credentials (tests of the redactor and the exporter). They are still printed,
# marked as known fixtures, never dropped. One reviewed list, in one place.
KNOWN_FIXTURE_FILES = frozenset(
    {
        "tests/test_secret_redactor.py",
        "tests/scripts/test_export_public_snapshot.py",
        "tests/test_secret_shapes_in.py",
    }
)

DEFAULT_RANGE = ["HEAD", "--not", "--remotes=vault"]
DEFAULT_ADDRESS_FILE = Path.home() / ".divineos" / "his_public_address.txt"

_EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
# separators REQUIRED between the groups: a bare ten-digit run is far more often a timestamp or an id than a phone
# number, and counting those would bury the count. The cost is stated in the "cannot see" section.
_PHONE = re.compile(r"(?<!\d)(?:\+?1[-.\s])?\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}(?!\d)")

_CANNOT_SEE = (
    "What this cannot see: bare passwords, tokens with no recognisable prefix, a value split across two lines "
    "(splitting a value makes it no safer on a public page), anything inside a binary, phone numbers written without "
    "separators or outside the US shape, any shape that is not on the redactor's list, and any commit the push does "
    "not carry. The self-checks prove only that ONE shape can be found, not that the list is complete. A zero here "
    "means only that no LISTED shape matched on the lines examined."
)

_MARK = "\x00COMMIT "


@dataclass
class Hit:
    commit: str
    path: str
    line: int
    names: list[str]
    masked: str
    known_fixture: bool = False


@dataclass
class Report:
    commits_examined: int = 0
    commits_total: int = 0
    lines_examined: int = 0
    hits: list[Hit] = field(default_factory=list)
    dropped_as_ordinary_words: int = 0
    binary_files_skipped: int = 0
    personal_counts: dict[str, int] = field(default_factory=dict)
    control_ok: bool = True
    walk_control_ok: bool | None = None
    could_not_look: str = ""
    address_configured: bool = False
    tip: str = ""
    seconds: float = 0.0
    range_note: str = ""


def _git(repo: Path, *args: str, stdin: str | None = None) -> str:
    """Run git with this shell's known faults switched off: no path conversion, no quoting of non-ASCII names."""
    import os

    env = dict(os.environ, MSYS_NO_PATHCONV="1", MSYS2_ARG_CONV_EXCL="*")
    done = subprocess.run(
        ["git", "-c", "core.quotepath=false", *args],
        cwd=str(repo),
        capture_output=True,
        env=env,
        check=True,
        input=stdin.encode("utf-8") if stdin is not None else None,
    )
    return done.stdout.decode("utf-8", errors="replace")


def _function_control() -> bool:
    """The shape reader must find a planted token before anything it says about the push means anything."""
    planted = "gh" + "p_" + "c" * 36
    return "github-token" in {n for n, _s, _e in secret_spans_in(planted)}


def _merged_hits_for_line(text: str) -> tuple[list[tuple[list[str], int, int]], int]:
    """Spans on one added line, overlapping ones merged into one region listing every name. Returns the regions and
    how many matches were dropped as ordinary words (an openai-shaped match whose ``sk-`` sits inside a longer word)."""
    dropped = 0
    kept: list[tuple[str, int, int]] = []
    for name, start, end in secret_spans_in(text):
        if name == "openai-api-key" and start > 0 and text[start - 1].isalnum():
            dropped += 1
            continue
        kept.append((name, start, end))
    regions: list[tuple[list[str], int, int]] = []
    for name, start, end in sorted(kept, key=lambda s: (s[1], s[2])):
        if regions and start < regions[-1][2]:
            names, s0, e0 = regions[-1]
            if name not in names:
                names.append(name)
            regions[-1] = (names, s0, max(e0, end))
        else:
            regions.append(([name], start, end))
    for names, _s, _e in regions:
        names.sort(key=lambda n: (n in _GENERIC, n))
    return regions, dropped


def _mask(value: str) -> str:
    """At most a quarter of the value and never more than eight characters, then asterisks: a short value is never
    shown half, and a long span (a truncated key header can run to a thousand characters) is never shown a quarter of.
    Found by the first real run over the whole branch."""
    keep = min(len(value) // 4, 8)
    return value[:keep] + "*" * min(len(value) - keep, 8)


def _count_personal(text: str, his_address: str, counts: dict[str, int]) -> None:
    for m in _EMAIL.finditer(text):
        if his_address and m.group(0).lower() == his_address:
            continue
        counts["email"] = counts.get("email", 0) + 1
    for _m in _PHONE.finditer(text):
        counts["phone"] = counts.get("phone", 0) + 1


def _added_lines(diff_text: str):
    """Yield ("binary", path) or ("line", path, lineno, text) from one commit's diff."""
    path: str | None = None
    new_line = 0
    for raw in diff_text.split("\n"):
        if raw.startswith("Binary files "):
            tail = raw.rsplit(" and ", 1)[-1]
            yield ("binary", tail[:-7] if tail.endswith(" differ") else tail)
        elif raw.startswith("+++ "):
            target = raw[4:].rstrip("\t")
            path = target[2:] if target.startswith("b/") else None
        elif raw.startswith("@@"):
            m = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@", raw)
            new_line = int(m.group(1)) if m else 0
        elif raw.startswith("+") and path is not None:
            yield ("line", path, new_line, raw[1:].rstrip("\r"))
            new_line += 1


def _tip(repo: Path, rev_args: list[str]) -> str:
    """The commit this look is about: the right side of the first positive rev given."""
    for arg in rev_args:
        if arg.startswith("-"):
            continue
        target = arg.split("..")[-1] if ".." in arg else arg
        try:
            return _git(repo, "rev-parse", "--short=12", target or "HEAD").strip()
        except (subprocess.CalledProcessError, OSError):
            return "unknown"
    return "unknown"


def scan(
    repo: Path,
    rev_args: list[str],
    *,
    max_commits: int | None = None,
    his_address_file: Path | None = None,
) -> Report:
    started = time.perf_counter()
    report = Report()
    report.control_ok = _function_control()
    if not report.control_ok:
        report.could_not_look = "the shape reader did not find its own planted token"
        return report
    address = ""
    if his_address_file is not None and Path(his_address_file).is_file():
        first = Path(his_address_file).read_text(encoding="utf-8", errors="replace").strip().splitlines()
        address = first[0].strip().lower() if first else ""
    report.address_configured = bool(address)
    try:
        listed = _git(Path(repo), "rev-list", "--reverse", *rev_args).split()
    except (subprocess.CalledProcessError, OSError) as exc:
        report.could_not_look = f"git could not list the commits ({type(exc).__name__})"
        return report
    report.tip = _tip(Path(repo), rev_args)
    report.commits_total = len(listed)
    chosen = listed if max_commits is None else listed[:max_commits]
    seen: set[tuple[str, str]] = set()
    binary_seen: set[str] = set()
    if chosen:
        try:
            out = _git(
                Path(repo),
                "log",
                "--no-walk=unsorted",
                "--stdin",
                "-m",
                "-p",
                "--no-renames",
                "-U0",
                "--no-color",
                "--format=%x00COMMIT %H",  # git writes the NUL itself: a NUL cannot ride on a Windows command line
                stdin="\n".join(chosen) + "\n",
            )
        except (subprocess.CalledProcessError, OSError) as exc:
            report.could_not_look = f"git could not read the commits ({type(exc).__name__})"
            return report
        examined: set[str] = set()
        for chunk in out.split(_MARK)[1:]:
            sha, _, diff = chunk.partition("\n")
            sha = sha.strip()
            examined.add(sha)
            for item in _added_lines(diff):
                if item[0] == "binary":
                    binary_seen.add(item[1])
                    continue
                _kind, path, lineno, text = item
                report.lines_examined += 1
                _count_personal(text, address, report.personal_counts)
                regions, dropped = _merged_hits_for_line(text)
                report.dropped_as_ordinary_words += dropped
                for names, start, end in regions:
                    key = (path, text[start:end])
                    if key in seen:
                        continue
                    seen.add(key)
                    report.hits.append(
                        Hit(
                            commit=sha[:8],
                            path=path,
                            line=lineno,
                            names=names,
                            masked=_mask(text[start:end]),
                            known_fixture=path in KNOWN_FIXTURE_FILES,
                        )
                    )
        report.commits_examined = len(examined)
    report.binary_files_skipped = len(binary_seen)
    report.hits.sort(key=lambda h: all(n in _GENERIC for n in h.names))
    report.seconds = time.perf_counter() - started
    return report


def walk_control() -> bool:
    """The end-to-end self-check: a throwaway repo, one commit that adds a planted token, this script's own walk over
    that range. If the walk is blind (wrong range, wrong diff) the shape-reader self-check alone would still pass."""
    planted = "gh" + "p_" + "w" * 36
    try:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "check repo"
            repo.mkdir()
            ident = ["-c", "user.name=check", "-c", "user.email=check@example.invalid", "-c", "commit.gpgsign=false"]
            _git(repo, "init", "-q")
            (repo / "f.txt").write_text("key = " + planted + "\n", encoding="utf-8")
            _git(repo, "add", "f.txt")
            _git(repo, *ident, "commit", "-q", "-m", "self-check")
            report = scan(repo, ["HEAD"])
            return any(h.path == "f.txt" and "github-token" in h.names for h in report.hits)
    except (subprocess.CalledProcessError, OSError):
        return False


def render(report: Report, going_ahead: bool = False) -> str:
    lines: list[str] = []
    if report.commits_total and report.commits_examined < report.commits_total and not report.could_not_look:
        lines.append(
            f"STOPPED EARLY: looked at {report.commits_examined} of {report.commits_total} commits "
            "(a budget was given); the rest were NOT read."
        )
    lines.append("=== VAULT PUSH LOOK (a spyglass: it prints, it never blocks) ===")
    if report.could_not_look:
        lines.append(f"COULD NOT LOOK: {report.could_not_look}. Nothing below this line can be read as a result.")
    else:
        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")
        lines.append(f"Tip examined: {report.tip}  at {stamp}  (took {report.seconds:.1f}s).")
        if report.range_note:
            lines.append(report.range_note)
        if report.commits_total == 0:
            lines.append("Nothing carried: the range holds no commits.")
        else:
            lines.append(
                f"Examined {report.commits_examined} of {report.commits_total} commits, "
                f"{report.lines_examined} added lines. Binary files skipped: {report.binary_files_skipped}. "
                f"Matches dropped as ordinary words: {report.dropped_as_ordinary_words}."
            )
        lines.append(
            "Self-check, the shape reader found its planted token: "
            + ("yes" if report.control_ok else "NO, so this look could not look")
            + "."
        )
        if report.walk_control_ok is not None:
            lines.append(
                "Self-check, the walk found a planted token in a throwaway commit: "
                + ("yes" if report.walk_control_ok else "NO, so the walk may be blind")
                + "."
            )
        if report.hits:
            lines.append(f"Shapes matched on added lines: {len(report.hits)} (likely-real shapes first).")
            for h in report.hits:
                fixture = "  (known fixture file)" if h.known_fixture else ""
                lines.append(f"  {h.commit} {h.path}:{h.line}  {' + '.join(h.names)}  {h.masked}{fixture}")
        else:
            lines.append("No LISTED shape matched on the lines examined.")
        email = report.personal_counts.get("email", 0)
        phone = report.personal_counts.get("phone", 0)
        note = "" if report.address_configured else " (no address configured for Dad, so every email is counted)"
        lines.append(f"Counted by shape only, never shown: email {email}, phone {phone}{note}.")
    lines.append(_CANNOT_SEE)
    lines.append("If a hit is real: rotate the credential first, then read scripts/leak_response_runbook.py.")
    if going_ahead:
        # Run by the pre-push hook: the push is already under way and nothing waits on this output, so the by-hand line
        # ("whether it goes is yours to decide") would be false at the moment it is read (walk-d8ed17b04203, Tannen).
        lines.append("This push goes ahead whatever this says; this is a look and not a gate.")
    else:
        lines.append("The push has not happened. Whether it goes is yours and Dad's to decide.")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Print which credential shapes a push would carry. Never blocks.")
    parser.add_argument("--repo", default=".")
    parser.add_argument("--his-address-file", default=str(DEFAULT_ADDRESS_FILE))
    parser.add_argument("--max-commits", type=int, default=None, help="stop early on purpose; it says so first")
    parser.add_argument(
        "--going-ahead",
        action="store_true",
        help="run by the pre-push hook: the last line says the push goes ahead whatever this prints",
    )
    parser.add_argument("rev_args", nargs="*")
    args = parser.parse_args(argv)
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        rev_args = args.rev_args or DEFAULT_RANGE
        report = scan(
            Path(args.repo),
            rev_args,
            max_commits=args.max_commits,
            his_address_file=Path(args.his_address_file),
        )
        if not args.rev_args:
            try:
                known = _git(Path(args.repo), "for-each-ref", "refs/remotes/vault").strip()
            except (subprocess.CalledProcessError, OSError):
                known = ""
            if not known:
                report.range_note = (
                    "No vault ref is known here, so every reachable commit was counted (fetch the vault first to narrow it)."
                )
        report.walk_control_ok = walk_control()
        print(render(report, going_ahead=args.going_ahead))
    except Exception as exc:  # noqa: BLE001 - a spyglass must never be the thing that blocks the push
        print(render(Report(could_not_look=f"{type(exc).__name__}: {exc}"), going_ahead=args.going_ahead))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
