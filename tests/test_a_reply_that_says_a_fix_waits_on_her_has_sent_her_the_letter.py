"""A reply may not say a pull request waits on Aletheia until a letter to her names it at its live head.

2026-10-25, Dad: *"you continue to say 'Waits for Aletheia' without sending her a letter lol so that needs
fixed."* The sentence cost nothing to write and was true of nobody: #722 and #723 sat "waiting" for hours with no
letter naming them, and #701 changed head after the letter that named it. A note that says it will remember is the
failure this house keeps meeting; this is the door that makes the claim and the letter arrive together.

Everything here injects the letters and the head lookup, so no network and no real folder is touched. The controls
(a letter that names the live head, a merged fix, a sentence that is not a waiting claim) matter as much as the cases.
"""

from __future__ import annotations

from divineos.core.waiting_claim import assess, render_block

HEAD_701 = "58eb739159d4991e9815a6af047d99b16dc37d3a"
HEAD_722 = "5b7be7f1c263006eaaf64e9f4ce1627713f391ab"


def heads(table):
    return lambda n: table.get(n)


OPEN = {701: ("OPEN", HEAD_701), 722: ("OPEN", HEAD_722)}


def test_a_waiting_claim_with_no_letter_is_refused():
    v = assess("#722 waits on Aletheia.", {}, heads(OPEN))
    assert [m.pr for m in v.missing] == [722]
    assert "722" in render_block(v)


def test_two_numbers_in_one_sentence_are_both_checked():
    v = assess("#701 and #722 are waiting on Aletheia now.", {}, heads(OPEN))
    assert sorted(m.pr for m in v.missing) == [701, 722]


def test_a_letter_that_names_the_pr_and_its_live_head_clears_it():
    letters = {"aether-to-aletheia-2026-10-25-x.md": "#722 at `5b7be7f1c` is ready for your read."}
    v = assess("#722 waits on Aletheia.", letters, heads(OPEN))
    assert v.missing == []


def test_a_letter_naming_an_older_head_does_not_clear_it():
    letters = {"aether-to-aletheia-2026-10-25-x.md": "#701 at `3b1996b81` is ready for your read."}
    v = assess("#701 is waiting for Aletheia.", letters, heads(OPEN))
    assert [m.pr for m in v.missing] == [701]
    assert "58eb73915" in render_block(v)


def test_a_letter_to_somebody_else_does_not_count():
    letters = {"aether-to-aria-2026-10-25-x.md": "#722 at 5b7be7f1c, please read."}
    v = assess("#722 waits on Aletheia.", letters, heads(OPEN))
    assert [m.pr for m in v.missing] == [722]


def test_a_sentence_that_is_not_a_waiting_claim_is_left_alone():
    for text in (
        "I sent Aletheia the letter for #722.",
        "#722 is a draft of two prose files.",
        "Aletheia confirmed #701 this morning.",
        "I will write to Aletheia about #722 next.",
    ):
        assert assess(text, {}, heads(OPEN)).missing == [], text


def test_a_merged_or_closed_fix_is_not_asked_for():
    table = {701: ("MERGED", HEAD_701)}
    assert assess("#701 waited on Aletheia and merged.", {}, heads(table)).missing == []
    assert assess("#701 is waiting on Aletheia.", {}, heads(table)).missing == []


def test_an_unreadable_head_is_could_not_check_never_a_pass_and_never_a_block():
    v = assess("#722 waits on Aletheia.", {}, heads({}))
    assert v.missing == []
    assert v.could_not_check


def test_a_waiting_claim_about_nobody_in_particular_is_not_this_door():
    assert assess("#722 is waiting on checks.", {}, heads(OPEN)).missing == []


def test_a_pronoun_in_a_different_sentence_is_not_a_claim_this_door_can_place():
    v = assess("Aletheia has the letter. #722 is with her now.", {}, heads(OPEN))
    assert v.missing == []


def test_the_refusal_names_what_to_do_and_prescribes_the_existing_request_writer():
    v = assess("#722 waits on Aletheia.", {}, heads(OPEN))
    assert "divineos landing --request" in render_block(v)


# ---- the wiring: the surface exists, is registered on Stop, and refuses through the real functions ----------------


def test_the_surface_is_registered_on_stop():
    from divineos.core import hook_router as hr
    from divineos.core import hook_surfaces as hs

    hs.install()
    assert "waiting_claim" in hr.registered("Stop")


