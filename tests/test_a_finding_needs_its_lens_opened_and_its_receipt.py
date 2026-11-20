"""A walk finding is refused unless THIS SESSION'S TRANSCRIPT shows the lens file opened whole with the Read tool, the
result of that Read carrying the receipt, and the finding carrying that same receipt
(docs/drafts/a_finding_cannot_land_until_its_lens_was_opened_with_the_read_tool_draft_2026-11-20.md and
docs/drafts/a_walk_finding_reads_the_transcript_not_a_cache_draft_2026-11-20.md; walks walk-a8515f2d65cd,
walk-ee060189a17e, walk-4af9d048bab3, walk-a7d8477e9241).

Dad, 2026-11-20: "from now on" is a promise with no backing; what the walk requires of me must change in the structure.
Aria's reading (2026-11-20): the authority must be the harness's own transcript, which I cannot author, not a file in my
own data home (`read_gate_seen.json`) that a shell command could forge. A command that never ran cannot appear in it.
These tests build real transcript files in a temporary folder; only the path resolver is substituted.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from divineos.core import council_walk as cw
from divineos.core.council.engine import get_council_engine
from divineos.core.council.lens_text import lens_plain

PROBLEM = "Whether a finding can be written from memory when the lens file was never opened"
FINDING = "a real finding of sufficient length to be stored against this lens"


@pytest.fixture(autouse=True)
def _isolated(tmp_path, monkeypatch):
    monkeypatch.setattr(cw, "divineos_home", lambda: tmp_path)
    monkeypatch.setattr(cw, "_transcript_path", lambda: None)  # tests that need one set their own
    yield


def _receipt_in(path: Path, lens: str) -> str:
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip().startswith(f"RECEIPT for {lens}:"):
            return line.split(":", 1)[1].strip()
    raise AssertionError(f"no receipt line for {lens} in {path}")


def _delivered(w, lens) -> tuple[Path, str]:
    cw.deliver_lens(lens, w["walk_id"])
    path = cw.lens_file(w["walk_id"], lens)
    return path, _receipt_in(path, lens)


def _records(reads):
    """Harness-shaped records: per read an assistant tool_use and a user tool_result.

    reads: list of (tool_name, input_dict, result_text)."""
    out = []
    for i, (tool, inp, result_text) in enumerate(reads):
        tid = f"toolu_{i:04d}"
        out.append(
            json.dumps(
                {
                    "type": "assistant",
                    "message": {
                        "content": [{"type": "tool_use", "id": tid, "name": tool, "input": inp}]
                    },
                }
            )
        )
        out.append(
            json.dumps(
                {
                    "type": "user",
                    "message": {
                        "content": [
                            {"type": "tool_result", "tool_use_id": tid, "content": result_text}
                        ]
                    },
                }
            )
        )
    return out


def _transcript(tmp_path, monkeypatch, reads, name="session.jsonl"):
    """reads: list of (path, args_extra, result_text), all Read calls."""
    entries = [("Read", {"file_path": str(p), **extra}, text) for p, extra, text in reads]
    p = tmp_path / name
    p.write_text("\n".join(_records(entries)) + "\n", encoding="utf-8")
    monkeypatch.setattr(cw, "_transcript_path", lambda: p)
    return p


def _whole_read_text(path: Path) -> str:
    """What the Read tool returns for a whole file: numbered lines."""
    return "\n".join(
        f"{i}\t{ln}" for i, ln in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
    )


def test_the_first_apply_is_refused_names_the_file_and_carries_neither_text_nor_receipt():
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    with pytest.raises(cw.WalkRefused) as refused:
        cw.apply_lens(w["walk_id"], lens, FINDING, question=1)
    text = str(refused.value)
    path = cw.lens_file(w["walk_id"], lens)
    assert path.exists() and str(path) in text and "Read tool" in text
    wisdom = get_council_engine().get_expert(lens)
    assert lens_plain(wisdom) not in text, "the text arrives only by opening the file"
    assert _receipt_in(path, lens) not in text, "the receipt must not travel in the refusal"
    assert lens_plain(wisdom) in path.read_text(encoding="utf-8")


def test_a_grepped_receipt_with_no_read_in_the_transcript_is_refused(tmp_path, monkeypatch):
    """The shell route: a grep of the file yields the receipt, but no Read tool call ever opened it."""
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    _path, token = _delivered(w, lens)
    _transcript(tmp_path, monkeypatch, [])  # a real transcript in which nothing was read
    with pytest.raises(cw.WalkRefused) as refused:
        cw.apply_lens(w["walk_id"], lens, FINDING, question=1, receipt=token)
    assert "Read tool" in str(refused.value)


def test_a_whole_read_with_the_receipt_in_its_result_and_in_the_finding_is_accepted(
    tmp_path, monkeypatch
):
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    path, token = _delivered(w, lens)
    _transcript(tmp_path, monkeypatch, [(path, {}, _whole_read_text(path))])
    cw.apply_lens(w["walk_id"], lens, FINDING, question=2, receipt=token)
    row = next(r for r in cw.status(w["walk_id"])["lenses"] if r["lens"] == lens)
    assert row["state"] == "APPLIED" and "[answers Q2:" in row["content"]


def test_no_receipt_or_a_wrong_receipt_is_refused_even_after_a_whole_read(tmp_path, monkeypatch):
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    path, _token = _delivered(w, lens)
    _transcript(tmp_path, monkeypatch, [(path, {}, _whole_read_text(path))])
    with pytest.raises(cw.WalkRefused, match="receipt"):
        cw.apply_lens(w["walk_id"], lens, FINDING, question=1)
    with pytest.raises(cw.WalkRefused, match="receipt"):
        cw.apply_lens(w["walk_id"], lens, FINDING, question=1, receipt="not-the-token")


@pytest.mark.parametrize("extra", [{"limit": 1}, {"offset": 1}, {"offset": 3, "limit": 5}])
def test_a_read_with_an_offset_or_limit_does_not_clear_even_with_the_right_receipt(
    tmp_path, monkeypatch, extra
):
    """A peek plus a grepped receipt passed both proofs once. offset=1 is a strict false refusal, only friction."""
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    path, token = _delivered(w, lens)
    _transcript(tmp_path, monkeypatch, [(path, extra, _whole_read_text(path))])
    with pytest.raises(cw.WalkRefused, match="whole"):
        cw.apply_lens(w["walk_id"], lens, FINDING, question=1, receipt=token)


def test_a_read_with_no_arguments_whose_result_was_cut_short_does_not_clear(tmp_path, monkeypatch):
    """Aria's point: whole-by-arguments is not whole-by-result; the receipt must be in what came back."""
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    path, token = _delivered(w, lens)
    cut = "\n".join(_whole_read_text(path).splitlines()[:5])
    _transcript(tmp_path, monkeypatch, [(path, {}, cut)])
    with pytest.raises(cw.WalkRefused, match="whole"):
        cw.apply_lens(w["walk_id"], lens, FINDING, question=1, receipt=token)


