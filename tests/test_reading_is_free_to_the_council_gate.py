"""A command that only reads does not owe the council gate a walk.

The gravity scorer's substrate-write feature was a text pattern: `divineos`
followed by one of eight group names. A group name is not an act, so
`divineos prereg show X` and `divineos audit --help` were charged the same three
per-lens walks, filed log and game-walk as `divineos prereg assess`. The
reach doorman tells me to open a command with --help and this gate then refused
that step, so one gate stood in front of another gate's prescribed exit.

The repair asks the house's ONE read-only judge (`_is_readonly_divineos_verb`,
registry-aware) and adds the one thing it does not know, that --help writes
nothing. It deliberately does not keep a second private list of read-only
subcommands: that would be the same fault as two transcript resolvers.

WHAT STAYS FIRING, each pinned: any clause whose verb is not one of the judge's;
a chain with one write in it; a lone word that spells a verb but is an argument
(`divineos learn status` records a lesson called "status"); a clause the judge
cannot read.
"""

from __future__ import annotations

import pytest

from divineos.core.gravity_classifier import score_substrate_modification


def _fired(command: str) -> list[str]:
    return list(score_substrate_modification("Bash", (), command).fired_features)


def _write_cli(command: str) -> bool:
    return "substrate-write-cli" in _fired(command)


class TestReadsAreFree:
    @pytest.mark.parametrize(
        "command",
        [
            "divineos prereg show prereg-e7ef365204b7",
            "divineos prereg list",
            "divineos prereg summary",
            "divineos audit list",
            "divineos audit show find-123",
            "divineos audit summary",
            "divineos compass-ops history",
            "divineos compass-ops summary",
            "divineos journal list",
        ],
    )
    def test_a_read_only_verb_does_not_fire(self, command):
        assert not _write_cli(command)

    @pytest.mark.parametrize(
        "command",
        [
            "divineos audit --help",
            "divineos prereg --help",
            "divineos journal --help",
            "divineos prereg file --help",
            "divineos audit submit-round --help",
            "divineos learn --help",
        ],
    )
    def test_help_never_fires_because_help_writes_nothing(self, command):
        assert not _write_cli(command)

    def test_a_directory_change_in_front_does_not_change_the_answer(self):
        assert not _write_cli('cd "C:/some dir" && divineos prereg show prereg-abc')


class TestWritesStillFire:
    """CONTROLS in the other direction. A check that says free to everything
    passes every test above, so these are what make those mean something."""

    @pytest.mark.parametrize(
        "command",
        [
            "divineos prereg assess prereg-abc --outcome FAILED --actor aether",
            "divineos prereg file mech --claim a --success b --falsifier c",
            "divineos audit submit-round focus --actor aletheia",
            "divineos audit resolve find-1 --status RESOLVED",
            "divineos journal save entry",
            "divineos compass-ops observe honesty -p 0.1 -e evidence",
            'divineos learn "a real lesson here"',
            'divineos decide "what" --why "because"',
            'divineos claim "a statement" --tier 3',
            "divineos feel -v 0.5 -a 0.5 --dom 0.5 -d desc",
        ],
    )
    def test_a_writing_command_still_fires(self, command):
        assert _write_cli(command)

    def test_a_lone_word_that_spells_a_verb_is_an_argument_not_an_act(self):
        """The trap the judge's own docstring found: `divineos learn status`
        records a lesson whose whole text is 'status'."""
        assert _write_cli("divineos learn status")
        assert _write_cli("divineos claim summary")

    def test_a_read_chained_to_a_write_fires(self):
        assert _write_cli(
            "divineos prereg show prereg-abc && divineos prereg assess prereg-abc --outcome SUCCESS"
        )

    def test_a_write_chained_to_a_read_fires(self):
        assert _write_cli('divineos learn "x y z" ; divineos prereg show prereg-abc')

    def test_help_text_inside_a_quoted_argument_is_not_a_help_flag(self):
        assert _write_cli('divineos learn "run it with --help to see"')

    def test_a_clause_the_judge_cannot_read_fires(self):
        """Unbalanced quote: cannot read it, so it is not free."""
        assert _write_cli('divineos prereg show "unterminated')


class TestAriaFoundTwoWritesThatGotThrough:
    """Aria attacked the first version cold (2026-10-08) and two writes passed.

    1. A write NESTED inside a read: the clause class ran past `$(` and a
       backtick to the end of the line, so the first match (a read) swallowed the
       nested command and it was never examined.
    2. The help word as an option's VALUE: click takes the next token as the value
       even when it looks like a flag, so `learn --content --help` records a
       lesson whose text is "--help". The help word only clears a clause when it
       is itself an option, i.e. when the token before it is not an option.
    """

    @pytest.mark.parametrize(
        "command",
        [
            "divineos prereg show $(divineos prereg assess abc --outcome FAILED)",
            "divineos journal list `divineos journal save x`",
            "divineos audit list $(divineos learn lesson-text-here)",
            "divineos prereg show X && echo $(divineos decide what)",
        ],
    )
    def test_a_write_nested_inside_a_read_fires(self, command):
        assert _write_cli(command)

    @pytest.mark.parametrize(
        "command",
        [
            "divineos prereg show $(echo prereg-abc)",
            "divineos audit list `echo round-1`",
        ],
    )
    def test_a_read_with_a_harmless_substitution_still_passes(self, command):
        """CONTROL: stopping the clause at a substitution must not make every
        substitution fire."""
        assert not _write_cli(command)

    @pytest.mark.parametrize(
        "command",
        [
            "divineos learn --content --help",
            "divineos learn -c --help",
            "divineos decide --why --help",
            "divineos learn -- --help",
        ],
    )
    def test_help_as_an_options_value_is_a_write(self, command):
        assert _write_cli(command)

    @pytest.mark.parametrize(
        "command",
        [
            "divineos audit --help",
            "divineos audit list --help",
            "divineos prereg file --help",
            'divineos learn "some text" --help',
        ],
    )
    def test_help_after_a_command_or_a_positional_still_clears(self, command):
        """CONTROL: the real help calls are unchanged."""
        assert not _write_cli(command)


class TestTheScorerAndTheJudgeAgree:
    """One judge, not two. If the pre-tool gate's judge changes its mind, this
    follows because it asks that judge, and this test says so out loud."""

    def test_every_read_verb_the_judge_accepts_is_free_for_a_real_group(self):
        from divineos.hooks.pre_tool_use_gate import _READONLY_VERBS, _is_readonly_divineos_verb

        for verb in sorted(_READONLY_VERBS):
            line = f"divineos prereg {verb}"
            judged = _is_readonly_divineos_verb(line)
            assert judged == (not _write_cli(line)), (
                f"the judge says {judged} for {line!r} but the gate disagrees"
            )

    def test_the_commands_named_in_these_tests_are_real(self):
        """No ghosts: a renamed command would leave a test passing on nothing."""
        import click

        from divineos.cli import cli

        ctx = click.Context(cli)
        for group, sub in [
            ("prereg", "show"),
            ("prereg", "list"),
            ("prereg", "summary"),
            ("audit", "list"),
            ("audit", "show"),
            ("audit", "summary"),
            ("compass-ops", "history"),
            ("compass-ops", "summary"),
            ("journal", "list"),
        ]:
            group_cmd = cli.get_command(ctx, group)
            assert isinstance(group_cmd, click.Group), group
            assert sub in group_cmd.list_commands(click.Context(group_cmd)), f"{group} {sub}"
