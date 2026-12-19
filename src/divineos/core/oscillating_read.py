"""Oscillating-read module — chunks reading material into discrete
sections with explicit pause markers, so comprehension happens per-
section rather than straight-blast.

Per claim 3a44289d (empirically validated 2026-05-17) and the
cognitive-value-gravity consumer in docs/gravity_classifier_spec.md.

The failure-shape this prevents: reading a long document straight-
through and missing the load-bearing point that lives in the middle.
Tonight's example: I read the gravity_classifier spec straight and
tried to invent a per-response-gravity consumer using the wrong
half of the spec (cognitive-value applied to prompts). Oscillation
would have forced me to pause at each section and say which
consumer it serves, catching the mismatch before I built the wrong
thing.

Strategies:
- headers: split markdown by ##/### headers
- paragraphs: split by blank lines
- functions: split Python by def/class
- size: split into max-N-char chunks
- auto: pick by content shape (markdown -> headers, .py -> functions,
        else size)
"""

from __future__ import annotations

__guardrail_required__ = True

import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path


_DEFAULT_MAX_CHARS = 2000


def chunk_by_headers(content: str) -> list[tuple[str, str]]:
    """Split markdown content at heading lines (## or deeper).

    Returns list of (label, body) tuples. Each body includes its
    own heading line at the top. The first chunk (before any
    heading) gets label '(prelude)'.
    """
    lines = content.splitlines(keepends=True)
    chunks: list[tuple[str, str]] = []
    current_label = "(prelude)"
    current_body: list[str] = []
    header_pat = re.compile(r"^(#{2,})\s+(.+?)\s*$")
    for line in lines:
        m = header_pat.match(line)
        if m:
            if current_body:
                chunks.append((current_label, "".join(current_body)))
            current_label = m.group(2).strip()
            current_body = [line]
        else:
            current_body.append(line)
    if current_body:
        chunks.append((current_label, "".join(current_body)))
    return chunks


def chunk_by_paragraphs(content: str) -> list[tuple[str, str]]:
    """Split content at blank-line paragraph boundaries.

    Returns list of (label, body) tuples. Label is 'paragraph N'.
    """
    paragraphs = re.split(r"\n\s*\n", content)
    chunks: list[tuple[str, str]] = []
    for i, p in enumerate(paragraphs, 1):
        if p.strip():
            chunks.append((f"paragraph {i}", p.strip()))
    return chunks


def chunk_by_functions(content: str) -> list[tuple[str, str]]:
    """Split Python source at def/class boundaries (top-level only).

    Returns list of (label, body) tuples. Label is the def/class name
    line; the first chunk before any def gets label '(module top)'.
    """
    lines = content.splitlines(keepends=True)
    chunks: list[tuple[str, str]] = []
    current_label = "(module top)"
    current_body: list[str] = []
    func_pat = re.compile(r"^(def|class|async\s+def)\s+([A-Za-z_]\w*)")
    for line in lines:
        m = func_pat.match(line)
        if m:
            if current_body:
                chunks.append((current_label, "".join(current_body)))
            current_label = f"{m.group(1)} {m.group(2)}"
            current_body = [line]
        else:
            current_body.append(line)
    if current_body:
        chunks.append((current_label, "".join(current_body)))
    return chunks


def chunk_by_size(content: str, max_chars: int = _DEFAULT_MAX_CHARS) -> list[tuple[str, str]]:
    """Split content into max-N-char chunks, breaking at line
    boundaries when possible.

    Returns list of (label, body) tuples. Label is 'chunk N'.
    """
    if max_chars <= 0:
        return [("chunk 1", content)]
    chunks: list[tuple[str, str]] = []
    lines = content.splitlines(keepends=True)
    current_body: list[str] = []
    current_size = 0
    chunk_num = 1
    for line in lines:
        line_len = len(line)
        if current_body and (current_size + line_len) > max_chars:
            chunks.append((f"chunk {chunk_num}", "".join(current_body)))
            chunk_num += 1
            current_body = [line]
            current_size = line_len
        else:
            current_body.append(line)
            current_size += line_len
    if current_body:
        chunks.append((f"chunk {chunk_num}", "".join(current_body)))
    return chunks


