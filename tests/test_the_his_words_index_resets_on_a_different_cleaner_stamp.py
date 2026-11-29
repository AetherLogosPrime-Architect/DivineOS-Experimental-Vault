"""Characterization of the reset that wiped the shared his-words index (walk-bebf88702b56, 2026-11-28).

The index carries a cleaner stamp computed from the cleaning code. A build whose stamp differs from the file's starts
over from empty. Two trees that compute different stamps and share one directory therefore wipe each other, and with
the work spread over many runs (800 passages at a time) neither ever converges. That is what left the shared index at
22 percent of his words on 2026-11-28.

These tests pin what the code does TODAY inside one directory, before the directory is keyed by the stamp
(docs/drafts/the_his_words_index_is_kept_per_cleaner_stamp_draft_2026-11-28.md, step a). The second test is the wipe
itself, written down as it is; the keyed layout is meant to make it stop being true, and when it does this test is
replaced by its opposite in the same change, not deleted.
"""

import json

import pytest

pytest.importorskip("sentence_transformers")

from divineos.core import his_words_door as door

PASSAGES = [
    ("2026-09-07T10:00:00Z", "there is no circle thats the problem.."),
    ("2026-09-11T10:00:00Z", "you are still speaking to me in jargon, where is the inner circle?"),
    ("2026-09-15T10:00:00Z", "this was work and all jargon, where was the circle?"),
    (
        "2026-09-20T10:00:00Z",
        "lets go explore skyrim tonight and you can cast lightning at the dragons lol",
    ),
    ("2026-09-26T16:40:00Z", "then where is the circle?"),
    ("2026-09-27T09:00:00Z", "the memory link has to wake on my words and on yours too"),
]

STAMP_A = "sha256:aaaaaaaaaaaaaaaa"
STAMP_B = "sha256:bbbbbbbbbbbbbbbb"


def _corpus(tmp_path):
    corpus = tmp_path / "dad_all.jsonl"
    corpus.write_text(
        "\n".join(json.dumps({"ts": ts, "project": "t", "text": t}) for ts, t in PASSAGES) + "\n",
        encoding="utf-8",
    )
    return corpus


def _meta(idx):
    return json.loads((idx / "passages.json").read_text(encoding="utf-8"))


def test_a_build_under_a_different_cleaner_stamp_starts_over_from_empty(tmp_path, monkeypatch):
    corpus, idx = _corpus(tmp_path), tmp_path / "index"
    monkeypatch.setattr(door, "CLEANER", STAMP_A)
    first = door.build_index(corpus, idx)
    assert first == len(PASSAGES)  # control: the first build indexed everything
    assert _meta(idx)["cleaner"] == STAMP_A

    monkeypatch.setattr(door, "CLEANER", STAMP_B)
    second = door.build_index(corpus, idx)
    assert second == len(PASSAGES)  # every passage embedded AGAIN: the index was reset, not grown
    assert _meta(idx)["cleaner"] == STAMP_B


def test_two_stamps_taking_turns_on_one_directory_never_converge(tmp_path, monkeypatch):
    # THE WIPE. Each tree builds a small batch; under its own stamp the index would grow, but every build by the
    # other tree resets it, so the item count never rises past one batch however many times they take turns.
    corpus, idx = _corpus(tmp_path), tmp_path / "index"
    batch = 2
    counts = []
    for turn in range(6):
        monkeypatch.setattr(door, "CLEANER", STAMP_A if turn % 2 == 0 else STAMP_B)
        door.build_index(corpus, idx, limit=batch)
        counts.append(len(_meta(idx)["items"]))
    assert (
        counts == [batch] * 6
    )  # the index is the size of ONE batch after every turn: it never grows

    # Control, so the line above means something: one tree on its own DOES converge in the same number of builds.
    solo = tmp_path / "solo"
    monkeypatch.setattr(door, "CLEANER", STAMP_A)
    for _ in range(6):
        door.build_index(corpus, solo, limit=batch)
    assert len(_meta(solo)["items"]) == len(PASSAGES)
