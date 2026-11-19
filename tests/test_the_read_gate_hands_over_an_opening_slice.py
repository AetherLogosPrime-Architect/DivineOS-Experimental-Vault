"""The read gate hands over a long file as its opening slice, names what is withheld, and offers the rest.

2026-11-19, Dad: "it may be better to break things into chunks to come back when its relevant,
otherwise it may just be wasting tokens". Measured that day on real files: 12,778 + 16,648 + 7,956
characters delivered whole, a line or two used from each, and the gate's own log said 95 of 95 clears in
a day were "inlined in full". Walk walk-a7c51cb94628 (Knuth: both sides of the boundary; Hinton: shapes it
has not seen; Popper: the cases that would break it; Dijkstra: the invariants).

Invariants kept: a delivery empties the pending requirement and logs its extent; Read is never blocked; a
short file is still delivered whole. The one rule dropped on purpose: a partial delivery owes a Read.
"""

from __future__ import annotations

import json

import pytest

from divineos.core import read_gate

# The block's fixed framing plus a 3,000-character slice plus a contents list stays well under this.
_MAX_MESSAGE = 6_000


@pytest.fixture
def gate(tmp_path, monkeypatch):
    monkeypatch.setattr(read_gate, "STATE_DIR", tmp_path)
    monkeypatch.setattr(read_gate, "STATE_FILE", tmp_path / "read_gate_pending.json")
    # pytest's own temp folder counts as scratch and the gate refuses to arm on it; these tests need to.
    monkeypatch.setattr(read_gate, "is_pytest_scratch", lambda _target: False)
    read_gate.clear_all()
    read_gate._LAST_INLINE_EXTENT.clear()
    read_gate._LAST_INLINE_WAS_WHOLE.clear()
    return tmp_path


def _reset(gate_dir) -> None:
    read_gate.clear_all()
    for cooldown in gate_dir.glob("read_gate_cooldown.json"):
        cooldown.unlink()


def _deliver(gate_dir, name: str, text: str):
    f = gate_dir / name
    f.write_text(text, encoding="utf-8")
    assert read_gate.require_read("prior-writing", str(f), "top match")[0]
    blocked, message = read_gate.gate_status()
    return blocked, message, f


def test_exactly_the_slice_size_is_delivered_whole_and_one_more_becomes_a_slice(gate):
    whole = "x" * (read_gate._SLICE_CHARS - 1) + "\n"  # exactly _SLICE_CHARS characters
    assert len(whole) == read_gate._SLICE_CHARS
    blocked, message, _ = _deliver(gate, "edge_whole.md", whole)
    assert not blocked and "Delivered in full above" in message
    assert "the opening of it" not in message

    _reset(gate)
    over = "x" * read_gate._SLICE_CHARS + "\ny\n"
    blocked, message, _ = _deliver(gate, "edge_over.md", over)
    assert not blocked and "the opening of it" in message


def test_headed_markdown_gets_its_opening_chunks_and_a_contents_list(gate):
    text = "# title\n\nintro\n" + "".join(
        f"\n## Section {i}\n\n" + ("words " * 200) + "\n" for i in range(1, 7)
    )
    blocked, message, _ = _deliver(gate, "headed.md", text)
    assert not blocked
    assert "the opening of it" in message
    assert "not here (chunk, size)" in message
    assert "Section 6" in message  # what is withheld is named
    assert len(message) < _MAX_MESSAGE


def test_markdown_without_headings_and_plain_text_still_slice(gate):
    cases = (
        ("headerless.md", "\n\n".join("paragraph %d " % i + "word " * 150 for i in range(20))),
        ("plain.txt", "first line of plain text\n" + "more words here\n" * 600),
    )
    for name, text in cases:
        _reset(gate)
        blocked, message, _ = _deliver(gate, name, text)
        assert not blocked and "the opening of it" in message, name
        assert len(message) < _MAX_MESSAGE, name


def test_one_giant_unbroken_line_is_cut_and_says_so(gate):
    blocked, message, _ = _deliver(gate, "giant.md", "word " * 5000)  # one line, no blank lines
    assert not blocked
    assert "the opening of it" in message
    assert len(message) < _MAX_MESSAGE


def test_an_empty_file_and_a_tag_line_only_file_deliver_without_error(gate):
    for name, text in (("empty.md", ""), ("tag.md", "<!-- tags: one -->")):
        _reset(gate)
        blocked, _message, _ = _deliver(gate, name, text)
        assert not blocked, name


def test_a_slice_empties_the_requirement_and_logs_what_was_delivered(gate):
    blocked, _, _f = _deliver(gate, "logged.md", "# a\n\n" + ("words " * 100 + "\n\n") * 40)
    assert not blocked
    assert json.loads((gate / "read_gate_pending.json").read_text(encoding="utf-8")) == []
    rows = [
        json.loads(line)
        for line in (gate / "read_gate_clears.jsonl").read_text(encoding="utf-8").splitlines()
    ]
    assert "opening slice" in rows[-1]["extent"] and " of " in rows[-1]["extent"]


def test_a_short_file_is_still_delivered_in_full_and_logs_in_full(gate):
    blocked, message, _ = _deliver(gate, "short.md", "# small\n\nfits whole\n")
    assert not blocked and "fits whole" in message and "no need to open it again" in message
    rows = (gate / "read_gate_clears.jsonl").read_text(encoding="utf-8").splitlines()
    assert "inlined in full" in json.loads(rows[-1])["extent"]


def test_an_unreadable_path_still_says_so_and_is_not_a_slice(gate, monkeypatch):
    f = gate / "gone.md"
    f.write_text("x" * 5000, encoding="utf-8")
    assert read_gate.require_read("prior-writing", str(f), "top match")[0]

    real_read_text = read_gate.Path.read_text

    def _deny_only_the_target(self, *args, **kwargs):
        if self.name == "gone.md":  # the gate's own state file must stay readable
            raise OSError("denied")
        return real_read_text(self, *args, **kwargs)

    monkeypatch.setattr(read_gate.Path, "read_text", _deny_only_the_target)
    _blocked, message = read_gate.gate_status()
    assert "could not inline" in message
