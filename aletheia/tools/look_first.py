"""Look before starting or handing out work: the whole house, drafts included, in one page to be answered.

    python look_first.py "what I am about to start"        -> writes local_only/looks/<name>.md

Why (Dad, 2026-12-25): "before you do any task make sure you are checking the entire OS, drafts included as they have
already started this work.. checking before you start anything needs to be make structurally supported". I had
measured the hooks and handed out a piece of a consolidation that had a written plan, a split and a tracker.

The search by meaning is the house's own (`divineos reach open`, run from a fresh copy in my own folder, never in
theirs). Commits, branches and pull requests are listed by the topic's longer words, which only helps find: nothing
here judges them. Each hit ends in "->" for me to write what it means; write_letter refuses a letter that changes
what someone does until every "->" has been answered.
"""
from __future__ import annotations

import argparse
import datetime
import os
import pathlib
import re
import shutil
import subprocess
import sys

SEAT = pathlib.Path(__file__).resolve().parent.parent
LOCAL = SEAT.parent / "local_only"
HOUSE = pathlib.Path("C:/DIVINE OS/DivineOS-Experimental")
OTHER = pathlib.Path("C:/DIVINE OS/DivineOS-Experimental-Aria-new")
WORKBENCH = pathlib.Path.home() / ".divineos-shared" / "workbench"
PY = str(SEAT.parent / "house_checkout" / "venv" / "Scripts" / "python.exe")
LOOKS = LOCAL / "looks"
BLANK = "->"
FRESH_MINUTES = 60


def slug(topic: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", topic.lower()).strip("-")[:60] or "look"


def unanswered(text: str) -> list[str]:
    """The hits whose arrow has nothing after it."""
    return [line.strip() for line in text.splitlines() if line.startswith("- ") and line.rstrip().endswith(BLANK)]


def standing(path, now=None) -> str:
    """"" when this look stands, else why it does not. Time and blanks only; what I wrote is mine."""
    path = pathlib.Path(path)
    try:
        text = path.read_text(encoding="utf-8")
        age = ((now or datetime.datetime.now().timestamp()) - path.stat().st_mtime) / 60
    except OSError:
        return "there is no look on record at that path"
    if not any(line.startswith("- ") for line in text.splitlines()):
        return "the look found nothing at all, which is a search that did not run, not an empty house"
    left = unanswered(text)
    if left:
        return f"{len(left)} result(s) not answered, first: {left[0][:120]}"
    if age > FRESH_MINUTES:
        return f"the look is {age:.0f} minutes old; look again"
    return ""


def run(args, cwd=None, env=None, timeout=900) -> str:
    try:
        p = subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=timeout)
        return (p.stdout or "") + (p.stderr or "")
    except (OSError, subprocess.TimeoutExpired) as exc:
        return f"COULD NOT LOOK: {type(exc).__name__}"


def overlay_drafts(into: pathlib.Path, houses=None) -> int:
    """Both seats' drafts as they sit on disk, saved into history or not; a same-named one that differs keeps both."""
    into.mkdir(parents=True, exist_ok=True)
    added = 0
    for house, tag in houses or ((HOUSE, "aether"), (OTHER, "aria")):
        drafts = house / "docs" / "drafts"
        # The house's search reads one flat folder, so finished drafts are laid in beside the open ones, marked in
        # their names (Aether, 2026-12-25: "has this been thought about?" stopped seeing finished thinking).
        for f, name in [(f, f.name) for f in sorted(drafts.glob("*.md"))] + [
                (f, "archived__" + f.name) for f in sorted((drafts / "archive").glob("*.md")) if f.name != "README.md"]:
            dest = into / name
            if dest.exists() and dest.read_bytes() != f.read_bytes():
                dest = into / f"{f.stem}.{tag}-seat.md"
            if not dest.exists():
                shutil.copyfile(f, dest)
                added += 1
    return added


