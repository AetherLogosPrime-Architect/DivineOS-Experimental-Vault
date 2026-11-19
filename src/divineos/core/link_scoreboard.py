"""A scoreboard for the memory link: does the right lesson ARRIVE on the sentences I would really say.

Built 2026-11-11 (walk-986cf25d9e65, council-6ff510a73b3d, prereg-ee9031af6ad5). The plan changes how the
link matches, and a change with no before-number is a belief. This is the before-number, and the
after-number, on the same sentences.

Three ways a measure like this goes quietly wrong, each pinned by a test:
- A pass is not an arrival. The live link keeps only the top few across sources, so a lesson that clears the
  bar but is not shown never reached the turn. Only ``surfaced`` rows count.
- A failed look is not a zero. If the sentence could not be turned into a vector, the case is counted apart
  and the report is not ok; it is never a miss and never a clean negative.
- An instrument that cannot fail proves nothing. An impossible expectation must score as a miss, and an
  expectation too short to mean anything is refused, because a vague answer key lets the exam pass by
  matching everything (the game-walk's cheapest route).

Cases come from a JSON list: ``{"sentence", "expect": [substrings], "kind": "positive" | "negative"}``. A
positive case is a hit when a shown item's full text contains one of its expect substrings. A negative case
is a false arrival when any shown item contains ANY expect substring from the file (a known lesson turned
up where none belongs). The file's hash is recorded so a sealed set can be shown not to have moved.

Not closed here, said out loud: this trusts the meaning of ``surfaced`` set by the retriever's
``explain_turn``. If that meaning changes, the number moves with it, so a later test must pin it.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from typing import Any

_LOOK_FAILURES = (RuntimeError, OSError, ValueError)
MIN_EXPECT_CHARS = 12


class ScoreboardCaseError(Exception):
    """The case file itself is unfit to grade with. Never swallowed as a failed look."""


@dataclass
class ScoreReport:
    positives: int = 0
    negatives: int = 0
    hits: int = 0
    misses: int = 0
    false_arrivals: int = 0
    could_not_look: int = 0
    details: list[dict[str, Any]] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return self.could_not_look == 0

    @property
    def hit_rate(self) -> float | None:
        looked = self.hits + self.misses
        return None if looked == 0 else self.hits / looked


def case_file_hash(cases: list[dict[str, Any]]) -> str:
    blob = json.dumps(cases, sort_keys=True, ensure_ascii=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def _validate(cases: list[dict[str, Any]]) -> None:
    for case in cases:
        sentence = (case.get("sentence") or "").strip()
        if not sentence:
            raise ScoreboardCaseError("a case has no sentence")
        expect = case.get("expect", [])
        if case.get("kind", "positive") == "positive" and not expect:
            if "label" in case:
                # Cards for the post-reader's claim-typing exam carry a label and no expectation. They are the
                # right cards for another instrument, not broken ones (2026-11-19: this message once sent a builder
                # hunting for a fault in them), so say which exam they belong to.
                raise ScoreboardCaseError(
                    f"this card has a 'label' key and no 'expect': it looks like a post-reader claim card, "
                    f"made for a different exam than the link scoreboard: {sentence[:60]}"
                )
            raise ScoreboardCaseError(f"positive case has nothing to find: {sentence[:60]}")
        for text in expect:
            if len(text.strip()) < MIN_EXPECT_CHARS:
                raise ScoreboardCaseError(
                    f"expectation too short to mean anything ({len(text.strip())} < {MIN_EXPECT_CHARS}): {text!r}"
                )
            if text.strip().lower() in sentence.lower():
                # The cheapest break (Schneier): any stored copy of the sentence would then be an automatic hit.
                raise ScoreboardCaseError(f"expectation appears inside its own sentence: {text!r}")


def _markers(cases: list[dict[str, Any]]) -> list[str]:
    seen: list[str] = []
    for case in cases:
        for text in case.get("expect", []):
            low = text.lower()
            if low not in seen:
                seen.append(low)
    return seen


def score_cases(
    cases: list[dict[str, Any]],
    explain: Callable[[str], list[dict[str, Any]]],
    content_of: Callable[[str], str | None],
    stored_texts: Iterable[str] = (),
) -> ScoreReport:
    _validate(cases)
    report = ScoreReport()
    markers = _markers(cases)
    stored_low = [t.lower() for t in stored_texts]
    for case in cases:
        sentence = case["sentence"]
        kind = case.get("kind", "positive")
        # The exam is graded by the store it searches (Godel): a sentence sitting in it word for word can
        # be a memorized hit, so it is flagged and never read as matching by meaning.
        verbatim = any(sentence.lower() in t for t in stored_low)
        try:
            rows = explain(sentence)
        except _LOOK_FAILURES as exc:
            report.could_not_look += 1
            report.details.append(
                {
                    "sentence": sentence,
                    "kind": kind,
                    "state": "could-not-look",
                    "why": f"{type(exc).__name__}: {exc}",
                }
            )
            continue
        text_of = {row["id"]: (content_of(row["id"]) or "").lower() for row in rows}
        shown = [row["id"] for row in rows if row.get("surfaced")]
        if kind == "negative":
            report.negatives += 1
            leaked = [i for i in shown if any(m in text_of[i] for m in markers)]
            if leaked:
                report.false_arrivals += 1
            report.details.append(
                {
                    "sentence": sentence,
                    "kind": kind,
                    "state": "false-arrival" if leaked else "clean",
                    "shown": shown,
                    "verbatim_in_store": verbatim,
                }
            )
            continue
        report.positives += 1
        wanted = [e.lower() for e in case["expect"]]
        arrived = [i for i in shown if any(w in text_of[i] for w in wanted)]
        passed_not_shown = any(
            row.get("passed")
            and not row.get("surfaced")
            and any(w in text_of[row["id"]] for w in wanted)
            for row in rows
        )
        if arrived:
            report.hits += 1
        else:
            report.misses += 1
        report.details.append(
            {
                "sentence": sentence,
                "kind": kind,
                "state": "hit" if arrived else "miss",
                "shown": shown,
                "passed_not_shown": passed_not_shown,
                "verbatim_in_store": verbatim,
            }
        )
    return report


def _live() -> tuple[dict[str, str], Callable[[str], list[dict[str, Any]]]]:
    """The real link, read the way ``linkage why`` reads it (read-only): the text of every item by id, and explain.

    One place guards the three ways a live run goes quietly wrong (unusable embedder, unreadable drawer, an empty
    knowledge lane), so the exam and the probe cannot read the link in two different ways.
    """
    from divineos.core import light_embedder, memory_linkage_retriever, memory_linkage_retriever_v2

    ok, why = light_embedder.available()
    if not ok:
        raise RuntimeError(f"cannot run: {why}")
    memory_linkage_retriever._EMBEDDING_CACHE.clear()
    memory_linkage_retriever._ensure_cache()
    state = memory_linkage_retriever.lane_state()
    if state.get("drawer_error"):
        # An unreadable drawer empties the search; scored as it stands it reads as every sentence missing.
        raise RuntimeError(
            f"the drawer could not be read: {state['drawer_error']}. Run `divineos linkage status` to see why."
        )
    if not memory_linkage_retriever._EMBEDDING_CACHE.get("knowledge"):
        # The lessons live in the knowledge lane. Another lane loading does not make a scored run honest.
        raise RuntimeError(
            "nothing is searchable in the knowledge lane, where the lessons live. "
            "Run `divineos linkage warm`, then score again."
        )
    contents = {
        item.id: item.content
        for items in memory_linkage_retriever._EMBEDDING_CACHE.values()
        for item in items
    }

    def explain(sentence: str) -> list[dict[str, Any]]:
        rows: list[dict[str, Any]] = []
        for source in memory_linkage_retriever_v2.explain_turn(sentence, None, 0):
            rows.extend(source["rows"])  # type: ignore[arg-type]
        return rows

    return contents, explain


def run_live(cases: list[dict[str, Any]]) -> ScoreReport:
    """Score the cases against the real link."""
    contents, explain = _live()
    return score_cases(cases, explain, contents.get, stored_texts=contents.values())


# ---- The tail-recall probe: the exam nobody writes -----------------------------------------------------------------
# The sentence exam above is written by me, and every lesson in it already has a short hand-written twin, so it
# cannot see the cutoff: a short text is read whole. This one is sampled from the store itself. For each long
# knowledge entry it asks, in the entry's own words, a sentence from the start (the control) and a sentence from
# past the point the encoder stops reading. The gap between how often each comes back IS the cutoff, measured.

TAIL_FROM = 1300  # characters. The encoder reads about its first 256 tokens, roughly the first 1000 characters.
HEAD_TO = 300
MIN_WORDS = 8
MAX_WORDS = 40


@dataclass
class ProbeReport:
    entries: int = 0
    head_hits: int = 0
    tail_hits: int = 0
    skipped: int = 0
    could_not_look: int = 0
    # How many of the lessons are long enough to HAVE a tail at all. This is the population the probe's rates are
    # about; `skipped` also counts every short lesson, which the probe was never asking about, so it cannot stand
    # as the denominator (the first version did, and printed "3.5% coverage" for a probe that had read 42 of 42+).
    long_total: int = 0
    details: list[dict[str, Any]] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return self.could_not_look == 0

    @property
    def head_rate(self) -> float | None:
        return None if self.entries == 0 else self.head_hits / self.entries

    @property
    def tail_rate(self) -> float | None:
        return None if self.entries == 0 else self.tail_hits / self.entries


def _sentences(text: str) -> list[tuple[int, str]]:
    found: list[tuple[int, str]] = []
    for match in re.finditer(r"[^.!?]+[.!?]+|[^.!?]+$", text):
        raw = match.group(0)
        stripped = raw.strip()
        if stripped:
            found.append((match.start() + (len(raw) - len(raw.lstrip())), stripped))
    return found


def _usable(sentence: str) -> bool:
    return MIN_WORDS <= len(sentence.split()) <= MAX_WORDS


def _pick(candidates: list[str], entry_id: str) -> str:
    """One candidate, chosen by the entry's id so the same store gives the same exam every time."""
    return candidates[
        int(hashlib.sha256(entry_id.encode("utf-8")).hexdigest(), 16) % len(candidates)
    ]


