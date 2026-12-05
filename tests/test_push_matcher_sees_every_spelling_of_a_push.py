"""Spellings of a git push that is_git_push_command does not see (Aria, 2026-12-05, for Aether's draft
the_push_matcher_asks_the_shared_command_position_reader; walk-dc1a9beb55cf).

The matcher's start pattern needs the word ``git`` right after a separator. A push written with an environment
assignment in front (``GIT_TRACE=1 git push``, and the house's own printed emergency form
``DIVINEOS_SUBSTRATE_BRANCH=1 git push``), with git's leading options (``git -c k=v push``, ``git --no-pager push``)
or behind a wrapper word (``command``, ``env``, ``sudo``, ``time``, ``nohup``, ``exec``) returns False. Shown on
Aria's seat with the module path printed and the controls below alive; six of the spellings were also shown by
Aether on a copy of the newline fix.

What this file does NOT establish: that the PreToolUse hook is blind to these end to end (only the function was
probed), nor whether the house's emergency form being unseen by this check was meant. It claims neither.

The tests hold plain command strings and no table of wrappers, so they survive either cure (widen the pattern, or
ask the shared reader in core/command_match.py). An unknown wrapper stays unseen and is named as unseen here; no
claim of completeness is made.

Red now (strict xfail, so the suite stays green until the fix lands, then each flips loudly). Green now and
required to stay green: the controls, which prove the instrument is alive and hold the false-positive line (text
that only MENTIONS a push, and the same wrappers in front of a command that is not a push).
"""

import pytest

from divineos.core.push_detection import is_git_push_command

# ---------------------------------------------------------------- controls: alive, and must stay green


@pytest.mark.parametrize(
    "cmd",
    [
        "git push origin main",
        "echo a && git push origin main",
        "git -C repo push origin main",
    ],
)
def test_the_forms_that_already_work_are_seen(cmd):
    assert is_git_push_command(cmd) is True


@pytest.mark.parametrize(
    "cmd",
    [
        "git status",
        "echo git push origin main",  # the word git is mentioned, not used
        "sudo echo git push origin main",  # a wrapper before a command that only mentions a push
        "env X=1 echo git push origin main",
        "FOO=1 echo hi",  # an assignment before a command that is not git
        "sudo git status",
        "env X=1 git status",
        "time git status",
        "git -c core.x=1 status",  # git's leading options before a command that is not push
        "git --no-pager log",
    ],
)
def test_text_that_is_not_a_push_stays_not_a_push(cmd):
    assert is_git_push_command(cmd) is False


# -------------------------------------------------------------------------------- the gap: red now


@pytest.mark.xfail(
    strict=True,
    reason="the matcher's start pattern needs the word git right after a separator",
)
@pytest.mark.parametrize(
    "cmd",
    [
        "GIT_TRACE=1 git push origin main",
        "DIVINEOS_SUBSTRATE_BRANCH=1 git push origin main",  # the house's own printed emergency form
        "git -c core.x=1 push origin main",
        "git --no-pager push origin main",
        "command git push origin main",
        "env X=1 git push origin main",
        "sudo git push origin main",
        "time git push origin main",
        "nohup git push origin main",
        "exec git push origin main",
    ],
)
def test_a_push_behind_an_assignment_an_option_or_a_wrapper_is_seen(cmd):
    assert is_git_push_command(cmd) is True


@pytest.mark.xfail(
    strict=True,
    reason="wrappers that take an argument: the cure has to know the argument, or the test must name it unseen",
)
@pytest.mark.parametrize(
    "cmd",
    [
        "sudo -u root git push origin main",
        "timeout 30 git push origin main",
    ],
)
def test_a_wrapper_that_takes_an_argument_is_seen(cmd):
    assert is_git_push_command(cmd) is True


@pytest.mark.xfail(
    strict=True,
    reason=(
        "nice is not in command_match's list of executors as far as Aether has read; if the cure leaves it "
        "unseen, replace this test with one that names nice -n 5 as an unknown wrapper that stays unseen"
    ),
)
def test_nice_with_an_argument_is_seen_or_named_unseen():
    assert is_git_push_command("nice -n 5 git push origin main") is True
