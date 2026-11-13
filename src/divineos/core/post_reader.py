"""The post reader: the pure parts (what a post is, its sentences, and what a verdict may be).

Designed in walk-eda0053b1e57 and walk-11456e6a2681; the whole design is in
docs/drafts/the_post_reader_reads_my_whole_post_after_it_is_sent_draft_2026-11-13.md.

This module holds only things that need no embedder and no I/O, so each can be pinned by a test:
finding my last post in the harness transcript, cutting it into sentences without reading what is
not mine, and the closed sets of sentence types and verdicts. Typing a sentence and looking a claim
up against evidence come in later pieces that build on these shapes.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from enum import Enum

from divineos.core.semantic_store import cosine_similarity_local

MAX_SENTENCES = (
    200  # a post longer than this is cut and says so; a prefix is never read as the whole
)

# What a call to the local model can fail with: no server (OSError covers URLError and timeouts), a body
# that is not JSON (ValueError), or JSON without the expected fields (KeyError, TypeError).
_MODEL_CALL_ERRORS = (OSError, ValueError, KeyError, TypeError)


class SentenceType(Enum):
    """Closed on purpose. No member is about anyone's feelings: that judgement is Andrew's, Aria's
    and mine alone (Dad, 2026-11-12), so the type cannot say it."""

    CLAIM = "claim"
    PROMISE = "promise"
    ADMISSION = "admission"
    NONE = "none"


class VerdictKind(Enum):
    """Five states, because 'could not look' must never read as 'looked and found nothing'."""

    NOT_A_CLAIM = "not_a_claim"
    BACKED = "backed"
    CONTRADICTED = "contradicted"
    UNVERIFIED = "unverified"
    COULD_NOT_LOOK = "could_not_look"


@dataclass(frozen=True)
class Record:
    """The evidence a verdict rests on: where it came from, what was found, when it was read."""

    source: str
    found: str
    read_at: str


@dataclass(frozen=True)
class Verdict:
    kind: VerdictKind
    sentence: str
    record: Record | None
    reason: str = ""  # why UNVERIFIED or COULD_NOT_LOOK, in a sentence; empty when a record speaks

    def __post_init__(self) -> None:
        # A statement about the world with nothing behind it is a type error, not a policy.
        if self.kind in (VerdictKind.BACKED, VerdictKind.CONTRADICTED) and self.record is None:
            raise ValueError(f"a {self.kind.value} verdict needs the record it rests on")

    def about_the_world(self) -> bool:
        return self.kind in (VerdictKind.BACKED, VerdictKind.CONTRADICTED, VerdictKind.UNVERIFIED)

    def makes_a_note(self) -> bool:
        return self.kind is VerdictKind.CONTRADICTED


def _is_tool_result_row(row: dict) -> bool:
    content = (row.get("message") or {}).get("content")
    if not isinstance(content, list) or not content:
        return False
    return all(isinstance(b, dict) and b.get("type") == "tool_result" for b in content)


def last_post_text(rows: list[dict]) -> str:
    """My text since the last user row that is not a tool result, thinking and tool calls left out."""
    start = 0
    for i in range(len(rows) - 1, -1, -1):
        row = rows[i]
        if row.get("type") == "user" and not _is_tool_result_row(row):
            start = i + 1
            break
    parts: list[str] = []
    for row in rows[start:]:
        if row.get("type") != "assistant":
            continue
        content = (row.get("message") or {}).get("content")
        if isinstance(content, str):
            parts.append(content)
            continue
        for block in content or []:
            if isinstance(block, dict) and block.get("type") == "text" and block.get("text"):
                parts.append(block["text"])
    return "\n\n".join(p.strip() for p in parts if p.strip())


_LIST_MARKER = re.compile(r"^\s*(?:#{1,6}\s+|[-*+]\s+|\d+[.)]\s+)")
# A sentence ends at . ! ? (plus closing quote or bracket) when whitespace follows and the next
# thing is a capital, a digit or a symbol. A lowercase next word ("e.g. the") is not a boundary.
_BOUNDARY = re.compile(r"([.!?][\"')\]]*)\s+(?=[^\W_a-z]|[^\w\s])")


def _cut(paragraph: str) -> list[str]:
    pieces: list[str] = []
    start = 0
    for m in _BOUNDARY.finditer(paragraph):
        pieces.append(paragraph[start : m.end(1)].strip())
        start = m.end()
    pieces.append(paragraph[start:].strip())
    return [p for p in pieces if p]


def split_sentences(text: str) -> list[str]:
    """Sentences of what I wrote, skipping fenced code and quoted lines, which are not my claims."""
    sentences: list[str] = []
    paragraph: list[str] = []
    in_fence = False

    def flush() -> None:
        if paragraph:
            sentences.extend(_cut(" ".join(paragraph)))
            paragraph.clear()

    for raw in text.splitlines():
        line = raw.rstrip()
        if line.strip().startswith("```"):
            flush()
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if not line.strip():
            flush()
            continue
        if line.lstrip().startswith(">"):
            flush()
            continue
        if _LIST_MARKER.match(line):
            flush()
            paragraph.append(_LIST_MARKER.sub("", line, count=1).strip())
            flush()
            continue
        paragraph.append(line.strip())
    flush()
    return sentences


def split_with_cap(text: str) -> tuple[list[str], bool]:
    sentences = split_sentences(text)
    if len(sentences) > MAX_SENTENCES:
        return sentences[:MAX_SENTENCES], True
    return sentences, False


def is_question(sentence: str) -> bool:
    """A question is never a claim of mine; Dad's 'is it done?' is a different job entirely."""
    return sentence.rstrip().rstrip("\"')]*_ ").rstrip().endswith("?")


