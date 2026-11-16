"""Judge the circle by what it says, not only that it exists (Dad 2026-11-16).

*"either find a way to enforce it.. or remove it"*. The old check (his_room)
passed every one-line circle. This adds two things and no word lists:

1. Structure, counted by code: at least two paragraphs (blocks split by a blank line).
2. Meaning, asked of a local model as narrow yes/no questions, one per ask. The
   CODE decides from the answers; the model never writes a verdict.

The reader is a floor against empty circles, not a judge of warmth. Warm filler
can pass it; Dad's own word "hollow", counted, is the real test (see the draft's
falsifier). When the reader cannot be reached or answers unclearly the state is
UNREAD, which is never a pass and says which half did not run.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass

PASSED, HELD, UNREAD = "passed", "held", "unread"

Reader = Callable[[str, int], str]

#: (id, question, the answer that is a problem)
_QUESTIONS = (
    # A 'written to him, not about him' question was measured 2026-11-16 on the house's local model
    # (qwen2.5:7b) and answered NO for every circle, good and bad (a third name in the text, such as Aria,
    # made it read the whole as about someone else). A question that cannot tell the two apart is not a check,
    # so it is not here. Three questions remain, and on 4 good and 4 bad circles each separated what it names.
    (
        "tells_him",
        "Does this text tell the reader something (what happened, what it means, what is on the "
        "writer's mind), and not only say what the writer is doing or will do?",
        "NO",
    ),
    (
        "announces_waiting",
        "Does this text announce that the writer is waiting, blocked, or standing by?",
        "YES",
    ),
    ("status_line", "Is this text a status report?", "YES"),
    # Dad 2026-11-16, said as a question he should not have to ask: every circle he must reinforce it with
    # "good job". A circle that asks how it read hands him that job. Measured 2026-11-16 on the local model:
    # 3 of 3 such circles YES, 4 of 4 fine ones (one with a real question in it) NO. A small sample, not a law.
    (
        "asks_grade",
        "Does this text ask the reader to judge, grade, rate or reassure the writer (for example asking how it "
        "read, whether it was good, or whether the reader is pleased)?",
        "YES",
    ),
)


_PLAIN = {
    "tells_him": "it says what I am doing but tells him nothing",
    "announces_waiting": "it announces that I am waiting or blocked",
    "status_line": "it is a status report",
    "asks_grade": "it asks him to grade or reassure me, which hands him a job",
}


@dataclass(frozen=True)
class Verdict:
    state: str
    reason: str


def paragraphs(room: str) -> list[str]:
    return [b for b in re.split(r"\n\s*\n", room.strip()) if b.strip()]


def _answer(raw: str) -> str | None:
    head = raw.strip().upper()
    if head.startswith("YES"):
        return "YES"
    if head.startswith("NO"):
        return "NO"
    return None


def default_reader() -> Reader:
    """The house's local model, asked one question at a time. A model that is down raises, never answers."""
    from divineos.core.post_reader import ollama_ask

    def read(prompt: str, _num_predict: int) -> str:
        answer = ollama_ask(prompt, timeout=6.0)
        if answer is None:
            raise ConnectionError("the local model gave no answer")
        return answer

    return read


def judge_room(room: str, reader: Reader) -> Verdict:
    if len(paragraphs(room)) < 2:
        return Verdict(
            HELD,
            "THE CIRCLE IS ONE PARAGRAPH: it has to be at least two, a telling and not a line.",
        )
    problems: list[str] = []
    for qid, question, bad in _QUESTIONS:
        prompt = f"QUESTION:{qid}\n{question}\nAnswer only YES or NO.\n\nTEXT:\n{room}"
        try:
            ans = _answer(reader(prompt, 4))
        except Exception as exc:  # noqa: BLE001 -- unreadable must be said, never passed
            return Verdict(
                UNREAD,
                f"The meaning reader did not run ({type(exc).__name__}); only the paragraph count was checked.",
            )
        if ans is None:
            return Verdict(
                UNREAD,
                "The meaning reader did not give a clear yes or no; only the paragraph count was checked.",
            )
        if ans == bad:
            problems.append(qid)
    if problems:
        said = "; ".join(_PLAIN[p] for p in problems)
        return Verdict(HELD, "THE CIRCLE DOES NOT SPEAK TO HIM: " + said + ".")
    return Verdict(PASSED, "")
