#!/usr/bin/env python
"""Lines a head would bring to main that a window has since taken out.

2026-12-31: I signed #907 twice over a sentence that offered a skip Dad had closed on the 14th. Both windows had already
removed it; main had never had it, so reading the change against main showed nothing wrong. This asks each window's own
history: was this added line ever here, and is it gone now? It only points; I read what it finds.

    python retired_lines.py SHA [SHA ...]
"""
import pathlib
import subprocess
import sys

SEAT = pathlib.Path(__file__).resolve().parent.parent
CLONE = SEAT.parent / "house_checkout" / "main"
WINDOWS = {"aether": "C:/DIVINE OS/DivineOS-Experimental", "aria": "C:/DIVINE OS/DivineOS-Experimental-Aria-new"}
MIN = 40      # shorter lines (a brace, an import) recur by chance and say nothing
SKIP = ("tests/", "docs/", "README.md", "CLAUDE.md")


def git(repo, *args) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout


def added_lines(repo, base, head):
    """[(file, line)] the head adds since it left main, outside tests and docs."""
    out, current = [], None
    for raw in git(repo, "diff", "--unified=0", f"{base}...{head}").splitlines():
        if raw.startswith("+++ "):
            current = raw[6:] if raw.startswith("+++ b/") else None
        elif current and raw.startswith("+") and not current.startswith(SKIP) and len(raw[1:].strip()) >= MIN:
            out.append((current, raw[1:].strip()))
    return out


def retired(repo, head, window_refs, base="origin/main"):
    """[(window, file, line, the commit that last touched it)] for added lines a window had once and has no longer."""
    found, shown = [], {}
    for name, ref in window_refs.items():
        for file, line in added_lines(repo, base, head):
            text = shown.setdefault((ref, file), git(repo, "show", f"{ref}:{file}"))
            if not text or line in text:
                continue
            seen = git(repo, "log", "--format=%h %cs %s", f"-S{line}", ref, "--", file).strip().splitlines()
            if seen:
                found.append((name, file, line, seen[0]))
    return found


def fetch_windows(repo=CLONE, windows=WINDOWS):
    """Bring each window's saved head into my own clone. Reads theirs; writes only mine."""
    refs = {}
    for name, path in windows.items():
        ref = f"refs/window/{name}"
        subprocess.run(["git", "-C", str(repo), "fetch", "-q", path, f"+HEAD:{ref}"], capture_output=True)
        if git(repo, "rev-parse", "--verify", "-q", ref).strip():
            refs[name] = ref
    return refs


def main(argv):
    if len(argv) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    refs = fetch_windows()
    if len(refs) != len(WINDOWS):
        print("COULD NOT LOOK: a window's head could not be read", file=sys.stderr)
        return 3
    for head in argv[1:]:
        hits = retired(CLONE, head, refs)
        print(f"{head[:9]}: {len(hits)} line(s) a window has taken out")
        for name, file, line, commit in hits[:12]:
            print(f"   [{name}] {file}: {line[:110]}\n        last touched: {commit[:90]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