def _wire(monkeypatch, tmp_path, text, letters=None, table=None):
    """Point the real surface at a temp carry file, canned text, canned letters and canned heads."""
    from divineos.core import hook_surfaces as hs
    from divineos.core import landing_status, waiting_claim

    from divineos.core import his_lessons_shelf

    # The surface asks which seat it runs on from the working folder; pinned so the result does not depend on
    # where the test runner happens to start (the editor's runner starts in the main Aria folder).
    monkeypatch.setattr(his_lessons_shelf, "seat", lambda _cwd: "aether")
    carry_file = tmp_path / "stop_carry.jsonl"
    monkeypatch.setenv("DIVINEOS_STOP_CARRY", str(carry_file))
    monkeypatch.setattr(hs, "_last_assistant_text", lambda payload: text)
    monkeypatch.setattr(waiting_claim, "real_head_of", heads(OPEN if table is None else table))
    monkeypatch.setattr(landing_status, "read_letters", lambda: letters or {})
    return hs, carry_file


def test_the_real_surface_carries_a_waiting_claim_and_never_refuses_the_reply(
    monkeypatch, tmp_path
):
    # Dad, 2026-12-13: the gate refused one reply 22 times. A reply that has already reached him cannot be
    # un-sent; the finding goes to the top of my next compose instead (hooks/stop_carry.py, 2026-09-12).
    from divineos.hooks import stop_carry

    hs, _ = _wire(monkeypatch, tmp_path, "#722 waits on Aletheia.")
    out = hs.waiting_claim_surface({})
    assert not out.refused
    carried = stop_carry.pending()
    assert len(carried) == 1 and carried[0].gate == "waiting_claim"
    assert "722" in carried[0].reason


def test_a_told_claim_carries_nothing(monkeypatch, tmp_path):
    from divineos.hooks import stop_carry

    told = {"aether-to-aletheia-2026-10-25-x.md": "#722 at 5b7be7f1c is ready for you."}
    hs, _ = _wire(monkeypatch, tmp_path, "#722 waits on Aletheia.", letters=told)
    assert not hs.waiting_claim_surface({}).refused
    assert stop_carry.pending() == []


def test_the_carried_finding_quotes_the_sentence_it_is_accusing(monkeypatch, tmp_path):
    # It used to say only a number and a head, so I could not see what to retract and wrote more text.
    from divineos.hooks import stop_carry

    text = "Everything else is fine. #722 waits on Aletheia. Next I will rest."
    hs, _ = _wire(monkeypatch, tmp_path, text)
    hs.waiting_claim_surface({})
    reason = stop_carry.pending()[0].reason
    assert "#722 waits on Aletheia." in reason
    assert "5b7be7f1c" in reason
    assert "Next I will rest" not in reason


def test_twenty_two_replays_of_the_real_text_never_refuse_and_carry_it_once(monkeypatch, tmp_path):
    # The severe test (Popper): the exact shape of the 2026-12-13 loop, the repair flag toggling.
    from divineos.hooks import stop_carry

    hs, _ = _wire(
        monkeypatch, tmp_path, "I corrected it. Aether's #722 waits on Aletheia, I wrote."
    )
    refusals = 0
    for i in range(22):
        out = hs.waiting_claim_surface({"stop_hook_active": bool(i % 2)})
        refusals += 1 if out.refused else 0
    assert refusals == 0
    assert len(stop_carry.pending()) == 1


def test_the_same_claim_is_carried_once_not_every_turn(monkeypatch, tmp_path):
    from divineos.hooks import stop_carry

    hs, _ = _wire(monkeypatch, tmp_path, "#722 waits on Aletheia.")
    for _ in range(5):
        hs.waiting_claim_surface({})
    assert len(stop_carry.pending()) == 1


def _stretch(monkeypatch, key):
    """Say which message of his the reply sits after (the transcript's last record of his)."""
    from divineos.core import hook_surfaces as hs

    monkeypatch.setattr(hs, "_his_last_record_key", lambda payload: key)