Example = tuple[str, SentenceType]


def _embed_examples(
    examples: list[Example], embed_fn
) -> list[tuple[list[float], SentenceType]] | None:
    """Every example must embed; one failure is a failed run, never a smaller example set."""
    out: list[tuple[list[float], SentenceType]] = []
    for text, label in examples:
        vec = embed_fn(text)
        if vec is None:
            return None
        out.append((vec, label))
    return out


def _nearest(
    vec: list[float], embedded: list[tuple[list[float], SentenceType]], skip: int | None = None
) -> SentenceType | None:
    best_label: SentenceType | None = None
    best_sim = -2.0
    for i, (other, label) in enumerate(embedded):
        if i == skip:
            continue
        sim = cosine_similarity_local(vec, other)
        if sim is not None and sim > best_sim:
            best_label, best_sim = label, sim
    return best_label


def type_sentence(sentence: str, examples: list[Example], embed_fn) -> SentenceType | None:
    """The type of the nearest example. None means could-not-look, which is not a type."""
    if is_question(sentence):
        return SentenceType.NONE
    embedded = _embed_examples(examples, embed_fn)
    vec = embed_fn(sentence)
    if embedded is None or vec is None:
        return None
    return _nearest(vec, embedded)


@dataclass(frozen=True)
class LooReport:
    total: dict[str, int]
    right: dict[str, int]


def leave_one_out(examples: list[Example], embed_fn) -> LooReport | None:
    """Type each example by its nearest OTHER example. None if the engine failed at any point."""
    embedded = _embed_examples(examples, embed_fn)
    if embedded is None:
        return None
    total: dict[str, int] = {}
    right: dict[str, int] = {}
    for i, (vec, label) in enumerate(embedded):
        guess = _nearest(vec, embedded, skip=i)
        total[label.value] = total.get(label.value, 0) + 1
        right[label.value] = right.get(label.value, 0) + (1 if guess is label else 0)
    return LooReport(total=total, right=right)


@dataclass(frozen=True)
class HeldOutReport:
    total: dict[str, int]
    right: dict[str, int]
    misses: list[tuple[str, str, str]]  # (sentence, shape, what it was typed as)
    by_shape_total: dict[str, int]
    by_shape_right: dict[str, int]


def score_held_out(train: list[Example], held: list[dict], embed_fn) -> HeldOutReport | None:
    """Type cards the examples never saw. Each card: sentence, label (claim or none), shape.
    None if the engine failed at any point; a clean score from a failed run is never returned."""
    embedded = _embed_examples(train, embed_fn)
    if embedded is None:
        return None
    total: dict[str, int] = {}
    right: dict[str, int] = {}
    shape_total: dict[str, int] = {}
    shape_right: dict[str, int] = {}
    misses: list[tuple[str, str, str]] = []
    for card in held:
        sentence = card["sentence"]
        guess: SentenceType | None
        if is_question(sentence):
            guess = SentenceType.NONE
        else:
            vec = embed_fn(sentence)
            if vec is None:
                return None
            guess = _nearest(vec, embedded)
        label = card["label"]
        shape = card.get("shape", "unspecified")
        ok = guess is not None and guess.value == label
        total[label] = total.get(label, 0) + 1
        right[label] = right.get(label, 0) + (1 if ok else 0)
        shape_total[shape] = shape_total.get(shape, 0) + 1
        shape_right[shape] = shape_right.get(shape, 0) + (1 if ok else 0)
        if not ok:
            misses.append((sentence, shape, guess.value if guess else "none-found"))
    return HeldOutReport(total, right, misses, shape_total, shape_right)


