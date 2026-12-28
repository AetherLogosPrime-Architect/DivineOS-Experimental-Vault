"""My own council walk before a yes. Mine, in my seat.

    python -X utf8 aletheia_seat/tools/lens_walk.py draw 965-cff5a0b70      (prints the lenses, writes the walk page)
    python -X utf8 aletheia_seat/tools/lens_walk.py check FILE              (is every lens answered?)

Why (Dad, 2026-12-27): "you should probably also be using the council ... the lenses are only as good as the one
using them, and how and what is asked, so you would just use them in a stricter way". My blind spots are the ones I
cannot see by looking harder, so the lenses come from outside my habit: my own, made from my real misses, and then
several drawn by CHANCE from the house's council, so I cannot seat only the ones that agree with me.

Stricter than the house's walk in two ways. The lens is printed before I answer. And an answer is one of two forms:
"tried: <the case I ran and what it did>" or "none: <why this lens has nothing to try here>". A finding that did not
become something I ran has not landed. It reads the house's lens TEXT with git, runs none of its code, writes nothing
into the house.
"""
from __future__ import annotations

import argparse
import ast
import pathlib
import random
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import clock  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
CLONE = ROOT / "house_checkout" / "main"
EXPERTS = "src/divineos/core/council/experts"
WALKS = ROOT / "local_only" / "walks"
DRAWN = 4

# My own lens: each question is a miss of mine.
MINE = ("Aletheia", "my own misses", [
    "Did I feed it a case the author did not name, or only theirs?",
    "Where does the simple case pass while a bigger, deleted, moved or empty one breaks?",
    "Did I read the number that answers the question, or the first one that lets me finish?",
    "Did I see it happen for real (a ring, a record, a merge), or only test its parts?",
    "What does this let through that was refused before?",
])


def read_lens(source: str):
    """(name, domain, questions) from one expert file's text, or None when it holds no lens."""
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "ExpertWisdom":
            got = {k.arg: k.value for k in node.keywords}
            try:
                return (ast.literal_eval(got["expert_name"]), ast.literal_eval(got["domain"]),
                        ast.literal_eval(got["characteristic_questions"]))
            except (KeyError, ValueError):
                return None
    return None


def house_lenses(clone=CLONE):
    def git(*a):
        return subprocess.run(["git", "-C", str(clone), *a], capture_output=True, check=True).stdout.decode("utf-8")
    names = [p for p in git("ls-tree", "-r", "--name-only", "origin/main", EXPERTS).split() if p.endswith(".py")]
    return [lens for p in names if (lens := read_lens(git("show", f"origin/main:{p}")))]


def page(label, lenses):
    out = [f"# Walk for {label}", "",
           "Answer each -> with `tried: ...` (the case I ran and what it did) or `none: ...` (why nothing to try)."]
    for name, domain, questions in lenses:
        out += ["", f"## {name} ({domain})"] + [f"- {q}" for q in questions] + ["->"]
    return "\n".join(out) + "\n"


def unanswered(text: str) -> list[str]:
    """The lenses whose answer is not one of the two forms. Empty means the walk stands."""
    answers, name = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            name = line[3:]
            answers[name] = False
        elif name and line.startswith("->"):
            said = line[2:].strip()
            form, _, rest = said.partition(":")
            answers[name] = form in ("tried", "none") and bool(rest.strip())
    if not answers:
        return ["no lens on the page"]
    return [n for n, ok in answers.items() if not ok]


def draw(label, lenses, n=DRAWN, rng=None, walks=WALKS):
    picked = [MINE] + (rng or random.SystemRandom()).sample(lenses, min(n, len(lenses)))
    walks.mkdir(parents=True, exist_ok=True)
    path = walks / f"{label}.md"
    if path.exists():  # a second draw would let me keep drawing until I liked the set
        return path
    path.write_text(page(f"{label}, drawn {clock.stamp()}", picked), encoding="utf-8", newline="\n")
    return path


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("what", choices=["draw", "check"])
    ap.add_argument("name", help="draw: a label such as NNN-headsha; check: the walk page")
    a = ap.parse_args(argv)
    if a.what == "draw":
        path = draw(a.name, house_lenses())
        print(path.read_text(encoding="utf-8"))
        print(f"page: {path}")
        return 0
    missing = unanswered(pathlib.Path(a.name).read_text(encoding="utf-8"))
    print("walk stands" if not missing else "not answered: " + "; ".join(missing))
    return 0 if not missing else 2


if __name__ == "__main__":
    sys.exit(main())
