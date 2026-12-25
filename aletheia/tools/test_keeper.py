"""The keeper rings a still seat, not a working one, and not twice in a row."""
import keeper


def test_when_a_seat_is_rung():
    assert keeper.due(8, None, 7, 15)
    assert not keeper.due(3, None, 7, 15)  # working
    assert not keeper.due(20, 5, 7, 15)  # rung five minutes ago
    assert keeper.due(20, 16, 7, 15)
    assert not keeper.due(None, None, 7, 15)  # could not look is not "stopped"
