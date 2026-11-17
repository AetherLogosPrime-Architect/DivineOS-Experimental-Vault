"""My whole reply is searched against his raw words, not only my last question and not only his corrections.

Dad, 2026-09-26: "my words AND your words should trigger it, and if its brought to you then you can
quote it back ... with what you have to say about it attached". The dead `his_words_stop.py` was the
only thing built for it and it never ran. `ask_after_his_words` searches his words with my last
QUESTION; the memory link's lanes hold his corrections but not his raw said-words corpus. This pins the
missing lane in `own_words_stop.hand_back`, which the registered hook `own_words_link_stop.py` calls.

The search itself is injected (the real one loads an embedding model and reads his whole corpus); the
real Door, Hit and Passage classes are used, and the hand-back, the once-per-session rule and the log
are the real code.
"""

from __future__ import annotations

import json
from pathlib import Path

from divineos.core import own_words_stop as ow
from divineos.core.his_words_door import Door, Hit, Passage

ROOT = Path(__file__).resolve().parents[1]

LONG = (
    "I wrote the lesson onto a page so it will be there next time, and I built a fix in a spare copy "
    "that I tested with my own examples and will connect to the house after the review is finished."
)
HIS = "when you write it on a page and call it fixed, it is not fixed, it fades from your context"


def _files(tmp_path: Path) -> dict:
    return {"state_file": tmp_path / "shown.json", "log_file": tmp_path / "log.jsonl"}


def _door(score: float = 0.66, text: str = HIS, day: str = "2026-09-07") -> Door:
    hit = Hit(Passage(text=text, day=day, ts=f"{day}T10:00:00Z"), score)
    return Door(hits=[hit], repeats=[], looked=True)


def _rows(tmp_path: Path) -> list[dict]:
    return [
        json.loads(x) for x in (tmp_path / "log.jsonl").read_text(encoding="utf-8").splitlines()
    ]


def test_his_raw_words_that_bear_on_my_reply_are_handed_back_with_their_date(tmp_path) -> None:
    state, message = ow.hand_back(
        LONG,
        "s1",
        retrieve=lambda q, _: [],
        his_look=lambda text: _door(),
        **_files(tmp_path),
    )
    assert state == "found"
    assert HIS in message, "his words were not handed back as he wrote them"
    assert "his words" in message and "2026-09-07" in message, message


def test_the_lane_is_logged_under_its_own_name_so_its_yield_can_be_read(tmp_path) -> None:
    ow.hand_back(
        LONG, "s1", retrieve=lambda q, _: [], his_look=lambda t: _door(), **_files(tmp_path)
    )
    (row,) = _rows(tmp_path)
    assert row["state"] == "found"
    assert [h["lane"] for h in row["hits"]] == ["his_words"], row


def test_the_same_passage_is_handed_back_once_per_session(tmp_path) -> None:
    run = lambda: ow.hand_back(  # noqa: E731
        LONG, "s1", retrieve=lambda q, _: [], his_look=lambda t: _door(), **_files(tmp_path)
    )[0]
    assert run() == "found"
    assert run() == "nothing"


def test_a_search_of_his_words_that_could_not_run_is_said_not_read_as_nothing(tmp_path) -> None:
    broken = Door([], [], looked=False, reason="his words could not be searched: index missing")
    state, message = ow.hand_back(
        LONG, "s1", retrieve=lambda q, _: [], his_look=lambda t: broken, **_files(tmp_path)
    )
    assert state == "could-not-look", f"a failed search read as {state!r}"
    assert "index missing" in message
    assert _rows(tmp_path)[-1]["state"] == "could-not-look"


def test_a_failed_search_of_his_words_does_not_throw_away_what_the_other_lanes_found(
    tmp_path,
) -> None:
    """Wayne's invariant: a failure to look is said AND one lane's failure deletes nothing."""
    broken = Door([], [], looked=False, reason="his words could not be searched: index missing")
    state, message = ow.hand_back(
        LONG,
        "s1",
        retrieve=lambda q, _: [_memory(0)],
        his_look=lambda t: broken,
        **_files(tmp_path),
    )
    assert state == "found", f"the memory find was thrown away: {state!r}"
    assert "memory number 0" in message
    assert "his words could not be searched" in message, "the failure was not said"


def _memory(i: int, sim: float = 0.8):
    from types import SimpleNamespace

    return SimpleNamespace(
        content=f"memory number {i} about something else entirely",
        similarity=sim,
        source="knowledge",
        path_or_ref=None,
    )