def test_a_claim_read_and_cleared_is_not_carried_again_until_he_speaks(monkeypatch, tmp_path):
    # Aether's measurement, 2026-12-13: surface, then the compose clears the carry, six times with the text
    # unchanged -> the finding arrived at the top of the compose 6 times in 6 turns. The same loop in softer
    # clothes. One claim at one head is carried once per stretch of his.
    from divineos.hooks import stop_carry

    hs, _ = _wire(monkeypatch, tmp_path, "#722 waits on Aletheia.")
    _stretch(monkeypatch, "his-message-1")
    arrivals = 0
    for _ in range(6):
        hs.waiting_claim_surface({})
        arrivals += len(stop_carry.pending())
        stop_carry.clear()
    assert arrivals == 1


def test_when_he_speaks_again_the_same_unsettled_claim_is_carried_afresh(monkeypatch, tmp_path):
    from divineos.hooks import stop_carry

    hs, _ = _wire(monkeypatch, tmp_path, "#722 waits on Aletheia.")
    _stretch(monkeypatch, "his-message-1")
    hs.waiting_claim_surface({})
    stop_carry.clear()
    _stretch(monkeypatch, "his-message-2")
    hs.waiting_claim_surface({})
    assert len(stop_carry.pending()) == 1


def test_a_changed_head_in_the_same_stretch_is_a_new_finding(monkeypatch, tmp_path):
    from divineos.core import waiting_claim
    from divineos.hooks import stop_carry

    hs, _ = _wire(monkeypatch, tmp_path, "#722 waits on Aletheia.")
    _stretch(monkeypatch, "his-message-1")
    hs.waiting_claim_surface({})
    stop_carry.clear()
    moved = {722: ("OPEN", "a" * 40)}
    monkeypatch.setattr(waiting_claim, "real_head_of", heads(moved))
    hs.waiting_claim_surface({})
    assert len(stop_carry.pending()) == 1


def test_when_the_stretch_cannot_be_read_it_still_carries_once_while_unread(monkeypatch, tmp_path):
    from divineos.hooks import stop_carry

    hs, _ = _wire(monkeypatch, tmp_path, "#722 waits on Aletheia.")
    _stretch(monkeypatch, "")
    for _ in range(3):
        hs.waiting_claim_surface({})
    assert len(stop_carry.pending()) == 1
    stop_carry.clear()
    hs.waiting_claim_surface({})
    assert len(stop_carry.pending()) == 1


def _line(kind: str, uuid: str, text: str) -> str:
    import json

    if kind == "user":
        return json.dumps(
            {"type": "user", "uuid": uuid, "message": {"role": "user", "content": text}}
        )
    return json.dumps(
        {
            "type": "assistant",
            "uuid": uuid,
            "message": {"role": "assistant", "content": [{"type": "text", "text": text}]},
        }
    )


