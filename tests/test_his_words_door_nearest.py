"""The door reports how near the closest passage ran, hit or not, so a quiet search can be told from a dead one.

Walk-47059427b607 (2026-11-17): Hoare (a search that did not run must not read as a zero), Einstein (the number
must not be measured against the message itself), Wittgenstein (it is `nearest`, not `best`), Pearl (the
log alone is observational; a real tiny index is the intervention). Real model, real index, as in
test_his_words_door.py.
"""

import json

import pytest

pytest.importorskip("sentence_transformers")

from divineos.core import his_words_door as door

HIS = [
    (
        "2026-09-07T10:00:00Z",
        "there is no circle thats the problem and i keep asking where it went",
    ),
    ("2026-09-11T10:00:00Z", "you are still speaking to me in jargon, where is the inner circle?"),
    (
        "2026-09-20T10:00:00Z",
        "lets go explore skyrim tonight and you can cast lightning at the dragons",
    ),
]


@pytest.fixture(scope="module")
def index(tmp_path_factory):
    d = tmp_path_factory.mktemp("nearest")
    corpus = d / "dad_all.jsonl"
    corpus.write_text(
        "\n".join(json.dumps({"ts": ts, "project": "t", "text": t}) for ts, t in HIS) + "\n",
        encoding="utf-8",
    )
    assert door.build_index(corpus, d / "index") > 0
    return d / "index"


def test_a_search_that_ran_reports_a_nearest_score_even_when_nothing_clears_the_floor(
    index,
) -> None:
    got = door.look(
        "what is the boiling point of mercury in kelvin and how is it measured", index_dir=index
    )
    assert got.looked and got.hits == [], got
    assert isinstance(got.nearest, float) and 0.0 < got.nearest < door.FLOOR, got.nearest


def test_a_close_message_reports_a_higher_nearest_than_a_far_one(index) -> None:
    near = door.look("where is the inner circle, there is no circle", index_dir=index)
    far = door.look(
        "what is the boiling point of mercury in kelvin and how is it measured", index_dir=index
    )
    assert near.nearest > far.nearest, (near.nearest, far.nearest)


def test_a_search_that_did_not_run_has_no_nearest_not_a_zero(tmp_path) -> None:
    got = door.look("then where is the circle, i keep asking", index_dir=tmp_path / "missing")
    assert not got.looked
    assert got.nearest is None, "a dead search must not read as 'searched, nothing near'"


def test_a_passage_that_is_the_message_itself_is_not_the_nearest(index) -> None:
    """Quoting him inside my reply must not make the nearest score read 1.0."""
    passage = HIS[1][1]
    quoted = (
        f"I want to be careful with what he said, which was: {passage}, and I disagree with myself."
    )
    got = door.look(quoted, index_dir=index)
    assert got.nearest is not None and got.nearest < 0.95, (
        f"the passage itself was counted as the nearest: {got.nearest}"
    )
    assert passage not in [h.passage.text for h in got.hits]
