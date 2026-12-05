"""A git push on the second line of a multi-line command is not seen by is_git_push_command (Aria, 2026-12-05,
for Aether's draft on the newline gap; walk-0992737abca4).

The shell treats a newline as a command separator, exactly as it treats ``;``. The push check's start pattern
knows ``&&``, ``;``, ``||`` and an opening bracket, but not a newline, so a push that sits on a later line
returns False. push_detection.py's header says a heredoc's text must NOT read as a push, which is the likely
reason a newline was left out (tests/test_push_detection.py already pins the unquoted case). So the cure is the
heredoc-aware path (strip_quoted_heredocs walks lines the way the shell does), not a regex change, and these
tests are written to survive either cure: they hold plain command strings, nothing about how a fix is built.

What this file does NOT establish: whether another matcher (the council push choke, the one-walk-before-push
doorman) or the git pre-push hook catches a second-line push anyway. Aether searched for callers of this
function and found only check-branch-on-push.sh and scripts/sibling_sweep.py; the rest is unread. This is a
finding about THIS function, not a proven way past every check.

Red now (strict xfail, so the suite stays green until the fix lands and this flips loudly): a push after
a newline, after ``cd x`` and a newline, after a blank line, after a Windows line ending, and after a heredoc
that has closed. Green now and required to stay green: the forms that already work (the controls that prove
the instrument is alive), a heredoc whose BODY holds the push words (quoted or not), push words inside a quoted
string that spans a newline, and a line continued by a backslash (that is one command, and the push words are
echo's arguments).
"""

import pytest

from divineos.core.push_detection import is_git_push_command

# ---------------------------------------------------------------- controls: alive, and must stay green


@pytest.mark.parametrize(
    "cmd",
    [
        "git push origin main",
        "echo a && git push origin main",
        "echo a; git push origin main",
    ],
)
def test_the_forms_that_already_work_are_seen(cmd):
    assert is_git_push_command(cmd) is True


@pytest.mark.parametrize(
    "cmd",
    [
        "cat <<'EOF'\ngit push origin main\nEOF",  # a quoted heredoc body is data
        "cat << EOF\ngit push origin main\nEOF",  # an unquoted one too (pinned in test_push_detection.py)
        'echo "line one\ngit push origin main"',  # push words inside a quoted string are data
        "echo a \\\ngit push origin main",  # a backslash-newline joins the lines: one echo command
        "echo a\ngit status",  # a later line that is not a push
    ],
)
def test_text_that_only_mentions_a_push_is_not_one(cmd):
    assert is_git_push_command(cmd) is False


# -------------------------------------------------------------------------------- the gap: red now


@pytest.mark.xfail(
    strict=True, reason="a newline is a command separator to the shell, not to the push check"
)
@pytest.mark.parametrize(
    "cmd",
    [
        "echo a\ngit push origin main",
        "cd x\ngit push origin main",
        "echo a\n\ngit push origin main",
        "echo a\r\ngit push origin main",
        "set -e\ngit push -u origin feature",
        "echo a\ngit -C repo push origin main",
        "cat <<'EOF'\nbody\nEOF\ngit push origin main",
    ],
)
def test_a_push_on_a_later_line_is_seen(cmd):
    assert is_git_push_command(cmd) is True