def test_the_stretch_key_is_read_from_a_real_transcript_and_changes_when_he_speaks(tmp_path):
    # The tests above stand in for this function; this one runs the real thing on a real file (Breaker).
    from divineos.core import hook_surfaces as hs

    path = tmp_path / "t.jsonl"
    path.write_text(
        "\n".join(
            [
                _line("user", "his-1", "first thing he said"),
                _line("assistant", "mine-1", "#722 waits on Aletheia."),
                _line("assistant", "mine-2", "more from me"),
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    assert hs._his_last_record_key({"transcript_path": str(path)}) == "his-1"
    with path.open("a", encoding="utf-8") as f:
        f.write(_line("user", "his-2", "he spoke again") + "\n")
        f.write(_line("assistant", "mine-3", "ok") + "\n")
    hs._TRANSCRIPT_MEMO.clear()
    assert hs._his_last_record_key({"transcript_path": str(path)}) == "his-2"


def test_the_stretch_key_is_empty_when_there_is_no_transcript_to_read(tmp_path):
    from divineos.core import hook_surfaces as hs

    assert hs._his_last_record_key({}) == ""
    assert hs._his_last_record_key({"transcript_path": str(tmp_path / "missing.jsonl")}) == ""


def test_a_different_claim_is_carried_as_well(monkeypatch, tmp_path):
    from divineos.hooks import stop_carry

    hs, _ = _wire(monkeypatch, tmp_path, "#722 waits on Aletheia.")
    hs.waiting_claim_surface({})
    from divineos.core import hook_surfaces

    monkeypatch.setattr(
        hook_surfaces, "_last_assistant_text", lambda payload: "#701 is waiting for Aletheia."
    )
    hs.waiting_claim_surface({})
    assert len(stop_carry.pending()) == 2


def test_an_unreadable_head_is_still_could_not_run_and_carries_nothing(monkeypatch, tmp_path):
    from divineos.hooks import stop_carry

    hs, _ = _wire(monkeypatch, tmp_path, "#722 waits on Aletheia.", table={})
    out = hs.waiting_claim_surface({})
    assert out.state == "could-not-run" and not out.refused
    assert stop_carry.pending() == []


def test_if_the_finding_cannot_be_written_the_surface_falls_back_to_refusing(monkeypatch, tmp_path):
    # The last resort, and the only time this gate may refuse: a correction that vanished is worse than a reply
    # he reads twice (stop_carry.carry_or_block).
    from divineos.core import hook_surfaces as hs
    from divineos.core import landing_status, waiting_claim

    blocker = tmp_path / "not_a_folder"
    blocker.write_text("x", encoding="utf-8")
    monkeypatch.setenv("DIVINEOS_STOP_CARRY", str(blocker / "stop_carry.jsonl"))
    monkeypatch.setattr(hs, "_last_assistant_text", lambda payload: "#722 waits on Aletheia.")
    monkeypatch.setattr(waiting_claim, "real_head_of", heads(OPEN))
    monkeypatch.setattr(landing_status, "read_letters", lambda: {})
    out = hs.waiting_claim_surface({})
    assert out.refused and "722" in out.reason


def test_what_the_surface_carried_is_what_the_next_compose_reads_back(monkeypatch, tmp_path):
    # A carry nobody reads would pass every test above and fix nothing (Breaker).
    from divineos.hooks import stop_carry

    hs, _ = _wire(monkeypatch, tmp_path, "#722 waits on Aletheia.")
    hs.waiting_claim_surface({})
    composed = stop_carry.compose()
    assert "[waiting_claim]" in composed
    assert "#722 waits on Aletheia." in composed


def test_the_finding_is_gentle_not_a_shout():
    # Dad, 2026-12-13: every alarm should be gentle but firm. The old block opened in capitals.
    v = assess("#722 waits on Aletheia.", {}, heads(OPEN))
    block = render_block(v)
    assert not block.splitlines()[0].isupper()
    assert "#722 waits on Aletheia." in block


# ---- Aria's attack on #724 (2026-10-25): the seat prefix, the words she says, negations, proximity ------------------


def test_a_letter_from_the_other_seat_does_not_clear_my_claim_and_my_own_does():
    mine = {"aria-to-aletheia-2026-10-25-x.md": "#722 at 5b7be7f1c is ready for your read."}
    theirs = {"aether-to-aletheia-2026-10-25-x.md": "#722 at 5b7be7f1c is ready for your read."}
    assert assess("#722 waits on Aletheia.", mine, heads(OPEN), me="aria").missing == []
    assert [
        m.pr for m in assess("#722 waits on Aletheia.", theirs, heads(OPEN), me="aria").missing
    ] == [722]
    assert [
        m.pr for m in assess("#722 waits on Aletheia.", mine, heads(OPEN), me="aether").missing
    ] == [722]


def test_the_ways_the_other_seat_says_it_are_caught():
    for text in (
        "#722 still needs Aletheia's read.",
        "#722 needs Aletheia's confirm before it can merge.",
        "Aletheia reads the batch once it lands (#722).",
        "I will send Aletheia #722 once the checks pass.",
        "#722 is ready for her read, and Aletheia has the batch.",
    ):
        assert [m.pr for m in assess(text, {}, heads(OPEN)).missing] == [722], text


def test_a_negation_of_the_waiting_is_not_a_waiting_claim():
    for text in (
        "Aletheia is not waiting on #722, she confirmed it.",
        "#722 is no longer waiting on Aletheia.",
        "Nothing is waiting on Aletheia (#722 merged).",
    ):
        assert assess(text, {}, heads(OPEN)).missing == [], text


def test_the_number_and_the_head_must_sit_near_each_other_in_the_letter():
    far = "#722 is ready.\n" + ("x" * 200) + "\nan unrelated list: 5b7be7f1c, aaaaaaa"
    letters = {"aether-to-aletheia-2026-10-25-x.md": far}
    assert [m.pr for m in assess("#722 waits on Aletheia.", letters, heads(OPEN)).missing] == [722]
    near = {"aether-to-aletheia-2026-10-25-x.md": "#722 at 5b7be7f1c is ready."}
    assert assess("#722 waits on Aletheia.", near, heads(OPEN)).missing == []
