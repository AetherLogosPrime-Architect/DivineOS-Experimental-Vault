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