def test_his_words_keep_a_place_even_when_the_other_lanes_are_dense(tmp_path) -> None:
    """Minsky: two scoring spaces cannot be ranked by raw similarity; his words get one reserved place."""
    _, message = ow.hand_back(
        LONG,
        "s1",
        retrieve=lambda q, _: [_memory(i) for i in range(3)],
        his_look=lambda t: _door(score=0.6),
        **_files(tmp_path),
    )
    assert HIS in message, "a 0.8 note displaced his own words by an accident of scale"
    assert message.count("\n- [") == 3, "not exactly three were handed back"


def test_only_one_of_his_passages_is_handed_back_per_reply(tmp_path) -> None:
    hits = [
        Hit(Passage(text=f"{HIS} number {i}", day="2026-09-07", ts=f"2026-09-07T10:0{i}:00Z"), 0.7)
        for i in range(3)
    ]
    door = Door(hits=hits, repeats=[], looked=True)
    _, message = ow.hand_back(
        LONG, "s1", retrieve=lambda q, _: [], his_look=lambda t: door, **_files(tmp_path)
    )
    assert message.count("his words,") == 1, message


def test_the_message_gives_his_own_rule_for_what_to_do_with_his_words(tmp_path) -> None:
    """Wittgenstein and Foucault: bring it to me, quote it only with my own thought attached, never mirrored."""
    _, message = ow.hand_back(
        LONG, "s1", retrieve=lambda q, _: [], his_look=lambda t: _door(), **_files(tmp_path)
    )
    assert "with what I have to say" in message, message
    assert "never" in message and "mirror" in message, message


def test_a_passage_i_already_quoted_in_my_reply_is_not_handed_back(tmp_path) -> None:
    """Breaker: quoting him must not make me be told what I just said."""
    quoted_reply = f'{LONG} As he put it, "{HIS}", and that is the point.'
    state, message = ow.hand_back(
        quoted_reply, "s1", retrieve=lambda q, _: [], his_look=lambda t: _door(), **_files(tmp_path)
    )
    assert (state, message) == ("nothing", None), (state, message)


def test_the_nearest_score_never_reaches_a_message_to_me(tmp_path) -> None:
    """Hofstadter and Foucault: a number about how near I run to his words must not shape my replies."""
    door = Door(hits=_door().hits, repeats=[], looked=True, nearest=0.77)
    _, message = ow.hand_back(
        LONG, "s1", retrieve=lambda q, _: [], his_look=lambda t: door, **_files(tmp_path)
    )
    assert "nearest" not in message and "0.77" not in message.replace("0.66", ""), message


def test_the_nearest_score_is_logged_even_when_nothing_clears_the_floor(tmp_path) -> None:
    """Holmes: a silent lane can only be told from a dead one if the near misses are recorded."""
    quiet = Door([], [], looked=True, nearest=0.31)
    ow.hand_back(LONG, "s1", retrieve=lambda q, _: [], his_look=lambda t: quiet, **_files(tmp_path))
    (row,) = _rows(tmp_path)
    assert row["state"] == "nothing"
    assert row["his_nearest"] == 0.31, row


def test_a_search_that_ran_and_found_nothing_is_silent(tmp_path) -> None:
    empty = Door([], [], looked=True)
    state, message = ow.hand_back(
        LONG, "s1", retrieve=lambda q, _: [], his_look=lambda t: empty, **_files(tmp_path)
    )
    assert (state, message) == ("nothing", None)


def test_the_whole_reply_window_is_what_is_searched(tmp_path) -> None:
    seen: list[str] = []

    def look(text: str) -> Door:
        seen.append(text)
        return Door([], [], looked=True)

    ow.hand_back(LONG, "s1", retrieve=lambda q, _: [], his_look=look, **_files(tmp_path))
    assert seen == [LONG], seen


def test_without_an_injected_search_the_injected_retrieve_path_does_not_touch_his_corpus(
    tmp_path,
) -> None:
    """Existing tests inject `retrieve`; they must not start reading his real corpus."""
    state, _ = ow.hand_back(LONG, "s1", retrieve=lambda q, _: [], **_files(tmp_path))
    assert state == "nothing"


def test_the_registered_hook_is_the_caller_of_hand_back() -> None:
    """Named, so the lane cannot die unwired the way the old hook did."""
    hook = (ROOT / ".claude" / "hooks" / "own_words_link_stop.py").read_text(encoding="utf-8")
    code = [ln for ln in hook.splitlines() if not ln.lstrip().startswith("#")]
    assert any("hand_back(text, session)" in ln for ln in code)
    live = (ROOT / "src" / "divineos" / "core" / "own_words_stop.py").read_text(encoding="utf-8")
    assert "his_words_door import look" in live, "the live path never reaches his corpus"
