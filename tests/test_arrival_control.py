"""The arrival control: prove a line printed on a lane reaches the model, before anything rides on it.

Design: docs/drafts/the_arrival_control_proves_a_line_reaches_me_before_anything_rides_on_it_draft_2026-12-14.md.
Walks walk-799715a72152 (design) and walk-00a8972b91ff (build). Aria asked for two lanes (PostToolUse,
UserPromptSubmit), and Dad's linking door cannot be built until a printed line is shown to arrive.

Two changes from the build walk (both in these tests):
- Peirce: the word is born at PRINT time and only its hash is stored, so reading the state file can never pass the
  control. ``start`` arms the lanes and prints no word at all.
- Lamport: one state file per lane, so two hook processes never share a write.

The states a lane can be in are separate on purpose (Beer, Hoare): never started, armed and not yet printed, printed
and not yet reported, arrived, mismatch (I saw a different word), and did-not-arrive (I reported none). A control that
collapses did-not-arrive into silence cannot tell a dead lane from a quiet one.
"""

from __future__ import annotations

import pytest

from divineos.core import arrival_control as ac


@pytest.fixture(autouse=True)
def _isolated(tmp_path, monkeypatch):
    monkeypatch.setattr(ac, "_lane_path", lambda lane: tmp_path / f"arrival_{lane}.json")
    yield


def _word_in(text: str) -> str:
    for token in text.replace(",", " ").replace(".", " ").split():
        if token.startswith("arrival-") and len(token) > 14:
            return token
    raise AssertionError(f"no word in {text!r}")


def test_start_arms_both_lanes_and_prints_no_word():
    armed = ac.start()
    assert set(armed) == {"post", "prompt"}
    assert all("arrival-" not in str(v) for v in armed.values())


def test_nothing_armed_means_nothing_printed():
    """No wallpaper: outside a control, both surfaces say nothing at all."""
    assert ac.surface_text("post") is None
    assert ac.surface_text("prompt") is None


def test_a_lane_prints_a_word_once_and_then_not_again():
    ac.start()
    first = ac.surface_text("post")
    assert first is not None and "arrival-post-" in first
    assert ac.surface_text("post") is None


def test_each_lane_prints_its_own_word():
    ac.start()
    post_word = _word_in(ac.surface_text("post"))
    prompt_word = _word_in(ac.surface_text("prompt"))
    assert post_word != prompt_word
    assert "arrival-post-" in post_word and "arrival-prompt-" in prompt_word


def test_two_starts_in_a_row_give_two_new_words():
    """Popper's severe test: a fixed word would pass once and be dropped as a repeat afterwards."""
    ac.start()
    first = _word_in(ac.surface_text("post"))
    ac.start()
    second = _word_in(ac.surface_text("post"))
    assert first != second


def test_the_state_on_disk_never_holds_the_word(tmp_path):
    """Peirce: if the word is readable from disk, the control can be passed without the line arriving."""
    ac.start()
    word = _word_in(ac.surface_text("post"))
    on_disk = (tmp_path / "arrival_post.json").read_text(encoding="utf-8")
    assert word not in on_disk
    assert word.split("-")[-1] not in on_disk


def test_reporting_the_word_after_it_printed_is_arrived():
    ac.start()
    word = _word_in(ac.surface_text("post"))
    assert ac.report("post", word) == "arrived"
    assert ac.status()["post"]["state"] == "arrived"


def test_reporting_a_different_word_is_a_mismatch():
    ac.start()
    ac.surface_text("post")
    assert ac.report("post", "arrival-post-0000000000000000") == "mismatch"


def test_the_other_lanes_word_on_this_lane_is_a_mismatch():
    ac.start()
    ac.surface_text("post")
    prompt_word = _word_in(ac.surface_text("prompt"))
    assert ac.report("post", prompt_word) == "mismatch"


def test_saying_none_is_did_not_arrive_in_any_case_or_padding():
    ac.start()
    ac.surface_text("post")
    assert ac.report("post", "  NONE ") == "did-not-arrive"
    assert ac.status()["post"]["state"] == "did-not-arrive"


def test_an_empty_report_is_a_mismatch_never_arrived():
    ac.start()
    ac.surface_text("post")
    assert ac.report("post", "") == "mismatch"


def test_the_right_word_with_trailing_text_is_a_mismatch():
    ac.start()
    word = _word_in(ac.surface_text("post"))
    assert ac.report("post", word + " and more") == "mismatch"


def test_a_report_before_the_word_printed_is_refused_not_guessed():
    """Dijkstra's invariant: a lane arrives only if the report came AFTER the word was recorded as printed."""
    ac.start()
    assert ac.report("post", "arrival-post-0000000000000000") == "not-printed-yet"
    assert ac.status()["post"]["state"] == "not-printed"


def test_a_word_printed_and_never_reported_shows_as_its_own_state_with_a_time():
    ac.start()
    ac.surface_text("post")
    row = ac.status()["post"]
    assert row["state"] == "printed-unreported"
    assert row["printed_at"] is not None


def test_a_lane_never_started_says_so():
    assert ac.status()["post"]["state"] == "not-started"
    assert ac.status()["prompt"]["state"] == "not-started"


def test_if_the_printed_mark_cannot_be_saved_no_word_leaves(monkeypatch):
    """Hoare: printed is recorded before the word is handed out; a failure to record must not print a word that
    nothing recorded, because then did-not-arrive could be a lane fault and a bookkeeping fault at once."""
    ac.start()

    def _boom(*_a, **_k):
        raise OSError("disk full")

    monkeypatch.setattr(ac, "_save", _boom)
    with pytest.raises(OSError):
        ac.surface_text("post")


def test_a_second_start_clears_a_stale_report():
    ac.start()
    word = _word_in(ac.surface_text("post"))
    ac.report("post", word)
    ac.start()
    assert ac.status()["post"]["state"] == "not-printed"


def test_a_corrupt_state_file_fails_loud_and_is_not_read_as_not_started(tmp_path):
    """Knuth: silence there would look like a lane that is merely quiet."""
    (tmp_path / "arrival_post.json").write_text("{not json", encoding="utf-8")
    with pytest.raises(ValueError):
        ac.status()


def test_the_two_lanes_never_share_a_file(tmp_path):
    ac.start()
    ac.surface_text("post")
    ac.surface_text("prompt")
    assert (tmp_path / "arrival_post.json").is_file()
    assert (tmp_path / "arrival_prompt.json").is_file()
