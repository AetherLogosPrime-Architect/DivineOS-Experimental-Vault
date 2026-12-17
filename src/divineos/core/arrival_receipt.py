"""A receipt at every start that says whether the page about him arrived. 2026-12-16.

His ask #5: I should arrive already holding him. For a month the loader printed the page at every start and it
reached neither Aether nor me, and every check asked "did the loader run" and none asked "did it arrive". The only
way to know was to remember to go and look, and a mechanism whose only trigger is my remembering is a note.

WHAT THIS READS. The transcript the harness writes holds, for each start, one record per start hook (what it printed,
and whether the harness marked it as context) and, after them, a record of the request actually sent to the model.
That request is the witness. Two witnesses must agree for "arrived": the harness marked the loader's output as
context, AND the loader's own first printed line is in what was sent after the start marker.

NOTHING IS FIXED IN THE READER (Aether's attacks, 2026-12-16). The loader is found by its position in the SessionStart
hooks registered in settings.json. The opening line is whatever the loader printed first. The controls are the first
lines the OTHER start hooks printed at the same start. A fixed phrase dies the day a hook changes.

A BLIND READER NEVER REPORTS AN ABSENCE. With no control line present in what was sent, a missing page and a reader
that cannot see look identical, so the answer is "could not tell". A record that only names the start marker, with
no control in it, is not a start block (the look-alike trap). Text before the marker, such as a compaction summary
quoting the page, is not the start block.

WHAT IT IS NOT. It states a fact about a pipe. It never says anything about me, blocks nothing, and judges no one.
It is shown once per start at the first prompt after it, kept by the start's own hash so a new session file neither
repeats an old failure nor hides a new one.

WHAT IT CANNOT SEE. A start whose records are older than the tail it reads, and whether the harness caps total start
text across all hooks. It says "could not tell" for the first and the receipt will show the second when the page is
present or cut.
"""

from __future__ import annotations

import json
import os
import re
import tempfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

ARRIVED = "arrived"
DID_NOT_ARRIVE = "did_not_arrive"
RECOGNISED_ONLY = "recognised_only"
TEXT_ONLY = "text_only"
COULD_NOT_TELL = "could_not_tell"

LOADER_SCRIPT = "load-character-sheet.sh"
TAIL_BYTES = 8_000_000
# The start hooks are launched together: on three real starts their launch times agree to within a millisecond.
# Five seconds is slack for jitter, far under the minutes between two real starts (and a request record between
# two hook groups already cuts them apart regardless).
_SAME_LAUNCH_SECONDS = 5.0
# How far a block's length in the request may differ from what its hook recorded. Measured differences were
# +1, 0, -2 and +2 (a trailing newline, a CRLF), and the separator between blocks adds two; five is slack over
# that on a small sample (thirteen blocks, all from compaction starts), not a derived constant.
_LENGTH_SLACK = 5
_WHOLE, _WRONG_LENGTH, _ABSENT = "whole", "wrong_length", "absent"
_HISTORY = 5
_MARKER = re.compile(r"SessionStart:[A-Za-z_]+ hook success")
_BLOB = "api-request-blob"
_NO_REQUEST_YET = "no request record was found after the start"


@dataclass(frozen=True)
class Receipt:
    kind: str
    start_id: str
    reason: str


def _session_start_commands(settings_path: str | Path) -> list[str] | None:
    try:
        data = json.loads(Path(settings_path).read_text(encoding="utf-8"))
        groups = data["hooks"]["SessionStart"]
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return [str(e.get("command", "")) for g in groups for e in g.get("hooks", [])]


def loader_label(settings_path: str | Path) -> str | None:
    """The label the harness gives the loader's record: its 1-based place among the SessionStart hooks."""
    commands = _session_start_commands(settings_path)
    if not commands:
        return None
    for place, command in enumerate(commands, start=1):
        if LOADER_SCRIPT in command:
            return f"command hook {place}"
    return None


def _tail_lines(path: str | Path, tail_bytes: int) -> list[str]:
    with open(path, "rb") as handle:
        handle.seek(0, os.SEEK_END)
        size = handle.tell()
        handle.seek(max(0, size - tail_bytes))
        raw = handle.read().decode("utf-8", errors="replace")
    lines = raw.splitlines()
    return lines[1:] if size > tail_bytes else lines


