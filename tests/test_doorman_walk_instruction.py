"""The doorman's walk instruction must match the real `walk` commands.

2026-09-27: the refusal said `walk apply <id> --lens L`; there is no --lens, and
eight applies copied from the door failed in a row.

2026-12-17: the door moved to `walk apply-file`, and this test went stale without
anyone noticing, because it split the text on the first "walk apply" (which is the
start of "walk apply-file") and then checked apply-file's flags against `apply`.
Each flag is now checked against the command it is written beside.
"""

import re

import pytest

from divineos.cli import cli
from divineos.core import work_item_doorman


def _walk_apply():
    return cli.commands["walk"].commands["apply"]


def _check_flags_against_their_own_commands(text):
    """Return the walk commands checked; raise if a flag is not that command's own."""
    checked = set()
    for piece in re.split(r"`|, then ", text):
        match = re.search(r"walk ([a-z][a-z-]*)", piece)
        if match is None:
            continue
        name = match.group(1)
        command = cli.commands["walk"].commands.get(name)
        assert command is not None, f"door names `walk {name}`, which is not a walk command"
        real = {o for p in command.params for o in getattr(p, "opts", [])}
        named = set(re.findall(r"--[\w-]+", piece))
        assert named <= real, (
            f"door names {sorted(named - real)} beside `walk {name}`, not its options"
        )
        checked.add(name)
    return checked


def test_every_flag_the_door_names_exists_on_the_command_it_is_beside():
    checked = _check_flags_against_their_own_commands(work_item_doorman._HOW["council walk"])
    assert {"open", "wear-all", "apply-file", "apply", "close"} <= checked


def test_the_check_has_teeth_a_wrong_flag_on_apply_file_is_named():
    text = work_item_doorman._HOW["council walk"]
    wrong = text.replace(
        "`divineos walk apply-file <id> --file <path> --close`",
        "`divineos walk apply-file <id> --lens L --close`",
    )
    assert wrong != text
    with pytest.raises(AssertionError) as caught:
        _check_flags_against_their_own_commands(wrong)
    assert "--lens" in str(caught.value) and "apply-file" in str(caught.value)


def test_the_lens_is_positional_as_the_door_says():
    args = [p.name for p in _walk_apply().params if not getattr(p, "opts", [""])[0].startswith("-")]
    assert args == ["walk_id", "lens"]
