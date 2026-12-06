"""`tail_lines` never reads more than its window (the two end-of-reply hooks that read the whole transcript).

Measured 2026-12-05: `retrieval-tally-check.sh` and `lepos-channel-reflect.sh` each read an 874 MB transcript whole at
the end of every reply and were killed at a 5 GB cap within 1.5 seconds; with the bounded reader they peak at 0.07 and
0.18 GB. These pin the reader's edges (Knuth, walk-ca27d2cdde9e): empty, smaller than the window, a window that starts
mid-line, a missing file, bytes that are not text, and that the amount actually read is bounded.
"""

import json

from divineos.core.operating_loop import transcript_tail
from divineos.core.operating_loop.transcript_tail import tail_lines


def _write(path, records):
    path.write_text("\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8")


def test_an_empty_file_gives_no_lines(tmp_path):
    path = tmp_path / "t.jsonl"
    path.write_text("", encoding="utf-8")
    assert tail_lines(path) == []


def test_a_missing_file_gives_no_lines_and_does_not_raise(tmp_path):
    # A brand-new session has not written its transcript yet: that is "read, nothing there", not a failure.
    assert tail_lines(tmp_path / "nowhere.jsonl") == []


def test_a_file_that_exists_and_cannot_be_read_says_so_with_none_not_an_empty_list(tmp_path):
    # A directory where the transcript should be: it exists, and opening it fails. "Could not look" must never
    # wear the clothes of "there is nothing there" (Aria, 2026-12-06). Never raises either: the two hooks run
    # at the end of every reply.
    unreadable = tmp_path / "t.jsonl"
    unreadable.mkdir()
    assert tail_lines(unreadable) is None
    # The controls, so this cannot pass by returning None for everything:
    empty = tmp_path / "empty.jsonl"
    empty.write_text("", encoding="utf-8")
    assert tail_lines(empty) == []
    assert tail_lines(tmp_path / "nowhere.jsonl") == []


def test_a_path_that_may_not_be_statted_gives_none_and_never_raises(tmp_path, monkeypatch):
    # Aria measured this on a copy of the first version: a permission error on the path itself escaped, because the
    # "does it exist" check sat OUTSIDE the try, so the failure the function names crashed the end of the reply.
    path = tmp_path / "t.jsonl"
    path.write_text('{"a": 1}\n', encoding="utf-8")

    def denied(self, *args, **kwargs):
        raise PermissionError(13, "Permission denied", str(self))

    monkeypatch.setattr("pathlib.Path.stat", denied)
    assert tail_lines(path) is None
    monkeypatch.undo()
    assert tail_lines(path) == ['{"a": 1}']  # control: the same file, readable, gives its line


def test_a_file_smaller_than_the_window_is_read_whole(tmp_path):
    path = tmp_path / "t.jsonl"
    _write(path, [{"n": i} for i in range(5)])
    assert [json.loads(line)["n"] for line in tail_lines(path, max_bytes=10_000)] == [0, 1, 2, 3, 4]


def test_a_big_file_gives_only_the_end_and_every_line_is_whole(tmp_path):
    path = tmp_path / "t.jsonl"
    _write(path, [{"n": i, "pad": "x" * 200} for i in range(2_000)])
    lines = tail_lines(path, max_bytes=5_000)
    assert 0 < len(lines) < 100
    parsed = [
        json.loads(line) for line in lines
    ]  # the cut first line was dropped, so none is half a record
    assert parsed[-1]["n"] == 1_999


def test_the_amount_read_is_bounded_by_the_window_not_the_file(tmp_path, monkeypatch):
    path = tmp_path / "t.jsonl"
    _write(path, [{"n": i, "pad": "x" * 500} for i in range(4_000)])
    read_sizes = []
    real_open = open

    def counting_open(file, mode="r", *args, **kwargs):
        handle = real_open(file, mode, *args, **kwargs)
        if "b" in mode and str(file) == str(path):
            real_read = handle.read

            def read(n=-1):
                data = real_read(n)
                read_sizes.append(len(data))
                return data

            handle.read = read
        return handle

    monkeypatch.setattr("builtins.open", counting_open)
    tail_lines(path, max_bytes=8_000)
    assert read_sizes and max(read_sizes) <= 8_000
    assert path.stat().st_size > 1_000_000


def test_bytes_that_are_not_text_do_not_crash_it(tmp_path):
    path = tmp_path / "t.jsonl"
    path.write_bytes(b'{"a": 1}\n\xff\xfe\x00 not text\n{"b": 2}\n')
    lines = tail_lines(path)
    assert lines[0] == '{"a": 1}' and lines[-1] == '{"b": 2}'


def test_the_default_window_is_sixteen_megabytes():
    assert transcript_tail.BOUNDED_TAIL_BYTES == 16 * 1024 * 1024