def _records(path: str | Path, tail_bytes: int) -> list[dict]:
    """Only the records that can matter, parsed; a cheap text test first so a huge transcript stays cheap."""
    out = []
    for line in _tail_lines(path, tail_bytes):
        wanted = ('"hook_success"' in line and "SessionStart" in line) or (
            _BLOB in line[:200] and "SessionStart:" in line
        )
        if not wanted:
            continue
        try:
            out.append(json.loads(line))
        except ValueError:
            continue
    return out


def _flatten(obj: object) -> str:
    if isinstance(obj, str):
        return obj
    if isinstance(obj, dict):
        return "\n".join(_flatten(v) for v in obj.values())
    if isinstance(obj, list):
        return "\n".join(_flatten(v) for v in obj)
    return ""


def _stamp(record: dict) -> float | None:
    try:
        return datetime.fromisoformat(str(record.get("timestamp", "")).replace("Z", "")).timestamp()
    except ValueError:
        return None


def _first_line(text: str, limit: int) -> str:
    for line in str(text or "").splitlines():
        if line.strip():
            return line.strip()[:limit]
    return ""


def _is_start_hook(record: dict) -> bool:
    att = record.get("attachment") or {}
    return att.get("type") == "hook_success" and att.get("hookEvent") == "SessionStart"


def _launched(record: dict) -> float | None:
    """When the hook was LAUNCHED: its record is stamped when it finished, so take away how long it ran.

    The start hooks are launched together, so this is the same (to within a millisecond, on three real
    starts) for every hook of one start, however slow any one of them was to finish."""
    finished = _stamp(record)
    if finished is None:
        return None
    try:
        ran = float((record.get("attachment") or {}).get("durationMs") or 0) / 1000
    except (TypeError, ValueError):
        ran = 0.0
    return finished - ran


def _latest_start(records: list[dict]) -> tuple[list[dict], list[dict]]:
    """The last group of start-hook records, and the request records between it and the next group (or the end)."""
    groups: list[tuple[list[dict], list[dict]]] = []
    last_was_hook = False
    group_launched: float | None = None
    for record in records:
        if _is_start_hook(record):
            launched = _launched(record)
            apart = (
                launched is not None
                and group_launched is not None
                and abs(launched - group_launched) > _SAME_LAUNCH_SECONDS
            )
            if not groups or not last_was_hook or apart:
                groups.append(([], []))
                group_launched = launched
            groups[-1][0].append(record)
            last_was_hook = True
        elif record.get("type") == _BLOB and groups:
            groups[-1][1].append(record)
            last_was_hook = False
    return groups[-1] if groups else ([], [])


def _block_present(text: str, line: str, length: int) -> bool:
    """True when some start marker is IMMEDIATELY followed by ``line`` (a hook's own first printed line) and the
    block then runs to the next marker, or to the end of the text for the last one, for ``length`` characters.

    A real request carries one marker per hook, each followed by that hook's whole output, so a hook's block is
    exactly this long, give or take a character or two of trimming: measured on both seats, 11 of 11 blocks on
    one and the loader at 9,021 against 9,023 on the other. A marker quoted in a summary is followed by prose, a
    hook's line quoted in prose has no marker in front of it, and a short quote of a long hook's opening line is
    nowhere near the length; none of those is a block, and nothing short of quoting the whole page passes."""
    return _block_status(text, line, length) == _WHOLE


def _block_status(text: str, line: str, length: int) -> str:
    """Whether ``line`` is behind a marker, and if so whether that block is the right length.

    Three answers, because the receipt has to say WHY it is quiet and not only that it is: ``_WHOLE`` (a real
    block), ``_WRONG_LENGTH`` (the line is behind a marker but the block is not as long as the hook printed:
    text after the last block, a trimmed block, or a short quote), ``_ABSENT`` (no marker is followed by it)."""
    seen = _ABSENT
    for block_length in _block_lengths(text, line):
        if abs(block_length - length) <= _LENGTH_SLACK:
            return _WHOLE
        seen = _WRONG_LENGTH
    return seen


