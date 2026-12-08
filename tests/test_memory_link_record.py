"""The memory link writes down what it actually brought, when it brings it (2026-12-07).

A verdict ("wrong book" / "right book") is about one item for ONE situation. The situation the ranker searches
on is `synthesize_topic(prompt, recent_context)` and it was thrown away after the turn; `explain_turn` re-scores
from the prompt, so it can differ from what arrived. This record keeps it. Design:
docs/drafts/the_memory_link_keeps_what_it_actually_brought_draft_2026-12-07.md (walk-58ae8f0d110f).

EVERY CASE RUNS THE REAL `retrieve_v2` on a small seeded cache and reads the REAL file it wrote, in a temp home.
Only the embedder (a fixed 2D vector) and the letters lane (it reads the real shared folder) are stood in for.

WHAT THIS DOES NOT COVER: that the live per-turn hook calls retrieve_v2 (the retriever is bound at start-up and
tested elsewhere), the own-words door's row shape, and the measurement that will read these rows.
"""

from __future__ import annotations

import base64
import json
import math
import time
from pathlib import Path

import numpy as np
import pytest

from divineos.core import memory_linkage_retriever_v2 as v2
from divineos.core.memory_linkage_retriever import (
    TOTAL_INJECTION_CAP,
    _CachedItem,
    synthesize_topic,
)

PROMPT = "what does the bell do when a letter arrives"
CONTEXT = "we were talking about the doorbell"
TOPIC_ANGLE = 0.0


def _unit(angle_deg: float) -> np.ndarray:
    a = math.radians(angle_deg)
    return np.array([math.cos(a), math.sin(a)], dtype=float)


def _item(n: int, angle: float, source: str = "knowledge") -> _CachedItem:
    return _CachedItem(
        id=f"{source}-id{n}",
        source=source,  # type: ignore[arg-type]
        tier="topic",  # type: ignore[arg-type]
        title=f"item {n}",
        content=f"content of the {source} item numbered {n} about the bell and its letters",
        path="",
        filed_at_unix=time.time() - 86400,
        importance_score=0.5,
        embedding=_unit(angle),
    )


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("DIVINEOS_HOME", str(tmp_path))
    v2._reset_v2_state_for_tests()
    monkeypatch.setattr(v2, "_embed_topic", lambda topic: _unit(TOPIC_ANGLE))
    monkeypatch.setattr(v2, "_letter_candidates", lambda topic_vec, prompt: [])
    # Three lanes, each with eight items near the topic: every lane's own bar passes its target_k, so more than
    # TOTAL_INJECTION_CAP items pass in all and the cap really cuts (the control test asserts it).
    v2._inject_test_cache(
        {
            source: [_item(n, n * 1.5, source) for n in range(8)]
            for source in ("wall", "exploration", "knowledge")
        }
    )
    yield tmp_path
    v2._reset_v2_state_for_tests()


