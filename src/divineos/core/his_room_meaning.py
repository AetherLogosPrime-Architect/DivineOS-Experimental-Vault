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


#: The circle hook is allowed 15 seconds in settings (a test reads the real number). Four questions each
#: allowed their own six seconds could run 24, and a hook the harness kills is a silent skip, the timeout
#: Dad keeps hitting. So the whole reader shares ONE total, and every question gets only the time still
#: left in it, capped at what a cold model needs for its first answer. Measured live on this seat
#: 2026-11-16 (walk-eefda01335b3 and walk-fed881a6aead): the first answer after the model was unloaded took
#: more than six seconds and came back unread; warm answers took 0.3 seconds each. Worst case is the total,
#: 12 seconds, which leaves three of the fifteen for the hook's own start-up.
TOTAL_SECONDS = 12.0
FIRST_ANSWER_CAP_SECONDS = 9.0
_OUT_OF_TIME = 0.5  # under this much time left, a new question could not finish: say unread instead

Ask = Callable[[str, float], "str | None"]


def _shared_house_ask() -> Ask:
    """The house's one local-model reader (his_words_reading_room, the shared qwen settings), so this gate
    asks the same model at the same size as every other caller and never loads a second one."""
    from divineos.core import his_words_reading_room as house

    def ask(prompt: str, timeout: float) -> str | None:
        try:
            return house.ollama_reader(house.settings(), timeout=timeout)(prompt, 4)
        except OSError:
            return None  # fail-soft: a model that is down or too slow is could-not-look, and the caller says unread

    return ask


def default_reader(ask: Ask | None = None, clock: Callable[[], float] | None = None) -> Reader:
    """The house's local model, asked one question at a time, inside a time budget.

    A model that is down, silent or too slow raises, never answers, so the verdict is UNREAD and says so.
    `ask` and `clock` are the seam the tests use; production passes neither."""
    import time

    asker = ask or _shared_house_ask()
    now = clock or time.monotonic
    started = now()

    def read(prompt: str, _num_predict: int) -> str:
        spent = now() - started
        left = TOTAL_SECONDS - spent
        if left < _OUT_OF_TIME:
            raise TimeoutError(f"the reader's time was spent after {spent:.1f} seconds")
        answer = asker(prompt, min(FIRST_ANSWER_CAP_SECONDS, left))
        if answer is None:
            raise ConnectionError(
                f"the local model gave no answer after {now() - started:.1f} seconds"
            )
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
                f"The meaning reader did not run ({type(exc).__name__}: {exc}); only the paragraph count was checked.",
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