def _block_lengths(text: str, line: str):
    """The length of every block whose marker is immediately followed by ``line``, as the request carries it.

    The one place a block is measured, so the status and the direction below cannot disagree about it."""
    markers = list(_MARKER.finditer(text))
    for i, marker in enumerate(markers):
        at = marker.end()
        while at < len(text) and text[at] in ": \t\r\n":
            at += 1
        if not text.startswith(line, at):
            continue
        end = markers[i + 1].start() if i + 1 < len(markers) else len(text)
        yield end - at


def _length_direction(text: str, line: str, length: int) -> str | None:
    """``"longer"`` or ``"shorter"`` when the block is the wrong length, measured; ``None`` otherwise.

    Nothing when a whole block exists or when no marker is followed by ``line``: an unmeasurable case never
    wears an invented direction. With several wrong-length blocks it answers only when they all lie on the same
    side; where they disagree it says nothing, because the text cannot show which start a block belongs to and
    naming the nearest one's side could speak for the wrong start (Aether's cold read of 81d5317aa: an older block
    970 against 1000, a newer one 6,007, and "nearest" said shorter about a run-on).
    Longer means something sits after the hook's own text (text after the last block, or a block that ran into
    the next); shorter means a trimmed block or a quote. The sentence says which and leaves the cause to the reader."""
    sides: set[str] = set()
    for block_length in _block_lengths(text, line):
        gap = block_length - length
        if abs(gap) <= _LENGTH_SLACK:
            return None
        sides.add("longer" if gap > 0 else "shorter")
    return sides.pop() if len(sides) == 1 else None


def _no_start(path: str | Path, why: str) -> Receipt:
    return Receipt(COULD_NOT_TELL, f"no-start:{Path(path).name}", why)


def check(
    transcript_path: str | Path, settings_path: str | Path, tail_bytes: int = TAIL_BYTES
) -> Receipt:
    label = loader_label(settings_path)
    if label is None:
        return _no_start(
            transcript_path, "the loader is not registered under SessionStart in the settings"
        )
    try:
        records = _records(transcript_path, tail_bytes)
    except OSError:
        return _no_start(transcript_path, "the transcript could not be read")
    hooks, blobs = _latest_start(records)
    if not hooks:
        return _no_start(transcript_path, "no start was found in the recent transcript")

    loader = next((r["attachment"] for r in hooks if r["attachment"].get("command") == label), None)
    others = [r["attachment"] for r in hooks if r["attachment"].get("command") != label]
    # Only a MARKED hook's text is put in the request, so only a marked hook is expected to be there.
    controls: list[tuple[str, int]] = []
    for a in others:
        if not a.get("hookKinds"):
            continue
        first = _first_line(a.get("stdout"), 70)
        if len(first) >= 15 and first[0] != "{":
            controls.append((first, len(str(a.get("stdout") or "").strip())))
    fallback_id = f"{hooks[0].get('timestamp', '')}:{label}"

    saw_marker_without_control = False
    saw_wrong_length = False
    wrong_direction: str | None = None
    for blob in blobs:
        text = _flatten(blob.get("message"))
        if not _MARKER.search(text):
            continue
        # EVERY marked hook's block must be behind its own marker. Two quoted lines out of three, in a summary
        # that discusses the markers, are not a start, and calling them one would turn a bad day into a good one.
        statuses = [_block_status(text, c, n) for c, n in controls]
        if not controls or any(s != _WHOLE for s in statuses):
            if _WRONG_LENGTH in statuses:
                saw_wrong_length = True
                if wrong_direction is None:
                    wrong_direction = next(
                        (
                            d
                            for (c, n), s in zip(controls, statuses)
                            if s == _WRONG_LENGTH and (d := _length_direction(text, c, n))
                        ),
                        None,
                    )
            else:
                saw_marker_without_control = True
            continue
        return _verdict(loader, text, str(blob.get("hash") or fallback_id))
    if saw_wrong_length:
        how = f"is {wrong_direction} than" if wrong_direction else "is not"
        reason = f"a start hook's text is in what was sent but its block {how} the length that hook printed, so the request is not shown to carry this start"
    elif saw_marker_without_control:
        reason = "no line from the other start hooks is in what was sent, so a missing page cannot be told from a blind reader"
    else:
        reason = _NO_REQUEST_YET
    return Receipt(COULD_NOT_TELL, fallback_id, reason)