def _rows(home: Path) -> list[dict]:
    rows: list[dict] = []
    for path in sorted(home.glob("memory_link_record_*.jsonl")):
        rows += [
            json.loads(line)
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
    return rows


def test_one_retrieval_writes_one_row_that_equals_what_was_returned(home):
    selected = v2.retrieve_v2(PROMPT, CONTEXT)
    rows = _rows(home)
    assert len(rows) == 1, "one retrieval, one row"
    row = rows[0]
    assert row["door"] == "every_turn"
    assert [s["id"] for s in row["shown"]] == [p.id for p in selected]
    assert [s["position"] for s in row["shown"]] == list(range(len(selected)))
    assert 0 < len(selected) <= TOTAL_INJECTION_CAP


def test_the_stored_situation_is_the_topic_the_ranker_searched_on(home):
    v2.retrieve_v2(PROMPT, CONTEXT)
    row = _rows(home)[0]
    assert row["topic_text"] == synthesize_topic(PROMPT, CONTEXT)[:600]
    raw = np.frombuffer(base64.b64decode(row["topic_vector"]), dtype=np.float16).astype(float)
    assert raw == pytest.approx(_unit(TOPIC_ANGLE), abs=1e-3)
    assert row["embedding_model"] == "all-MiniLM-L6-v2"
    assert row["dim"] == 2


def test_an_item_that_passed_the_bar_and_was_cut_is_recorded_apart_from_what_arrived(home):
    selected = v2.retrieve_v2(PROMPT, CONTEXT)
    row = _rows(home)[0]
    assert len(selected) == TOTAL_INJECTION_CAP, (
        "the control: the cap really cut something in this cache"
    )
    assert row["passed_not_shown"], "a candidate was cut and the record says so"
    shown_ids = {s["id"] for s in row["shown"]}
    assert not shown_ids & {c["id"] for c in row["passed_not_shown"]}


def test_every_item_carries_the_wording_identity_and_scores(home):
    v2.retrieve_v2(PROMPT, CONTEXT)
    for item in _rows(home)[0]["shown"]:
        assert set(item) >= {
            "source",
            "id",
            "content_key",
            "tier",
            "similarity",
            "composite_rank",
            "position",
        }
        assert item["content_key"] and len(item["content_key"]) <= 64, (
            "a hash of the wording, not the wording"
        )


def test_his_words_live_in_one_field_and_nowhere_else(home):
    """CORRECTED while building (2026-12-07): the topic IS his message with the recent context in front of it
    (`synthesize_topic` returns the prompt when there is no context), so keeping the topic keeps his words. The
    design note said otherwise; it now says so plainly. What can be held is that they sit in ONE field, so a reader
    knows where they are and no other field copies them."""
    secret = "ZEBRAQUILT-his-private-sentence-xyz"
    v2.retrieve_v2(f"{secret} {PROMPT}", None)
    row = _rows(home)[0]
    assert secret in row["topic_text"], "the topic is the situation, and the situation is his words"
    elsewhere = {k: v for k, v in row.items() if k != "topic_text"}
    assert secret not in json.dumps(elsewhere), "no other field carries them"
    assert row["prompt_chars"] == len(f"{secret} {PROMPT}")


def test_the_row_says_which_seat_and_home_it_opened(home):
    v2.retrieve_v2(PROMPT, CONTEXT)
    row = _rows(home)[0]
    assert Path(row["home"]) == home
    assert row["seat"], "a row must name its seat"


def test_a_write_that_fails_says_so_and_never_breaks_the_turn(home, monkeypatch, capsys):
    from divineos.core import memory_link_record

    def boom(*args, **kwargs):
        raise OSError("disk full")

    monkeypatch.setattr(memory_link_record, "_append_line", boom)
    selected = v2.retrieve_v2(PROMPT, CONTEXT)
    assert selected, "the turn still gets its items"
    assert "memory_link_record" in capsys.readouterr().err, "and the failure is said, not swallowed"


def test_a_retrieval_that_brought_nothing_is_still_a_fact_about_the_situation(home):
    """Knuth, walk-6b5911321daa: the boundary at zero. Nothing near the topic, so nothing returned, one row."""
    v2._inject_test_cache({"knowledge": [_item(n, 180 + n, "knowledge") for n in range(4)]})
    selected = v2.retrieve_v2(PROMPT, CONTEXT)
    rows = _rows(home)
    assert selected == [] and len(rows) == 1
    assert rows[0]["shown"] == [] and rows[0]["passed_not_shown"] == []


def test_eight_processes_writing_at_once_lose_no_row_and_tear_none(home):
    """Aether's cold read of 48b81c427, thing 1: on Windows the C runtime's append mode is seek-then-write, and
    he lost a whole section in 20 runs of 20 with eight processes. The link is called twice in one turn into the
    same door's file in the same second, so the same race is live here. Real processes, real file, every line
    parsed and counted."""
    import subprocess
    import sys

    script = (
        "import os, sys\n"
        "from divineos.core import memory_link_record as r\n"
        "for n in range(25):\n"
        "    r.write('every_turn', topic_text='x' * 400, topic_vector=None, embedding_model='m', prompt_chars=1,\n"
        "            shown=[{'id': 'i' * 40, 'n': n}] * 8, passed_not_shown=[])\n"
    )
    env = {**__import__("os").environ, "DIVINEOS_HOME": str(home)}
    procs = [subprocess.Popen([sys.executable, "-c", script], env=env) for _ in range(8)]
    assert [p.wait(timeout=120) for p in procs] == [0] * 8
    lines = [
        line
        for path in home.glob("memory_link_record_every_turn_*.jsonl")
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    assert len(lines) == 8 * 25, f"{8 * 25 - len(lines)} rows were lost"
    for line in lines:
        json.loads(line)


def test_a_retrieval_that_gave_up_early_still_leaves_a_row_that_says_so(home):
    """Aether, thing 2: 'the link ran and brought nothing', 'the link was never called' and 'it gave up' must be
    three different facts. An empty prompt returns before the topic is made."""
    assert v2.retrieve_v2("", None) == []
    rows = _rows(home)
    assert len(rows) == 1
    assert rows[0]["shown"] == [] and rows[0]["ended_because"]


def test_a_failure_anywhere_in_the_record_never_reaches_the_turn(home, monkeypatch, capsys):
    """Aether, thing 3: the promise 'never raises into the turn' must cover the imports and the row building,
    not only the file write."""
    from divineos.core import memory_link_record

    def boom(*args, **kwargs):
        raise KeyError("a payload with a missing score")

    monkeypatch.setattr(memory_link_record, "item_row", boom)
    selected = v2.retrieve_v2(PROMPT, CONTEXT)
    assert selected, "the turn still gets its items"
    assert "memory_link_record" in capsys.readouterr().err


def test_the_caller_can_say_which_door_it_is(home):
    """Aether, thing 4: two calls in one turn come from different blocks and both rows said every_turn."""
    v2.retrieve_v2(PROMPT, CONTEXT, door="own_words")
    row = _rows(home)[0]
    assert row["door"] == "own_words"
    assert list(home.glob("memory_link_record_own_words_*.jsonl"))


def test_no_embedder_writes_a_row_that_says_why(home, monkeypatch):
    monkeypatch.setattr(v2, "_embed_topic", lambda topic: None)
    v2.retrieve_v2(PROMPT, CONTEXT)
    rows = _rows(home)
    assert rows and rows[0]["topic_vector"] is None
    assert rows[0]["vector_missing_because"]