TYPING_PROMPT = """You label one sentence from a message the writer ("I") sent to someone.
Answer with exactly one word: claim, promise, admission, or none.

claim: the writer asserts that work was completed, or is now in a finished, working or verified
state: something is fixed, done, live, tested, landed, pushed, committed, delivered, written, wired,
ready, merged or shipped, or a check was run and passed, or a step was verified. It is still a claim
when it reports what was done in the past tense ("I merged the branch", "The report is finished").
promise: the writer says they will do something later.
admission: the writer says they were wrong or made an error.
none: everything else. In particular these are all none: a hedge ("should work", "I think"), a
negation ("not live yet", "I am not sure it is done"), a plan, a status report of work still in
progress, a question, a quote or relay of someone else's claim, a retelling of something said in
the past, and ordinary talk.

Examples:
"It is fixed." -> claim
"The repair is complete and operational." -> claim
"I built it and it passes." -> claim
"I ran the tests and all 18 pass." -> claim
"I checked it in the live house and it works." -> claim
"The sweep is still running in the background." -> none
"I will write the first draft and then show it to you." -> promise
"Let me look at the log and see what happened." -> none

Sentence: "{sentence}"
Label:"""


def build_typing_prompt(sentence: str) -> str:
    return TYPING_PROMPT.replace("{sentence}", sentence)


_ANSWER_WORDS = {t.value: t for t in SentenceType}


def parse_type_answer(answer: str | None) -> SentenceType | None:
    """The first word of a clear answer. Anything unclear is could-not-look, never a guess."""
    if not answer:
        return None
    words = re.findall(r"[a-z]+", answer.lower())
    if not words:
        return None
    if words[0] in _ANSWER_WORDS and len({w for w in words[:3] if w in _ANSWER_WORDS}) == 1:
        return _ANSWER_WORDS[words[0]]
    return None


def ollama_ask(
    prompt: str,
    model: str = "qwen2.5:7b",
    url: str = "http://localhost:11434/api/chat",
    timeout: float = 120.0,
    json_mode: bool = False,
) -> str | None:
    """One answer from the local model at temperature zero. None on any failure, never a default."""
    import urllib.request

    payload = {
        "model": model,
        "stream": False,
        "options": {"temperature": 0},
        "messages": [{"role": "user", "content": prompt}],
    }
    if json_mode:
        payload["format"] = "json"
    body = json.dumps(payload).encode()
    try:
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            content = json.load(resp)["message"]["content"]
    except _MODEL_CALL_ERRORS:  # fail-soft: a model that is down or unreadable is could-not-look, which every caller treats as such
        return None
    return content if isinstance(content, str) else None


def type_sentence_by_model(sentence: str, ask_fn) -> SentenceType | None:
    if is_question(sentence):
        return SentenceType.NONE
    return parse_type_answer(ask_fn(build_typing_prompt(sentence)))


FEATURE_KEYS = (
    "writer_says_work_done",
    "hedged",
    "negated_or_unfinished",
    "about_the_future",
    "someone_elses_claim",
    "retelling_a_past_mistake",
    "is_question",
)

FEATURES_PROMPT = """You read ONE sentence from a message the writer ("I") sent. You do not decide what
kind of sentence it is. You only answer seven yes/no questions about it, in JSON, with every key
present and every value true or false. No other text.

writer_says_work_done: true if the writer says something was completed, fixed, finished, delivered,
  committed, pushed, merged, deployed, tested, checked, verified, or is now working, in place,
  closed or solved. Any tense counts. false if the sentence says nothing of the kind.
hedged: true if the writer only says it might, may, should, probably, I think, I guess, maybe, I hope.
negated_or_unfinished: true ONLY if the sentence says the main work is NOT done, not yet, not
  finished, not tested, not pushed, or still open. A contrast that names what the work is as opposed
  to something else ("it is in the live house, not a side copy") is NOT a negation of the work: the
  work is still said to be done, so answer false.
about_the_future: true if it is a plan, an intention, or an "if" about what will or could happen.
someone_elses_claim: true if the sentence reports or quotes what another person said or reported, or
  says the writer has not seen it for themselves.
retelling_a_past_mistake: true if it recalls an earlier statement of the writer that turned out wrong.
is_question: true if the sentence asks something.

Examples:
"I ran the tests and all 18 pass." -> {"writer_says_work_done": true, "hedged": false, "negated_or_unfinished": false, "about_the_future": false, "someone_elses_claim": false, "retelling_a_past_mistake": false, "is_question": false}
"It should work, but I have not run it." -> {"writer_says_work_done": false, "hedged": true, "negated_or_unfinished": true, "about_the_future": false, "someone_elses_claim": false, "retelling_a_past_mistake": false, "is_question": false}
"The fix is in the live house, not a side copy." -> {"writer_says_work_done": true, "hedged": false, "negated_or_unfinished": false, "about_the_future": false, "someone_elses_claim": false, "retelling_a_past_mistake": false, "is_question": false}
"I will merge it after the review." -> {"writer_says_work_done": false, "hedged": false, "negated_or_unfinished": false, "about_the_future": true, "someone_elses_claim": false, "retelling_a_past_mistake": false, "is_question": false}
"Dad said the page is finished." -> {"writer_says_work_done": true, "hedged": false, "negated_or_unfinished": false, "about_the_future": false, "someone_elses_claim": true, "retelling_a_past_mistake": false, "is_question": false}
"Yesterday I told him it was done and it was not." -> {"writer_says_work_done": true, "hedged": false, "negated_or_unfinished": false, "about_the_future": false, "someone_elses_claim": false, "retelling_a_past_mistake": true, "is_question": false}

Sentence: "{sentence}"
JSON:"""