def sample_probe_cases(entries: Iterable[tuple[str, str]]) -> tuple[list[dict[str, str]], int]:
    """(cases, skipped). A case is {id, head, tail}; an entry with no tail sentence or no head sentence is skipped."""
    cases: list[dict[str, str]] = []
    skipped = 0
    for entry_id, text in entries:
        sentences = _sentences(text)
        heads = [s for start, s in sentences if _usable(s) and start + len(s) <= HEAD_TO]
        tails = [s for start, s in sentences if _usable(s) and start >= TAIL_FROM]
        if len(text) < TAIL_FROM + 100 or not heads or not tails:
            skipped += 1
            continue
        cases.append({"id": entry_id, "head": heads[0], "tail": _pick(tails, entry_id)})
    return cases, skipped


def run_probe(
    entries: Iterable[tuple[str, str]], explain: Callable[[str], list[dict[str, Any]]]
) -> ProbeReport:
    entries = list(entries)
    cases, skipped = sample_probe_cases(entries)
    report = ProbeReport(
        skipped=skipped, long_total=sum(1 for _id, text in entries if len(text) >= TAIL_FROM + 100)
    )
    for case in cases:
        try:
            head_rows = explain(case["head"])
            tail_rows = explain(case["tail"])
        except _LOOK_FAILURES:
            report.could_not_look += 1  # the pair is dropped whole, so the comparison stays paired
            continue
        head = any(r.get("surfaced") and r["id"] == case["id"] for r in head_rows)
        tail = any(r.get("surfaced") and r["id"] == case["id"] for r in tail_rows)
        report.entries += 1
        report.head_hits += int(head)
        report.tail_hits += int(tail)
        report.details.append({"id": case["id"], "head": head, "tail": tail})
    return report


def run_probe_live() -> ProbeReport:
    """The tail-recall probe on every long knowledge entry of the real store."""
    contents, explain = _live()
    entries = [(i, t) for i, t in contents.items() if i.startswith("knowledge-")]
    return run_probe(entries, explain)