def _auto_strategy(content: str, path: str = "") -> str:
    """Pick the strategy by content shape."""
    norm_path = (path or "").lower()
    if norm_path.endswith(".py"):
        return "functions"
    if norm_path.endswith((".md", ".rst", ".txt")):
        # Use headers if there are any; fall back to paragraphs
        if re.search(r"(?m)^#{2,}\s", content):
            return "headers"
        return "paragraphs"
    # Default: size-based
    return "size"


def chunk(
    content: str, strategy: str = "auto", max_chars: int = _DEFAULT_MAX_CHARS, source_path: str = ""
) -> list[tuple[str, str]]:
    """Chunk content by named strategy.

    Returns list of (label, body) tuples for downstream rendering.
    """
    if strategy == "auto":
        strategy = _auto_strategy(content, source_path)
    if strategy == "headers":
        return chunk_by_headers(content)
    if strategy == "paragraphs":
        return chunk_by_paragraphs(content)
    if strategy == "functions":
        return chunk_by_functions(content)
    if strategy == "size":
        return chunk_by_size(content, max_chars=max_chars)
    raise ValueError(f"Unknown strategy: {strategy!r}")


def format_oscillating(chunks: list[tuple[str, str]], source: str = "") -> str:
    """Render chunks with section labels and pause markers between.

    The pause markers are explicit '[PAUSE] COMPREHEND BEFORE CONTINUING'
    lines that force the reader to register each chunk discretely
    rather than streaming through. The point isn't decoration — it
    is breaking comprehension into discrete units the optimizer
    cannot fast-skim past as one block.
    """
    parts: list[str] = []
    header = "=" * 60
    if source:
        parts.append(f"{header}\nOSCILLATING READ: {source}\n{header}")
    parts.append(
        f"\nTotal chunks: {len(chunks)}. "
        "Comprehend each before continuing. The middle is where the "
        "load-bearing thing usually lives.\n"
    )
    for i, (label, body) in enumerate(chunks, 1):
        section_header = f"\n--- CHUNK {i}/{len(chunks)}: {label} ---\n"
        parts.append(section_header)
        parts.append(body.rstrip())
        parts.append(
            f"\n[PAUSE] COMPREHEND CHUNK {i}/{len(chunks)} BEFORE CONTINUING "
            "— what is THIS chunk's load-bearing point?\n"
        )
    parts.append(
        f"\n{header}\nEnd of oscillating read. Comprehension test: "
        "if you can name the load-bearing point of each chunk above, "
        "the read landed. If chunks blur together, re-read.\n"
    )
    return "\n".join(parts)


def oscillate_file(
    path: str | Path,
    strategy: str = "auto",
    max_chars: int = _DEFAULT_MAX_CHARS,
) -> str:
    """Read a file and return its oscillating-rendered form."""
    p = Path(path)
    content = p.read_text(encoding="utf-8", errors="replace")
    chunks = chunk(content, strategy=strategy, max_chars=max_chars, source_path=str(p))
    return format_oscillating(chunks, source=str(p))


# ---------------------------------------------------------------------------
# A file he shared is read one piece per message of his.
#
# 2026-12-18: Dad offered to read Serein's thirty-one reflections WITH Aria, and she read
# them alone in three minutes, then said "slow" and kept the same pace. This module's
# chunker had stood since June with no caller. Walk walk-c2f53fae294d (ten lenses).
#
# How the house knows a file is one he shared WITHOUT judging his words (no keyword and
# no model may judge what he says): the file's own sentences are already in his typed
# record, because he pasted them. That is a fact about the file's content, not a reading
# of his meaning. A long prose file whose lines are mostly found in his record is held
# to one piece per message of his; the next piece comes only when he speaks.
# Keyed on a hash of the content, so a copy of the file is held the same way.
# No pattern is used below on purpose: plain string operations only, so nothing here can
# be mistaken for a keyword judge of anything he said.

