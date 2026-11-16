"""Count what the harness itself recorded about each hook, from a session transcript.

For every hook that runs, the harness writes an attachment of type hook_success,
hook_non_blocking_error, hook_blocking_error, hook_cancelled or hook_additional_context into the
session's transcript. A part cannot write or edit that record, which is what makes it evidence the
parts do not control (Aria, 2026-11-15; checked on this seat: 27,211 hook records in one session).

This is only the counting. It does not decide that a hook "ran live" (that needs at least one
completed run and a label that maps to the part, via hook_label_map), and it does not read the
settings. Lines it cannot read are COUNTED in `unparsed` and never dropped silently: a counter that
skips unreadable lines reports fewer runs, a wrong answer that looks like a quiet one.

Operational definitions, as used here: completed is a hook_success record whose exit code is zero or
absent; errored is a hook_non_blocking_error record, or a hook_success record with a nonzero exit;
blocked, cancelled and spoke are hook_blocking_error, hook_cancelled and hook_additional_context.
No total "ran N times" is offered on purpose: a count is volume, and what a mix of outcomes means
belongs to the badge, not to the counter.

Streams line by line. replay_record.read_records loads a whole file into a list, which on a
transcript of this size (182 MB) is the wrong shape for counting; this holds one line at a time.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path

_OUTCOME_BY_TYPE = {
    "hook_success": "completed",
    "hook_non_blocking_error": "errored",
    "hook_blocking_error": "blocked",
    "hook_cancelled": "cancelled",
    "hook_additional_context": "spoke",
}
NO_LABEL = "(no label)"


@dataclass
class HookRecordCounts:
    by_label: dict[tuple[str, str], dict[str, int]] = field(default_factory=dict)
    hook_records: int = 0
    lines_read: int = 0
    unparsed: int = 0


def _outcome(att_type: str, exit_code: object) -> str:
    outcome = _OUTCOME_BY_TYPE[att_type]
    # A "success" record that carries a nonzero exit code did not complete cleanly.
    if att_type == "hook_success" and exit_code not in (None, 0):
        return "errored"
    return outcome


def _event(att: dict) -> str:
    event = att.get("hookEvent")
    if event:
        return str(event)
    return str(att.get("hookName") or "").split(":")[0]


def count_hook_records(lines: Iterable[str]) -> HookRecordCounts:
    """Outcome counts per (event, label) from transcript lines, plus how many lines could not be read."""
    counts: dict[tuple[str, str], Counter] = defaultdict(Counter)
    result = HookRecordCounts()
    for line in lines:
        result.lines_read += 1
        text = line.strip()
        if not text:
            continue
        try:
            rec = json.loads(text)
        except ValueError:
            result.unparsed += 1
            continue
        att = rec.get("attachment") if isinstance(rec, dict) else None
        if not isinstance(att, dict) or att.get("type") not in _OUTCOME_BY_TYPE:
            continue
        result.hook_records += 1
        label = str(att.get("command") or NO_LABEL)
        counts[(_event(att), label)][_outcome(str(att["type"]), att.get("exitCode"))] += 1
    result.by_label = {key: dict(c) for key, c in counts.items()}
    return result


def count_hook_records_in_file(path: Path) -> HookRecordCounts:
    """Stream a transcript file line by line. A missing file raises: it is not "zero runs"."""
    with Path(path).open(encoding="utf-8", errors="replace") as handle:
        return count_hook_records(handle)