def test_the_combined_delivery_file_also_counts_as_opened(tmp_path, monkeypatch):
    w = cw.open_walk(PROBLEM)
    delivered = cw.deliver_open_lenses(w["walk_id"])
    combined = cw.write_delivery_copy(w["walk_id"], delivered)
    lens = delivered[0][0]
    token = _receipt_in(combined, lens)
    _transcript(tmp_path, monkeypatch, [(combined, {}, _whole_read_text(combined))])
    cw.apply_lens(w["walk_id"], lens, FINDING, question=1, receipt=token)


def test_a_receipt_for_one_lens_does_not_cover_another(tmp_path, monkeypatch):
    w = cw.open_walk(PROBLEM)
    first, second = w["lenses"][0], w["lenses"][1]
    p1, t1 = _delivered(w, first)
    p2, _t2 = _delivered(w, second)
    _transcript(
        tmp_path, monkeypatch, [(p1, {}, _whole_read_text(p1)), (p2, {}, _whole_read_text(p2))]
    )
    with pytest.raises(cw.WalkRefused, match="receipt"):
        cw.apply_lens(w["walk_id"], second, FINDING, question=1, receipt=t1)


def test_a_fresh_delivery_retires_the_old_receipt(tmp_path, monkeypatch):
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    path, old = _delivered(w, lens)
    path, new = _delivered(w, lens)
    assert new != old
    _transcript(tmp_path, monkeypatch, [(path, {}, _whole_read_text(path))])
    with pytest.raises(cw.WalkRefused, match="receipt"):
        cw.apply_lens(w["walk_id"], lens, FINDING, question=1, receipt=old)
    cw.apply_lens(w["walk_id"], lens, FINDING, question=1, receipt=new)


