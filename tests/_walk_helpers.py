"""Shared by the tests that need a settled walk and are not about the delivery rule itself.

A walk finding is refused unless the lens was delivered after the walk opened, THIS SESSION'S TRANSCRIPT shows its delivered
file opened whole with the Read tool (the result carrying the receipt), and the finding carries that receipt (docs/drafts/
a_walk_finding_reads_the_transcript_not_a_cache_draft_2026-11-20.md). These tests go through the same `deliver_lens` the
real refusal uses and write a real harness-shaped transcript, so they exercise the rule rather than routing around it. The
transcript lives under the walk's own (temporary) data home and only the walk's path resolver is pointed at it.
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from contextlib import contextmanager
from unittest import mock


def receipt_in(cw, walk_id: str, lens: str) -> str:
    """The receipt on the last line of this lens's delivered file."""
    for line in cw.lens_file(walk_id, lens).read_text(encoding="utf-8").splitlines():
        if line.strip().startswith(f"RECEIPT for {lens}:"):
            return line.split(":", 1)[1].strip()
    raise AssertionError(f"no receipt line for {lens}")


@contextmanager
def opened(cw, walk_id: str, lenses: list[str]) -> Iterator[dict[str, str]]:
    """Inside the block, these (already delivered) lens files count as opened whole with the Read tool.

    Yields {lens: receipt}."""
    home = cw.divineos_home()
    lines = []
    for i, lens in enumerate(lenses):
        path = cw.lens_file(walk_id, lens)
        tid = f"toolu_{i:04d}"
        text = "\n".join(
            f"{n}\t{ln}" for n, ln in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
        )
        use = {"type": "tool_use", "id": tid, "name": "Read", "input": {"file_path": str(path)}}
        result = {"type": "tool_result", "tool_use_id": tid, "content": text}
        lines.append(json.dumps({"type": "assistant", "message": {"content": [use]}}))
        lines.append(json.dumps({"type": "user", "message": {"content": [result]}}))
    transcript = home / "helper_session.jsonl"
    transcript.write_text("\n".join(lines) + "\n", encoding="utf-8")
    with mock.patch.object(cw, "_transcript_path", return_value=transcript):
        yield {lens: receipt_in(cw, walk_id, lens) for lens in lenses}


def apply_delivered(cw, walk_id: str, lens: str, finding: str, question: int = 1) -> None:
    cw.deliver_lens(lens, walk_id)
    with opened(cw, walk_id, [lens]) as receipts:
        cw.apply_lens(walk_id, lens, finding, question=question, receipt=receipts[lens])


def exclude_delivered(cw, walk_id: str, lens: str, reason: str, question: int = 1) -> None:
    cw.deliver_lens(lens, walk_id)
    with opened(cw, walk_id, [lens]) as receipts:
        cw.exclude_lens(walk_id, lens, reason, question=question, receipt=receipts[lens])
