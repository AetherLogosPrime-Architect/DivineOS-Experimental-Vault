"""The correction shelf holds his words, not the gate's own diagnostics.

2026-11-19: measured on the real store, 212 of 895 correction rows (24 percent) were a gate talking to
itself, "[correction-shape-v2 stop-gate] USE clause matched...", filed as if he had said them (one
line 98 times). The house already has the test for it, correction_marker.is_machine_origin_prompt.
The shelf now asks it. The history stays in the file; only the reader skips the rows. Control: a real
correction in the same file still loads, including one that merely mentions a bracketed gate name.
"""

from __future__ import annotations

import numpy as np

from divineos.core import memory_linkage_retriever as r

GATE_LINE = (
    "[correction-shape-v2 stop-gate] USE clause matched (1 hits); the deciding clause had 0 MENTION "
    "suppressor(s) in its window, below threshold (1) conf=1.00"
)
HIS_WORDS = "Dad 2026-11-06 morning, verbatim: 'there a reason why my circle is also gone.. ffs..'"
MENTIONS_A_GATE = (
    "Dad 2026-11-10: the [correction-shape-v2 stop-gate] keeps firing on recaps I asked for, fix it"
)


def _rows(monkeypatch, texts):
    monkeypatch.setattr(
        "divineos.core.corrections.corrections_with_status",
        lambda: [{"text": t, "timestamp": 1.0} for t in texts],
    )
    monkeypatch.setattr(r, "_embed_text_impl", lambda text: np.array([1.0, 0.0]))
    # The corrections lane asks for its vectors in one batch (it compares them to the held shelf while loading).
    monkeypatch.setattr(r, "_vectors_now", lambda texts: [np.array([1.0, 0.0]) for _ in texts])
    monkeypatch.setattr(r, "_calm_or_same", lambda text: text)
    return r._load_corrections()


def test_a_gates_own_line_is_not_loaded_as_a_correction(monkeypatch):
    items = _rows(monkeypatch, [GATE_LINE, GATE_LINE, HIS_WORDS])
    assert [i.content for i in items] == [HIS_WORDS]


def test_a_real_correction_that_only_mentions_a_gate_still_loads(monkeypatch):
    # the control: the test is "the whole prompt is the gate talking", not "contains a bracket"
    items = _rows(monkeypatch, [MENTIONS_A_GATE, GATE_LINE])
    assert [i.content for i in items] == [MENTIONS_A_GATE]


def test_an_empty_shelf_and_a_shelf_of_only_gate_lines_both_load_nothing(monkeypatch):
    assert _rows(monkeypatch, []) == []
    assert _rows(monkeypatch, [GATE_LINE]) == []