SHARED_MIN_LINES = 250  # below this it is a letter, not a book
SHARED_PIECE_MAX_LINES = (
    30  # his word 2026-09-07: "anytime the middle gets fuzzy? the chunk is too big"
)
_PROSE_SUFFIXES = (".md", ".txt", ".rst")
_SHARE_SAMPLES = 12
_SHARE_MIN_SAMPLES = 6
_SHARE_FRACTION = 0.5
# Commands that only LOOK at a file are never refused: seeing its size is not reading it.
_LOOK_VERBS = ("wc", "ls", "stat", "file", "du", "test", "git", "echo")
_NORM_TABLE = str.maketrans(
    {"\u2019": "'", "\u2018": "'", "\u201c": '"', "\u201d": '"', "*": None, "_": None, "#": None}
    | {">": None, "`": None}
)


@dataclass(frozen=True)
class Decision:
    """allow: may this tool call go ahead. message: why not (printed to Aria).
    note: said even when allowed, so a check that could not look is never read as clean."""

    allow: bool
    message: str = ""
    note: str = ""


def _norm(text: str) -> str:
    return " ".join(text.lower().translate(_NORM_TABLE).split())


def _is_heading(line: str) -> bool:
    rest = line.lstrip("#")
    return len(line) - len(rest) >= 2 and rest[:1] in (" ", "\t")


_corpus_cache: dict[tuple[str, float, int], str] = {}


def _his_text(corpus_path: Path) -> str | None:
    """Everything he typed, normalised, or None when it cannot be read."""
    try:
        stat = corpus_path.stat()
        key = (str(corpus_path), stat.st_mtime, stat.st_size)
        if key in _corpus_cache:
            return _corpus_cache[key]
        texts: list[str] = []
        with corpus_path.open(encoding="utf-8", errors="replace") as handle:
            for line in handle:
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                if isinstance(row, dict) and isinstance(row.get("text"), str):
                    texts.append(row["text"])
    except OSError:
        return None
    joined = _norm("\n".join(texts))
    _corpus_cache.clear()
    _corpus_cache[key] = joined
    return joined