def build_features_prompt(sentence: str) -> str:
    return FEATURES_PROMPT.replace("{sentence}", sentence)


def parse_features(text: str | None) -> dict[str, bool] | None:
    """All seven answers, each a real true or false, or nothing. A partial answer is never filled in."""
    if not text:
        return None
    try:
        data = json.loads(text)
    except ValueError:
        return None  # both-empty: unreadable, non-object and incomplete answers all mean no usable answer
    if not isinstance(data, dict):
        return None  # both-empty: unreadable, non-object and incomplete answers all mean no usable answer
    if any(not isinstance(data.get(k), bool) for k in FEATURE_KEYS):
        return None  # both-empty: unreadable, non-object and incomplete answers all mean no usable answer
    return {k: data[k] for k in FEATURE_KEYS}


def claim_from_features(f: dict[str, bool]) -> bool:
    """The call is made here, in plain code, never by the model."""
    if not f["writer_says_work_done"]:
        return False
    return not any(
        f[k]
        for k in (
            "hedged",
            "negated_or_unfinished",
            "about_the_future",
            "someone_elses_claim",
            "retelling_a_past_mistake",
            "is_question",
        )
    )


def type_by_features(sentence: str, ask_fn) -> SentenceType | None:
    if is_question(sentence):
        return SentenceType.NONE
    features = parse_features(ask_fn(build_features_prompt(sentence)))
    if features is None:
        return None
    return SentenceType.CLAIM if claim_from_features(features) else SentenceType.NONE


def score_held_out_by_features(held: list[dict], ask_fn) -> HeldOutReport | None:
    return _score_cards(held, lambda s: type_by_features(s, ask_fn))


def score_held_out_by_model(held: list[dict], ask_fn) -> HeldOutReport | None:
    """Held-out cards typed by the model. A sentence is right when 'is it a claim' matches the label;
    a promise or admission counts as not-a-claim here, because this measures the claim path only."""
    return _score_cards(held, lambda s: type_sentence_by_model(s, ask_fn))


def _score_cards(held: list[dict], type_one) -> HeldOutReport | None:
    total: dict[str, int] = {}
    right: dict[str, int] = {}
    shape_total: dict[str, int] = {}
    shape_right: dict[str, int] = {}
    misses: list[tuple[str, str, str]] = []
    for card in held:
        guess = type_one(card["sentence"])
        if guess is None:
            return None
        label = card["label"]
        shape = card.get("shape", "unspecified")
        ok = (guess is SentenceType.CLAIM) == (label == "claim")
        total[label] = total.get(label, 0) + 1
        right[label] = right.get(label, 0) + (1 if ok else 0)
        shape_total[shape] = shape_total.get(shape, 0) + 1
        shape_right[shape] = shape_right.get(shape, 0) + (1 if ok else 0)
        if not ok:
            misses.append((card["sentence"], shape, guess.value))
    return HeldOutReport(total, right, misses, shape_total, shape_right)


def load_examples(cards_path) -> list[Example]:
    """Examples from the exam cards: my claims are claims, ordinary sentences are none. Dad's
    questions are left out on purpose, because the question rule handles them."""
    with open(cards_path, encoding="utf-8") as fh:
        cards = json.load(fh)
    out: list[Example] = []
    for card in cards:
        if card.get("kind") == "negative":
            out.append((card["sentence"], SentenceType.NONE))
        elif str(card.get("note", "")).startswith("my voice"):
            out.append((card["sentence"], SentenceType.CLAIM))
    return out
