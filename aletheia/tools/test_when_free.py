"""It goes when the machine is free, says why when it is not, and never waits on itself."""
import when_free as w

ROOM = f"free {12 * 1024 * 1024}"


def test_why_wait():
    assert w.why_wait(ROOM, 8, 1) == ""
    assert w.why_wait(f"{ROOM}\nproc 7 pytest --junitxml={w.UPLOAD_MARK}-x", 8, 1)
    assert w.why_wait(f"{ROOM}\nproc 1 python when_free.py -- x {w.UPLOAD_MARK}", 8, 1) == ""
    assert "GB free" in w.why_wait(f"free {3 * 1024 * 1024}", 8, 1)
    assert w.why_wait("", 8, 1) == "could not look at the machine"