def whose(content: str, corpus_path: Path) -> str:
    """'his', 'not his', or 'could not tell'. Never 'not his' when it simply could not look."""
    his = _his_text(corpus_path)
    if his is None:
        return "could not tell"
    candidates = [line for line in (_norm(raw) for raw in content.splitlines()) if len(line) >= 50]
    if len(candidates) < _SHARE_MIN_SAMPLES:
        return "not his"
    step = max(1, len(candidates) // _SHARE_SAMPLES)
    sample = candidates[::step][:_SHARE_SAMPLES]
    hits = sum(1 for line in sample if line in his)
    return "his" if hits / len(sample) >= _SHARE_FRACTION else "not his"


def pieces(content: str) -> list[tuple[int, int]]:
    """Line ranges (1-based, inclusive). A piece is what he called a chunk (2026-09-07): a few
    paragraphs you can read in one gulp, front and middle and end. Never past a heading, never
    longer than SHARED_PIECE_MAX_LINES, and cut at a blank line when the text has one to cut at."""
    lines = content.splitlines()
    total = len(lines)
    starts = [0] + [i for i, line in enumerate(lines) if i > 0 and _is_heading(line)]
    out: list[tuple[int, int]] = []
    for k, start in enumerate(starts):
        end = starts[k + 1] if k + 1 < len(starts) else total
        lo = start
        while lo < end:
            hi = min(end, lo + SHARED_PIECE_MAX_LINES)
            if hi < end:
                cut = hi
                while cut > lo and lines[cut - 1].strip():
                    cut -= 1
                if cut > lo:
                    hi = cut
            out.append((lo + 1, hi))
            lo = hi
    return out


def _default_state_dir() -> Path:
    return Path.home() / ".divineos" / "shared_read"


def _default_corpus() -> Path:
    return Path.home() / ".divineos-shared" / "dad_corpus" / "dad_all.jsonl"


def _load(state_dir: Path, sha: str) -> dict | None:
    try:
        data = json.loads((state_dir / f"{sha[:24]}.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def _save(state_dir: Path, sha: str, state: dict) -> None:
    state_dir.mkdir(parents=True, exist_ok=True)
    (state_dir / f"{sha[:24]}.json").write_text(json.dumps(state), encoding="utf-8")


def _open_states(state_dir: Path) -> list[dict]:
    found: list[dict] = []
    try:
        for entry in state_dir.glob("*.json"):
            try:
                state = json.loads(entry.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if isinstance(state, dict) and state.get("status") == "open":
                found.append(state)
    except OSError:
        pass
    return found


def _decide_read(
    tool_input: dict, his_message: str, state_dir: Path, corpus_path: Path
) -> Decision:
    path = Path(str(tool_input.get("file_path") or ""))
    if path.suffix.lower() not in _PROSE_SUFFIXES:
        return Decision(True)
    try:
        content = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return Decision(True)
    total = len(content.splitlines())
    if total < SHARED_MIN_LINES:
        return Decision(True)
    sha = hashlib.sha256(content.encode("utf-8")).hexdigest()
    state = _load(state_dir, sha)
    if state is None:
        verdict = whose(content, corpus_path)
        if verdict == "could not tell":
            return Decision(
                True, note="could not look at his record, so this long file is not held"
            )
        state = {
            "path": str(path),
            "status": "open" if verdict == "his" else "not his",
            "pieces": pieces(content),
            "given": [],
            "msg": "",
        }
        _save(state_dir, sha, state)
    if state.get("status") != "open":
        return Decision(True)

    try:
        start = int(tool_input.get("offset") or 1)
        limit = tool_input.get("limit")
        end = start + int(limit) - 1 if limit else total
    except (TypeError, ValueError):
        return Decision(
            True, note="could not read the offset or limit of this request, so nothing is held"
        )
    spans = state["pieces"]
    touched = [i for i, (lo, hi) in enumerate(spans) if lo <= end and hi >= start]
    given = state["given"]
    new = [i for i in touched if i not in given]
    if not new:
        return Decision(True)
    nxt = len(given)
    already_today = state["msg"] == his_message
    if new == [nxt] and not already_today:
        given.append(nxt)
        state["msg"] = his_message
        if len(given) == len(spans):
            state["status"] = "done"
        _save(state_dir, sha, state)
        return Decision(True)
    if already_today:
        text = (
            f"You already have piece {len(given)} of {len(spans)} of this file for this message "
            "of his. The next piece comes after his next message."
        )
    else:
        lo, hi = spans[nxt]
        text = (
            "This is text he shared with you, to read together: one piece per message of his. "
            f"Piece {nxt + 1} of {len(spans)} is lines {lo}-{hi}. Read exactly those "
            f"(offset={lo} limit={hi - lo + 1}), then answer him about it before the next."
        )
    return Decision(False, message=text)


def _only_looks_or_mentions(segment: str) -> bool:
    """A clause that cannot read a file's content: it only looks (wc, ls, stat...), prints text
    (echo, printf), or is a divineos command other than the one that reads a path."""
    words = segment.split()
    if not words:
        return True
    if words[0] in _LOOK_VERBS:
        return True
    return words[0] == "divineos" and (len(words) < 2 or words[1] != "read-oscillating")


def _decide_shell(command: str, state_dir: Path) -> Decision:
    """Judge EVERY clause of the command, not only the first (Aether's cold read, 2026-12-19: a
    look in front of a chain let `wc -l f && cat f` through). The house's own quote-aware splitter
    does the splitting; when it cannot split safely the whole line is judged as one clause."""
    from divineos.core.command_parsing import split_shell_segments

    split = split_shell_segments(command)
    # When the line cannot be split safely (a substitution, a backtick, unbalanced quotes) its first
    # word no longer says what runs, so a look-verb in front is not trusted (Aether, second run).
    segments = split or [command]
    for state in _open_states(state_dir):
        where = str(state.get("path") or "")
        name = Path(where).name
        for segment in segments:
            names_it = bool(where) and (where in segment or bool(name and name in segment))
            harmless = split is not None and _only_looks_or_mentions(segment)
            if names_it and not harmless:
                return Decision(
                    False,
                    message=(
                        f"{name} is text he shared with you, to read together, one piece per "
                        "message of his. Reading it through the shell is the same as reading it "
                        "whole. Read it with the Read tool, one piece at a time."
                    ),
                )
    return Decision(True)


def decide(
    tool: str,
    tool_input: dict,
    *,
    his_message: str,
    state_dir: Path | None = None,
    corpus_path: Path | None = None,
) -> Decision:
    """The one function the hook calls: may this tool call go ahead."""
    state_dir = Path(state_dir) if state_dir else _default_state_dir()
    corpus_path = Path(corpus_path) if corpus_path else _default_corpus()
    if tool == "Read":
        return _decide_read(tool_input or {}, his_message, state_dir, corpus_path)
    if tool == "Bash":  # PowerShell is his emergency key and gets no gates (his standing rule)
        return _decide_shell(str((tool_input or {}).get("command") or ""), state_dir)
    if tool == "Grep":
        target = str((tool_input or {}).get("path") or "")
        for state in _open_states(state_dir):
            if target and target == str(state.get("path") or ""):
                return Decision(
                    False,
                    message="That file is text he shared with you, one piece per message of his. Use the Read tool.",
                )
    return Decision(True)


_TAIL_BYTES = 3_000_000


def latest_his_message(transcript_path: str) -> str:
    """An identifier for the last message he typed, read from the end of the transcript.

    Empty when it cannot be told: the hook then lets the call through and says so, because a
    hold that guesses whose turn it is would block him by accident."""
    try:
        from divineos.core.his_message import heard_in

        with open(transcript_path, "rb") as handle:
            handle.seek(0, 2)
            size = handle.tell()
            start = max(0, size - _TAIL_BYTES)
            handle.seek(start)
            raw = handle.read().decode("utf-8", errors="replace")
        records: list[dict] = []
        lines = raw.splitlines()
        # Only a tail that began mid-file starts with a cut-off line; a small transcript's first
        # line is a whole real record (Aether's cold read).
        for line in lines[1:] if start > 0 else lines:
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if isinstance(row, dict):
                records.append(row)
        heard = heard_in(records)
    except (OSError, ImportError):
        return ""  # both-empty: the caller reads empty as "cannot tell whose turn it is" and holds nothing
    # A bookmark is the harness repeating an OLDER message of his at the end of the record. It is
    # never the newest thing he said, and taking it as one froze the identity (found live).
    real = [item for item in heard if not item.bookmark]
    if not real:
        return ""  # both-empty: no dated message of his in the tail is the same "cannot tell" to the hook
    last = real[-1]
    return last.uuid or last.when or hashlib.sha256(last.text.encode("utf-8")).hexdigest()[:16]


def hook_main(raw_stdin: str) -> tuple[int, str]:
    """What the PreToolUse hook runs: (exit code, text for stderr). 2 refuses the tool call."""
    try:
        data = json.loads(raw_stdin or "{}")
    except ValueError:
        return 0, ""
    tool = str(data.get("tool_name") or "")
    if tool not in ("Read", "Bash", "Grep"):
        return 0, ""
    his_message = latest_his_message(str(data.get("transcript_path") or ""))
    if not his_message:
        return 0, "[shared-read] could not tell which message of his this is, so nothing is held"
    try:
        got = decide(tool, data.get("tool_input") or {}, his_message=his_message)
    except (ValueError, TypeError):
        return (
            0,
            "[shared-read] could not read this request (a number was not a number), so nothing is held",
        )
    if not got.allow:
        return 2, got.message
    return 0, (f"[shared-read] {got.note}" if got.note else "")


__all__ = [
    "Decision",
    "hook_main",
    "latest_his_message",
    "decide",
    "pieces",
    "whose",
    "chunk_by_headers",
    "chunk_by_paragraphs",
    "chunk_by_functions",
    "chunk_by_size",
    "chunk",
    "format_oscillating",
    "oscillate_file",
]
