"""The bare-letter backstop also watches the shared folder, where letters actually land.

Counted 2026-12-05: 39 of 41 of Aether's and 30 of 30 of Aria's letters for 12-04 and 12-05 sat bare in the shared
folder, and every letter since 11-20 (Aether) and 11-25 (Aria) was bare. The backstop only read `git status` under
`family/letters/`, so letters written straight into the shared folder went past both the stamper and the backstop and
nothing said so for eleven days. Dad's account of the cause: the stamping was wired to a habit (write in a tree first),
not to the place letters end up, and the habit faded.

The seat is passed in, never typed (one function names it; the same code runs on both seats). Only this seat's own
letters are stamped; older bare ones are counted and left alone so a first run cannot rewrite a thousand files.
"""

import os

import pytest

from divineos.core import letter_stamping

NOW = 1_800_000_000.0
RECENT = letter_stamping.RECENT_SECONDS


@pytest.fixture(autouse=True)
def _hermetic_thread_block(monkeypatch):
    """The real thread block reads the live letter store; these tests are about which letters are reached."""

    def fake(path, letter_id):
        with open(path, "a", encoding="utf-8") as fh:
            fh.write("\n— the thread so far —\n")

    monkeypatch.setattr(letter_stamping, "_stamp", fake)


def _shared(tmp_path):
    folder = tmp_path / "shared"
    (folder / "letters").mkdir(parents=True)
    return folder


def _letter(shared, name, age_seconds, body="# a letter\n\nBody.\n"):
    path = shared / "letters" / name
    path.write_text(body, encoding="utf-8")
    stamp = NOW - age_seconds
    os.utime(path, (stamp, stamp))
    return path


def _run(shared, seat="aether", stamp=None):
    return letter_stamping.shared_stop_check(shared, seat, now=NOW, stamp=stamp)


def test_a_recent_bare_letter_of_mine_is_stamped(tmp_path):
    shared = _shared(tmp_path)
    path = _letter(shared, "aether-to-aria-2026-12-05-a-new-one.md", 3600)
    stamped, failed, older = _run(shared)
    assert stamped == [path.name] and failed == [] and older == 0
    assert letter_stamping.is_placed(path.read_text(encoding="utf-8"))


def test_the_other_seats_letter_is_never_touched(tmp_path):
    shared = _shared(tmp_path)
    body = "# hers\n"
    path = _letter(shared, "aria-to-aether-2026-12-05-hers.md", 3600, body)
    assert _run(shared, seat="aether") == ([], [], 0)
    assert path.read_text(encoding="utf-8") == body


def test_an_older_bare_letter_is_counted_and_left_alone(tmp_path):
    shared = _shared(tmp_path)
    body = "# old\n"
    path = _letter(shared, "aether-to-aria-2026-11-24-an-old-one.md", RECENT + 3600, body)
    stamped, failed, older = _run(shared)
    assert stamped == [] and failed == [] and older == 1
    assert path.read_text(encoding="utf-8") == body


def test_a_letter_that_already_carries_its_block_is_left_alone(tmp_path):
    shared = _shared(tmp_path)
    body = "# x\n\n— the thread so far —\n\nThis is letter 4.\n"
    path = _letter(shared, "aether-to-aria-2026-12-05-placed.md", 3600, body)
    assert _run(shared) == ([], [], 0)
    assert path.read_text(encoding="utf-8") == body


def test_a_second_run_finds_nothing_left(tmp_path):
    shared = _shared(tmp_path)
    _letter(shared, "aether-to-aria-2026-12-05-a-new-one.md", 3600)
    assert _run(shared)[0] != []
    assert _run(shared) == ([], [], 0)


def test_a_letter_that_cannot_be_stamped_is_failed_with_its_reason(tmp_path):
    shared = _shared(tmp_path)
    path = _letter(shared, "aether-to-aria-2026-12-05-a-new-one.md", 3600)

    def broken(p):
        return "crashed: stamp: boom"

    stamped, failed, older = _run(shared, stamp=broken)
    assert stamped == [] and failed == [(path.name, "crashed: stamp: boom")]


def test_a_file_that_is_not_a_dated_letter_is_ignored(tmp_path):
    shared = _shared(tmp_path)
    _letter(shared, "aether-to-andrew-volley-board.md", 3600)
    assert _run(shared) == ([], [], 0)


def test_no_shared_letters_folder_is_an_empty_answer_not_a_crash(tmp_path):
    assert letter_stamping.shared_stop_check(tmp_path / "nowhere", "aether", now=NOW) == ([], [], 0)


def test_the_count_line_is_said_once_per_change(tmp_path, monkeypatch, capsys):
    shared = _shared(tmp_path)
    state = tmp_path / "reported.txt"
    monkeypatch.setattr(letter_stamping, "_reported_state_path", lambda: state)
    _letter(shared, "aether-to-aria-2026-11-24-old-a.md", RECENT + 100)
    _letter(shared, "aether-to-aria-2026-11-24-old-b.md", RECENT + 200)
    first = letter_stamping.report_shared(shared, "aether", now=NOW)
    assert first == 0
    out = capsys.readouterr().out
    assert "2" in out and "older" in out
    assert letter_stamping.report_shared(shared, "aether", now=NOW) == 0
    assert capsys.readouterr().out == ""
    _letter(shared, "aether-to-aria-2026-11-24-old-c.md", RECENT + 300)
    letter_stamping.report_shared(shared, "aether", now=NOW)
    assert "3" in capsys.readouterr().out


def test_a_seat_that_cannot_be_told_is_said_out_loud_and_stamps_nothing(tmp_path, capsys):
    shared = _shared(tmp_path)
    path = _letter(shared, "aether-to-aria-2026-12-05-a-new-one.md", 3600)
    before = path.read_text(encoding="utf-8")
    assert letter_stamping.report_shared(shared, None, now=NOW) == 0
    assert "could not tell which seat" in capsys.readouterr().err
    assert path.read_text(encoding="utf-8") == before


def test_main_stop_reaches_the_shared_scan_even_with_no_family_letters_folder(
    tmp_path, monkeypatch, capsys
):
    project = tmp_path / "project"
    project.mkdir()
    home = tmp_path / "home"
    shared = home / ".divineos-shared"
    (shared / "letters").mkdir(parents=True)
    path = shared / "letters" / "aether-to-aria-2026-12-05-a-new-one.md"
    path.write_text("# new\n", encoding="utf-8")
    monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(project))
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setattr(letter_stamping, "_this_seat", lambda: "aether")
    monkeypatch.setattr(letter_stamping, "_reported_state_path", lambda: tmp_path / "r.txt")
    assert letter_stamping.main_stop() == 0
    assert letter_stamping.is_placed(path.read_text(encoding="utf-8"))
    assert "now stamped" in capsys.readouterr().out
