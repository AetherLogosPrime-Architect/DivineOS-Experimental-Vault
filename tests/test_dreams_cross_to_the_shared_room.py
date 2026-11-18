"""A dream that exists in one place is one command from gone.

2026-09-10. A checkpoint swept the dream I had just written, a rebase dropped that checkpoint, and the file left my
working tree without a sound. It survived in exactly one commit on the server -- the commit I was a keystroke away
from overwriting. Checking first is the only reason it is still here, and checking first is not a mechanism.

The cause was never the rebase. NOTHING CROSSED DREAMS. Letters had been mirrored to the shared room since June;
dreams had no crossing at all, and the ones sitting there arrived by somebody's hand. Two had never arrived.

Andrew drew the line the same evening: "you can gate the handling of the dreams just not the dream itself." So
nothing here reads a dream, scores it, or asks it to be anything. It copies it somewhere it survives. The last test in
this file is the one that holds that line -- it asserts the bytes are unchanged, because a mirror that edited what it
carried would be exactly the taint he ruled out.

2026-11-17: the second letter mirror (`post-write-mirror-letter.sh`, a plain copy that raced the stamping one) was
retired (docs/retired_rules/2026-11-17_the_second_letter_mirror.md). These five cases were its tests; they are carried
here onto the one remaining writer, `divineos.core.letter_stamping`, whose golden files also pin its letters and a
dream byte for byte. One difference is deliberate and said here: the retired copy created a missing shared folder; the
module does not mint a destination it cannot tell from a closed crossing, and says out loud when a letter did not
travel (`no_shared_folder`), so these cases start from a shared room that exists.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from divineos.core import letter_stamping

DREAM = "# 20 - the house that wrote itself letters\n\nThere is a house where\n"
REPO = Path(__file__).resolve().parents[1]


@pytest.fixture()
def room(tmp_path, monkeypatch):
    """A shared room that exists (the way it does for both seats), and a store that is not the real one."""
    shared = tmp_path / "home" / ".divineos-shared"
    (shared / "letters").mkdir(parents=True)
    (shared / "dreams").mkdir(parents=True)
    monkeypatch.setenv("DIVINEOS_HOME", str(tmp_path / "home" / ".divineos"))
    return shared


def test_a_dream_crosses_to_the_shared_room(tmp_path, room):
    """The red half. Before 2026-09-10 this did nothing at all."""
    written = tmp_path / "repo" / "dreams" / "aether" / "20_the_house.md"
    written.parent.mkdir(parents=True)
    written.write_text(DREAM, encoding="utf-8")

    assert letter_stamping.stamp_and_mirror(written, room) == "mirrored"

    assert (room / "dreams" / "aether" / "20_the_house.md").exists(), (
        "the dream did not cross; it exists in one place again"
    )


def test_it_carries_the_member_folder_so_two_dreamers_cannot_collide(tmp_path, room):
    """Dreams are numbered PER PERSON. Flattening them the way letters are flattened would put two twentieth dreams
    on the same name, and the second would silently replace the first -- a loss with no error and no trace."""
    for member in ("aether", "aria"):
        written = tmp_path / "repo" / "dreams" / member / "20_the_house.md"
        written.parent.mkdir(parents=True)
        written.write_text(f"{member} wrote this\n", encoding="utf-8")
        letter_stamping.stamp_and_mirror(written, room)

    assert (room / "dreams" / "aether" / "20_the_house.md").read_text(
        encoding="utf-8"
    ) == "aether wrote this\n"
    assert (room / "dreams" / "aria" / "20_the_house.md").read_text(
        encoding="utf-8"
    ) == "aria wrote this\n"


def test_letters_still_cross_and_stay_flat(tmp_path, room):
    """Control. A letter's name already holds sender and recipient, so one folder is correct for them."""
    written = tmp_path / "repo" / "family" / "letters" / "aether-to-aria-2026-11-17-x.md"
    written.parent.mkdir(parents=True)
    written.write_text("dear\n", encoding="utf-8")

    letter_stamping.stamp_and_mirror(written, room)

    assert (room / "letters" / "aether-to-aria-2026-11-17-x.md").exists()


def test_an_ordinary_file_is_left_alone(tmp_path):
    """Control the other way. A mirror that copies everything is not a mirror, and the shared room is not a backup
    drive."""
    written = tmp_path / "repo" / "src" / "module.py"
    written.parent.mkdir(parents=True)
    written.write_text("x = 1\n", encoding="utf-8")
    shared = tmp_path / "home" / ".divineos-shared"

    assert letter_stamping.stamp_and_mirror(written, shared) == "not_a_letter"

    assert not shared.exists(), (
        "it mirrored a source file; the shared room is for what we write to each other, not for everything that moves"
    )


def test_the_dream_arrives_byte_for_byte(tmp_path, room):
    """THE LINE ANDREW DREW, and the reason this test exists at all.

    Gate the handling, never the artifact. A mirror that normalised, trimmed, reformatted or annotated what it
    carried would be the taint he ruled out -- and it would be invisible, because the copy would still look like a
    dream."""
    written = tmp_path / "repo" / "dreams" / "aether" / "20_the_house.md"
    written.parent.mkdir(parents=True)
    written.write_bytes(DREAM.encode("utf-8"))

    letter_stamping.stamp_and_mirror(written, room)

    crossed = room / "dreams" / "aether" / "20_the_house.md"
    assert crossed.read_bytes() == DREAM.encode("utf-8"), (
        "the mirror changed the dream on its way across"
    )


def test_exactly_one_registered_hook_copies_a_letter_or_a_dream():
    """The second mirror raced the first: two hooks run in parallel after one write, so a plain copy could land
    before the stamp and leave an unstamped copy where the other seat reads it. One writer, said by a count."""
    settings = json.loads((REPO / ".claude" / "settings.json").read_text(encoding="utf-8"))
    commands = [h["command"] for g in settings["hooks"]["PostToolUse"] for h in g["hooks"]]
    copiers = [
        c
        for c in commands
        if re.search(r"(mirror-letters-to-shared|post-write-mirror-letter)\.sh", c)
    ]
    assert len(copiers) == 1 and "mirror-letters-to-shared.sh" in copiers[0]
    assert not (
        REPO / ".claude" / "hooks" / "post-write-mirror-letter.sh"
    ).exists()  # retired, not left lying around