def test_an_old_read_of_a_replaced_delivery_does_not_count_for_the_new_receipt(
    tmp_path, monkeypatch
):
    """Read the file, then deliver again (new receipt): the old read's result holds the OLD receipt only."""
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    path, _old = _delivered(w, lens)
    old_text = _whole_read_text(path)
    path, new = _delivered(w, lens)
    _transcript(tmp_path, monkeypatch, [(path, {}, old_text)])
    with pytest.raises(cw.WalkRefused, match="whole"):
        cw.apply_lens(w["walk_id"], lens, FINDING, question=1, receipt=new)


def test_no_transcript_means_the_check_could_not_run_and_nothing_is_accepted():
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    _path, token = _delivered(w, lens)
    with pytest.raises(cw.WalkRefused, match="could not"):
        cw.apply_lens(w["walk_id"], lens, FINDING, question=1, receipt=token)


def test_an_unreadable_transcript_could_not_run_and_nothing_is_accepted(tmp_path, monkeypatch):
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    _path, token = _delivered(w, lens)
    monkeypatch.setattr(cw, "_transcript_path", lambda: tmp_path / "no_such_session.jsonl")
    with pytest.raises(cw.WalkRefused, match="could not"):
        cw.apply_lens(w["walk_id"], lens, FINDING, question=1, receipt=token)


def test_a_read_of_some_other_file_does_not_count(tmp_path, monkeypatch):
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    _path, token = _delivered(w, lens)
    other = tmp_path / "unrelated.txt"
    other.write_text("hello\n", encoding="utf-8")
    _transcript(tmp_path, monkeypatch, [(other, {}, _whole_read_text(other))])
    with pytest.raises(cw.WalkRefused, match="Read tool"):
        cw.apply_lens(w["walk_id"], lens, FINDING, question=1, receipt=token)


def test_a_read_of_another_file_that_quotes_the_receipt_does_not_count(tmp_path, monkeypatch):
    """Godel's loop: the match is the lens file's exact path, not any Read whose result happens to hold the token."""
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    path, token = _delivered(w, lens)
    letter = tmp_path / "a_letter.md"
    letter.write_text(f"here it is: RECEIPT for {lens}: {token}\n", encoding="utf-8")
    _transcript(tmp_path, monkeypatch, [(letter, {}, _whole_read_text(letter))])
    with pytest.raises(cw.WalkRefused, match="Read tool"):
        cw.apply_lens(w["walk_id"], lens, FINDING, question=1, receipt=token)