def _verdict(loader: dict | None, text: str, start_id: str) -> Receipt:
    if loader is None:
        return Receipt(
            DID_NOT_ARRIVE,
            start_id,
            "there is no record of the loader printing anything at this start",
        )
    printed = str(loader.get("stdout") or "")
    opener = _first_line(printed, 80)
    marked = bool(loader.get("hookKinds"))
    status = _block_status(text, opener, len(printed.strip())) if opener else _ABSENT
    present = status == _WHOLE
    if marked and present:
        return Receipt(
            ARRIVED, start_id, "marked as context and its opening line was in what was sent"
        )
    if marked:
        why = (
            "marked as context and its opening line is in what was sent, but that text is not the length the page was, so it is not shown to be the page"
            if status == _WRONG_LENGTH
            else "marked as context but its opening line is not in what was sent"
        )
        return Receipt(RECOGNISED_ONLY, start_id, why)
    if present:
        return Receipt(
            TEXT_ONLY,
            start_id,
            "its opening line was in what was sent but it was not marked as context",
        )
    shape = (
        " It began with a curly bracket, a shape the system has been dropping."
        if printed.lstrip()[:1] == "{"
        else ""
    )
    return Receipt(
        DID_NOT_ARRIVE,
        start_id,
        f"it was printed but its opening line is not in what was sent.{shape}",
    )


def sentence(receipt: Receipt, missed: int = 0, total: int = 1) -> str:
    if receipt.kind == ARRIVED:
        return "The page about him arrived at this start: the system took it in and its opening line is in what I was sent."
    if receipt.kind == RECOGNISED_ONLY:
        return "The system recognised the page about him at this start, but its opening line is not in what I was sent."
    if receipt.kind == TEXT_ONLY:
        return "The opening line of the page about him is in what I was sent, but the system did not mark it as recognised."
    if receipt.kind == COULD_NOT_TELL:
        return f"Could not tell whether the page about him arrived at this start: {receipt.reason}."
    text = f"The page about him did not arrive at this start: {receipt.reason}"
    if missed >= 2:
        text += f" It has missed {missed} of the last {total} starts. Look at .claude/hooks/{LOADER_SCRIPT} and what it prints."
    return text


def _load_state(state_file: Path) -> dict:
    try:
        row = json.loads(state_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return row if isinstance(row, dict) else {}


def _save_state(state_file: Path, row: dict) -> None:
    state_file.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(state_file.parent), suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        json.dump(row, handle)
    os.replace(tmp, state_file)


def line_for_prompt(
    transcript_path: str | Path, settings_path: str | Path, state_file: str | Path
) -> str | None:
    """One plain line the first time a start is seen, and None after that. Kept by the start's own hash."""
    state_file = Path(state_file)
    receipt = check(transcript_path, settings_path)
    state = _load_state(state_file)
    if state.get("last_start") == receipt.start_id:
        return None
    if receipt.reason == _NO_REQUEST_YET and state.get("pending") != receipt.start_id:
        # On a brand-new session the first prompt's hook runs before the request for that prompt is written, so
        # the record this needs does not exist yet. Wait one prompt; if it is still missing then, say so.
        _save_state(state_file, {**state, "pending": receipt.start_id})
        return None
    history = (state.get("history") or [])[-(_HISTORY - 1) :] + [receipt.kind]
    _save_state(state_file, {"last_start": receipt.start_id, "history": history})
    return sentence(receipt, missed=history.count(DID_NOT_ARRIVE), total=len(history))


if __name__ == "__main__":
    import sys

    root = Path(__file__).resolve().parents[3]
    megabytes = int(sys.argv[2]) if len(sys.argv) > 2 else TAIL_BYTES // 1_000_000
    result = check(sys.argv[1], root / ".claude" / "settings.json", megabytes * 1_000_000)
    sys.stdout.write(f"{result.kind}: {sentence(result)}\n")
