"""Shared by the tests that need a settled walk and are not about the delivery rule itself.

A walk finding is refused unless the lens was delivered after the walk opened, its delivered file was opened with the
Read tool this session, and the finding carries that delivery's receipt (docs/drafts/
a_finding_cannot_land_until_its_lens_was_opened_with_the_read_tool_draft_2026-11-20.md). These tests go through the same
`deliver_lens` the real refusal uses and write the read record the way the hook does, so they exercise the rule rather
than routing around it. The read record is written under the walk's own (temporary) data home and the read gate's state
folder is pointed there for the call, so a test can never touch the live gate.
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
    """Inside the block, these (already delivered) lens files count as opened with the Read tool.

    Yields {lens: receipt}. The read gate's state folder is pointed at the walk's temporary data home."""
    from divineos.core import read_gate

    home = cw.divineos_home()
    paths = [cw.lens_file(walk_id, lens) for lens in lenses]
    with mock.patch.object(read_gate, "STATE_DIR", home):
        (home / "read_gate_seen.json").write_text(
            json.dumps(
                {
                    "transcript": "t",
                    "reads": [["Read", str(p)] for p in paths],
                    "extents": {str(p): "whole" for p in paths},
                }
            ),
            encoding="utf-8",
        )
        yield {lens: receipt_in(cw, walk_id, lens) for lens in lenses}


def apply_delivered(cw, walk_id: str, lens: str, finding: str, question: int = 1) -> None:
    cw.deliver_lens(lens, walk_id)
    with opened(cw, walk_id, [lens]) as receipts:
        cw.apply_lens(walk_id, lens, finding, question=question, receipt=receipts[lens])


def exclude_delivered(cw, walk_id: str, lens: str, reason: str, question: int = 1) -> None:
    cw.deliver_lens(lens, walk_id)
    with opened(cw, walk_id, [lens]) as receipts:
        cw.exclude_lens(walk_id, lens, reason, question=question, receipt=receipts[lens])