def test_a_shell_command_that_printed_the_receipt_does_not_count(tmp_path, monkeypatch):
    """A cat or grep echoing the receipt into a Bash tool result is not a Read of the file."""
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    path, token = _delivered(w, lens)
    p = tmp_path / "session.jsonl"
    p.write_text(
        "\n".join(
            _records(
                [("Bash", {"command": f"grep RECEIPT {path}"}, f"RECEIPT for {lens}: {token}")]
            )
        )
        + "\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(cw, "_transcript_path", lambda: p)
    with pytest.raises(cw.WalkRefused, match="Read tool"):
        cw.apply_lens(w["walk_id"], lens, FINDING, question=1, receipt=token)


def test_a_forged_state_file_does_not_help(tmp_path, monkeypatch):
    """The cheapest path before this design: write a Read entry into the read gate's cache by shell."""
    from divineos.core import read_gate

    monkeypatch.setattr(read_gate, "STATE_DIR", tmp_path)
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    path, token = _delivered(w, lens)
    (tmp_path / "read_gate_seen.json").write_text(
        json.dumps(
            {"transcript": "t", "reads": [["Read", str(path)]], "extents": {str(path): "whole"}}
        ),
        encoding="utf-8",
    )
    _transcript(tmp_path, monkeypatch, [])  # the harness's record: nothing was ever read
    with pytest.raises(cw.WalkRefused, match="Read tool"):
        cw.apply_lens(w["walk_id"], lens, FINDING, question=1, receipt=token)


def test_a_read_older_than_the_scanned_tail_is_refused_with_the_cure(tmp_path, monkeypatch):
    """Both sides of the window: the read is the first thing in a long transcript, past a tiny window."""
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    path, token = _delivered(w, lens)
    p = _transcript(tmp_path, monkeypatch, [(path, {}, _whole_read_text(path))])
    padding = "\n".join(
        json.dumps({"type": "user", "message": {"content": "x" * 400}}) for _ in range(40)
    )
    p.write_text(p.read_text(encoding="utf-8") + padding + "\n", encoding="utf-8")
    monkeypatch.setattr(cw, "_TRANSCRIPT_TAIL_BYTES", 4000)
    with pytest.raises(cw.WalkRefused, match="Read tool"):
        cw.apply_lens(w["walk_id"], lens, FINDING, question=1, receipt=token)
    monkeypatch.setattr(cw, "_TRANSCRIPT_TAIL_BYTES", 10_000_000)
    cw.apply_lens(w["walk_id"], lens, FINDING, question=1, receipt=token)


def test_the_ledger_never_holds_the_plain_receipt():
    """A receipt in the ledger payload could be had with a search and no Read."""
    from divineos.core.ledger import get_events

    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    _path, token = _delivered(w, lens)
    events = [
        e
        for e in get_events(limit=200, order="desc", event_type="COUNCIL_LENS_LOADED")
        if (e.get("payload") or {}).get("walk_id") == w["walk_id"]
    ]
    assert events and all(token not in json.dumps(e) for e in events)


def test_exclusion_costs_the_same_as_applying(tmp_path, monkeypatch):
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    path, token = _delivered(w, lens)
    reason = "this lens has nothing to say about a receipt lookup, and here is why in full"
    _transcript(tmp_path, monkeypatch, [])
    with pytest.raises(cw.WalkRefused, match="Read tool"):
        cw.exclude_lens(w["walk_id"], lens, reason, question=1, receipt=token)
    _transcript(tmp_path, monkeypatch, [(path, {}, _whole_read_text(path))])
    with pytest.raises(cw.WalkRefused, match="receipt"):
        cw.exclude_lens(w["walk_id"], lens, reason, question=1)
    cw.exclude_lens(w["walk_id"], lens, reason, question=1, receipt=token)


def test_a_delivery_from_before_receipts_existed_is_asked_to_be_delivered_again(
    tmp_path, monkeypatch
):
    """No receipt on the old event means the check cannot be made, so it refuses rather than passes."""
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    monkeypatch.setattr(cw, "_new_receipt", lambda: None)
    cw.deliver_lens(lens, w["walk_id"])
    path = cw.lens_file(w["walk_id"], lens)
    _transcript(tmp_path, monkeypatch, [(path, {}, _whole_read_text(path))])
    with pytest.raises(cw.WalkRefused, match="again"):
        cw.apply_lens(w["walk_id"], lens, FINDING, question=1, receipt="anything")


def test_a_nine_lens_delivery_stays_under_the_read_tools_default_line_cap():
    """The Read tool shows at most about 2000 lines by default; the receipt sits on a file's last line."""
    w = cw.open_walk(PROBLEM, gravity="high")
    delivered = cw.deliver_open_lenses(w["walk_id"])
    combined = cw.write_delivery_copy(w["walk_id"], delivered)
    assert len(combined.read_text(encoding="utf-8").splitlines()) < 1500
