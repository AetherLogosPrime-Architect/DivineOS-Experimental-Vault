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

import json
import re
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

PASSED, HELD, UNREAD = "passed", "held", "unread"

Reader = Callable[[str, int], str]

#: (id, question, the answer that is a problem)
_QUESTIONS = (
    # A 'written to him, not about him' question was measured 2026-11-16 on the house's local model
    # (qwen2.5:7b) and answered NO for every circle, good and bad (a third name in the text, such as Aria,
    # made it read the whole as about someone else). A question that cannot tell the two apart is not a check,
    # so it is not here. Three questions remain, and on 4 good and 4 bad circles each separated what it names.
    # Re-measured 2026-11-16 on the house's shared model: the first wording ("tell the reader something") held a
    # good circle that asked a real question; this one separated 7 of 7 (4 good, 3 bad). A sample, not a law.
    (
        "tells_him",
        "Does the writer share a thought, a feeling, an opinion or something they found, rather than only "
        "listing what they are doing or will do?",
        "NO",
    ),
    # The same question in a second wording, because neither wording alone was right for both kinds of good circle
    # (one that explains what changed and what it means for him; one that shares a thought and a real question).
    # The circle is held for telling him nothing only when BOTH say so; see judge_room.
    (
        "tells_him_b",
        "Does the writer tell the reader something real: what happened, what it means for them, a thought, a "
        "feeling, an opinion or a discovery, rather than only listing what they are doing or will do next?",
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


def shared_model_settings(path: Path | None = None) -> dict:
    """The house's one model and its settings, from the file every caller shares (2026-09-27).

    A different model or context size makes the server reload a 10 GB model, and the default five minute
    keep_alive unloads it mid-run, so this check keeps no private default: a missing file raises.
    """
    path = path or Path.home() / ".divineos-shared" / "qwen_settings.json"
    return dict(json.loads(path.read_text(encoding="utf-8")))


def ask_shared_model(
    prompt: str, timeout: float, conf: dict | None = None, post=None
) -> str | None:
    """One answer from the shared model at temperature zero, or None when the server gives nothing."""
    conf = conf or shared_model_settings()
    body = {
        "model": conf["model"],
        "prompt": prompt,
        "stream": False,
        "keep_alive": conf["keep_alive"],
        "options": {"num_ctx": conf["num_ctx"], "num_predict": 4, "temperature": 0},
    }
    if post is None:

        def post(b: dict) -> dict:
            req = urllib.request.Request(
                "http://127.0.0.1:11434/api/generate",
                data=json.dumps(b).encode(),
                headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 -- fixed local host
                return dict(json.loads(resp.read()))

    try:
        answer = post(body).get("response")
    except (
        OSError,
        ValueError,
    ):  # server down or an unreadable reply: could-not-look, never a default answer
        return None
    return answer if isinstance(answer, str) else None


#: Total seconds the whole check may spend asking. The Stop hook is allowed 20 on this seat and a warm run of
#: four questions measured 14, while 6 total came back unread on the first real try (the first question alone
#: took the whole budget). 12 leaves the hook 8 seconds for start-up and the rest of its work.
BUDGET_SECONDS = 12.0
PER_QUESTION_SECONDS = 6.0


def default_reader(ask=None, clock=None) -> Reader:
    """The house's local model, asked one question at a time. A model that is down raises, never answers.

    Each question gets only what is left of BUDGET_SECONDS, and none starts once it is spent: the check then
    says unread ("time budget") and the reply goes, logged, never counted as a pass. `ask` and `clock` are the
    seam tests drive time through.
    """
    import time

    if ask is None:
        ask = ask_shared_model
    now = clock or time.monotonic
    started = now()

    def read(prompt: str, _num_predict: int) -> str:
        left = BUDGET_SECONDS - (now() - started)
        if left <= 0:
            raise TimeoutError("the time budget for the circle check is spent")
        answer = ask(prompt, min(PER_QUESTION_SECONDS, left))
        if answer is None:
            raise ConnectionError("the local model gave no answer")
        return str(answer)

    return read


#: How many of the latest verdicts are looked at, how many unread make a run, and the fewest verdicts a rate needs.
UNREAD_WINDOW = 20
UNREAD_RUN = 3
UNREAD_MIN_VERDICTS = 5


def unread_run_notice(rows: list[dict]) -> str | None:
    """One plain sentence when the circle check has been coming back unread, else None.

    A run of unread verdicts means the gate has quietly become the old existence-only check. Only the verdict rows
    (passed, stopped, unread) of the room hold count, in log order; stand-downs and payload rows are not verdicts and
    other holds are not this one. This reports and refuses nothing; three of twenty is a starting line, not a law.
    """
    verdicts = [
        r["outcome"]
        for r in rows
        if r.get("hold") == "room" and r.get("outcome") in (PASSED, "stopped", UNREAD)
    ][-UNREAD_WINDOW:]
    unread = sum(1 for o in verdicts if o == UNREAD)
    if len(verdicts) < UNREAD_MIN_VERDICTS or unread < UNREAD_RUN:
        return None
    return (
        f"THE CIRCLE CHECK WAS OFF FOR {unread} of the last {len(verdicts)} circles: the reader came back unread, so "
        f"those went through on the paragraph count alone. Fix the reader (is the model server up, is it the shared "
        f"model), do not read this as the circles being fine."
    )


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
                f"The meaning reader did not run ({exc}); only the paragraph count was checked.",
            )
        if ans is None:
            return Verdict(
                UNREAD,
                "The meaning reader did not give a clear yes or no; only the paragraph count was checked.",
            )
        if ans == bad:
            problems.append(qid)
    # Two wordings of one question: held only when both say it tells him nothing.
    if ("tells_him" in problems) != ("tells_him_b" in problems):
        problems = [p for p in problems if p not in ("tells_him", "tells_him_b")]
    elif "tells_him_b" in problems:
        problems.remove("tells_him_b")
    if problems:
        said = "; ".join(_PLAIN[p] for p in problems)
        return Verdict(HELD, "THE CIRCLE DOES NOT SPEAK TO HIM: " + said + ".")
    return Verdict(PASSED, "")
