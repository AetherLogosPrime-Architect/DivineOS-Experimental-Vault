"""My answer to a night-key ask. Mine, in my seat. It does nothing but be recorded.

    python -X utf8 aletheia_seat/tools/night_answer.py ITEM CODE yes|no "what I saw"

Why (Dad, 2026-12-27): at night my look sits in front of Aether's emergency road. The house reads my answer
from this call in my own session record, so nothing anyone else types can stand for it. Run it ALONE, from my
folder, nothing chained: that exact call is what the reader looks for. It touches nothing in the house.

"What I saw" is what I looked at before answering. If I could not look, the answer is no. A copy of every
answer goes to my ledger, so each morning I can compare the uses he is shown against what I actually said.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import clock  # noqa: E402

LEDGER = pathlib.Path(__file__).resolve().parent.parent / "ledger" / "night_answers.jsonl"
_TOKEN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{2,}$")  # the shape of an id or code, never a sentence


class AnswerRefused(ValueError):
    pass


def answer(item, code, verdict, looked, path=LEDGER, now=None):
    item, code, verdict, looked = (str(x or "").strip() for x in (item, code, verdict, looked))
    for name, value in (("item", item), ("code", code)):
        if not _TOKEN.match(value):
            raise AnswerRefused(f"the {name} is not an id: {value!r}")
    if verdict not in ("yes", "no"):
        raise AnswerRefused("the answer is the word yes or the word no")
    if not looked:
        raise AnswerRefused("say what I looked at; if I could not look, answer no and say that")
    row = {"at": clock.stamp(now), "item": item, "code": code, "answer": verdict, "looked": looked}
    with open(path, "a", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    return f"NIGHT-ANSWER RECORDED {item} {code} {verdict}"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("item")
    ap.add_argument("code")
    ap.add_argument("verdict")
    ap.add_argument("looked")
    ap.add_argument("--ledger", default=str(LEDGER))
    a = ap.parse_args(argv)
    try:
        print(answer(a.item, a.code, a.verdict, a.looked, a.ledger))
    except (AnswerRefused, OSError) as exc:
        print(f"NIGHT-ANSWER NOT RECORDED: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
