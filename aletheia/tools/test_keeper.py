"""The keeper rings a still seat, not a working one, and not twice in a row."""
import keeper


def test_when_a_seat_is_rung():
    assert keeper.due(8, None, 7, 15)
    assert not keeper.due(3, None, 7, 15)  # working
    assert not keeper.due(20, 5, 7, 15)  # rung five minutes ago
    assert keeper.due(20, 16, 7, 15)
    assert not keeper.due(None, None, 7, 15)  # could not look is not "stopped"


def test_the_night_shift_crosses_midnight():
    assert all(keeper.on_shift(h, 21, 6) for h in (21, 23, 0, 5))
    assert not any(keeper.on_shift(h, 21, 6) for h in (6, 12, 20))
    assert keeper.on_shift(10, 9, 17) and not keeper.on_shift(18, 9, 17)


def test_it_rings_only_when_he_is_away():
    now = 100_000
    assert keeper.he_is_away(0, now, now - 60)  # night, his set time
    assert not keeper.he_is_away(22, now, now - 3600)  # an hour ago: he is here
    assert keeper.he_is_away(22, now, now - 2 * 3600)
    assert not keeper.he_is_away(22, now, None)  # could not look


def test_a_ring_names_the_newest_list(tmp_path):
    assert keeper.work_list(tmp_path) == ""
    (tmp_path / "tonight_2026-12-24.md").write_text("a")
    (tmp_path / "tonight_2026-12-25.md").write_text("b")
    assert "tonight_2026-12-25.md" in keeper.work_list(tmp_path)


def test_on_a_day_he_asked_it_rings_while_he_is_here():
    # 2026-12-27: "you must make sure they continue to do so"
    now = 1_000_000.0
    assert keeper.should_ring_now(True, 10, now, now - 60)
    assert not keeper.should_ring_now(False, 10, now, now - 60)


def test_a_named_list_is_the_one_in_the_ring(tmp_path):
    assert "hook_queue.md" in keeper.work_list(tmp_path, "hook_queue.md")


def test_a_ring_is_really_accepted_by_the_letter_writer(tmp_path):
    # 2026-12-27: every ring since 12-25 was refused and only the pure functions were tested
    for name in ("Aether", "Aria"):
        path = keeper.ring(name, 12, "0915", letters_dir=tmp_path, list_name="hook_queue.md")
        assert path.is_file() and f"-to-{name.lower()}-" in path.name
        assert "hook_queue.md" in path.read_text(encoding="utf-8")


def test_a_ring_nobody_heard_is_noticed():
    # 2026-12-27: Aether's new window had no letter bell, so rings went nowhere
    assert keeper.unanswered(32, 15)
    assert not keeper.unanswered(8, 15)  # it moved after the ring, then went still again
    assert not keeper.unanswered(20, None)  # never rung


def test_a_ring_names_their_own_next_thing(tmp_path):
    # 2026-12-27: "carry on" was read, reported to Dad and dropped, every quarter hour
    (tmp_path / "next_for_aria.md").write_text("1. open the request\n", encoding="utf-8")
    assert "open the request" in keeper.next_item("Aria", tmp_path)
    assert "next thing" in keeper.next_item("Aether", tmp_path)


def test_a_stopped_job_sends_them_to_the_next_authorized_todo_not_to_rest():
    """Dad, 2026-12-28: thousands of todos already authorized, so he should never wake to nothing done."""
    text = " ".join(keeper.BODY.split())
    assert "take the next todo already authorized" in text
    assert "Only new builds wait for him" in text


def test_the_ring_never_asks_them_to_keep_anything_from_him():
    """2026-12-28: the ring said "do not tell him about this note" to keep his wait-hold from engaging. Aether
    would not, told him, and was right: a note that hides from him and steps round his hold is not mine to send."""
    text = " ".join(keeper.BODY.split()).lower()
    for phrase in ("do not tell him", "don't tell him", "without telling him", "keep this from him"):
        assert phrase not in text
    assert "nothing in this note is private from him" in text and "do not work around it" in text