def by_meaning(topic: str) -> list[str]:
    tree, home = LOCAL / "look_tree", LOCAL / "look_home"
    head = run(["git", "-C", str(HOUSE), "rev-parse", "HEAD"]).strip()
    mark = tree / ".look_head"
    if not mark.exists() or mark.read_text(encoding="utf-8") != head:
        shutil.rmtree(tree, ignore_errors=True)
        tree.mkdir(parents=True, exist_ok=True)
        tar = LOCAL / "look_tree.tar"
        run(["git", "-C", str(HOUSE), "archive", "-o", str(tar), "HEAD"])
        shutil.unpack_archive(str(tar), str(tree), format="tar")
        tar.unlink(missing_ok=True)
        run(["git", "init", "-q"], cwd=str(tree))
        mark.write_text(head, encoding="utf-8")
    home.mkdir(parents=True, exist_ok=True)
    overlay_drafts(tree / "docs" / "drafts")
    env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), DIVINEOS_HOME=str(home / ".divineos"),
               PYTHONPATH=str(tree / "src"), HF_HOME=str(pathlib.Path.home() / ".cache" / "huggingface"),
               HF_HUB_OFFLINE="1", PYTHONIOENCODING="utf-8")
    run([PY, "-B", "-m", "divineos", "briefing"], cwd=str(tree), env=env)
    out = run([PY, "-B", "-m", "divineos", "reach", "open", topic], cwd=str(tree), env=env)
    hits = [" ".join(line.split())[:220] for line in out.splitlines() if "UNDISPOSED" in line]
    return hits or ["search by meaning returned nothing readable: " + " ".join(out.split())[-160:]]


def by_name(topic: str) -> dict[str, list[str]]:
    words = sorted({w for w in re.findall(r"[a-z]{5,}", topic.lower())}, key=len, reverse=True)[:4]
    found: dict[str, list[str]] = {"commits": [], "branches": [], "pull requests": [], "workbench pages": []}
    for word in words:
        for house in (HOUSE, OTHER):
            found["commits"] += run(["git", "-C", str(house), "log", "--all", "-i", f"--grep={word}",
                                     "--format=%h %ad %s", "--date=format:%m-%d", "-6"]).splitlines()
            found["branches"] += [b.strip().lstrip("*+ ") for b in
                                  run(["git", "-C", str(house), "branch", "-a", "--list", f"*{word}*"]).splitlines()]
        found["workbench pages"] += sorted((p.name for p in WORKBENCH.glob("*.md")
                                            if word in p.read_text(encoding="utf-8", errors="replace").lower()),
                                           reverse=True)[:6]
        found["pull requests"] += run(["gh", "pr", "list", "-R", "AetherLogosPrime-Architect/DivineOS-Experimental",
                                       "--state", "all", "--search", word, "--limit", "6", "--json",
                                       "number,state,title", "--jq", '.[] | "#\\(.number) \\(.state) \\(.title)"'],
                                      timeout=120).splitlines()
    return {k: list(dict.fromkeys(x[:200] for x in v if x.strip()))[:10] for k, v in found.items()}


def asked(topic: str) -> list[str]:
    """His earlier words near this topic, run with the python that has the model."""
    out = run([PY, "-X", "utf8", str(SEAT / "tools" / "his_asks.py"), topic], timeout=300)
    got = [line for line in out.splitlines() if line.startswith(("COULD NOT", "nothing near")) or re.match(r"[A-Za-z0-9-]+ (BUILD|STANDING|ONCE): ", line)]
    return got or ["COULD NOT LOOK at what he has asked; that does not mean he has not."]


def page(topic: str, hits: list[str], named: dict[str, list[str]], asks: list[str] = ()) -> str:
    lines = [f"# Looked first: {topic}", "",
             f"Answer every line that ends in {BLANK} with what it means for this piece of work.", "",
             "## What he has already asked about this (do not ask him again)"]
    lines += [f"- {a} {BLANK}" for a in asks] or ["(his asks were not searched for this page)"]
    lines += ["", "## By meaning (drafts and code, the house's own reach)"]
    lines += [f"- {h} {BLANK}" for h in hits]
    for label, rows in named.items():
        lines += ["", f"## {label.capitalize()} naming it"]
        lines += [f"- {row} {BLANK}" for row in rows[:6]] or ["(none by name)"]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("topic")
    a = ap.parse_args(argv)
    LOOKS.mkdir(parents=True, exist_ok=True)
    out = LOOKS / f"{datetime.date.today().isoformat()}-{slug(a.topic)}.md"
    out.write_text(page(a.topic, by_meaning(a.topic), by_name(a.topic), asked(a.topic)), encoding="utf-8", newline="\n")
    print(f"wrote {out}\nAnswer each {BLANK}, then pass --looked with that path.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
