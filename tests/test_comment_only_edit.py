"""A comment-only Python edit does not owe the council gate a fresh walk.

Tonight a one-line explanation beside one return, in a checker already walked,
filed, built and tested, was charged the same three per-lens walks, filed log and
game-walk as the rewrite before it. The gate scores WHERE an edit lands and
never WHAT it changes, and the scorer cannot be taught otherwise because it is
handed only paths. The content is in the tool input.

The rule: a Python edit is comment-only when the tokens of the old and new text
are identical once comments are set aside. The tokenizer proves it; nothing a
comment says changes what code does.

WHERE IT MUST NOT BECOME A HOLE, each pinned below:
  - comments that DO something (noqa, fail-soft, both-empty, AGENT_RUNTIME,
    type: ignore ...) silence or satisfy checks, so they keep owing a walk;
  - a docstring is a string, not a comment;
  - a hash inside a string literal is not a comment;
  - Write replaces a file whole, and non-Python files have no tokenizer here;
  - a fragment the tokenizer cannot read is NOT comment-only (the unreadable
    side keeps the gate shut).
"""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

import pytest

from tests._bash_resolver import bash_executable

from divineos.core.council_required.comment_only_edit import is_comment_only_edit

REPO_ROOT = Path(__file__).resolve().parents[1]
HOOK = REPO_ROOT / ".claude" / "hooks" / "check-council-required.sh"
PATH = "scripts/check_example.py"


def _edit(old: str, new: str, path: str = PATH) -> dict:
    return {"file_path": path, "old_string": old, "new_string": new}


def _yes(old: str, new: str, path: str = PATH) -> bool:
    return is_comment_only_edit("Edit", _edit(old, new, path))


class TestWhatCountsAsCommentOnly:
    def test_a_trailing_comment_added_to_a_line_of_code(self):
        assert _yes(
            "    return None\n", "    return None  # the caller prints which count failed\n"
        )

    def test_a_whole_line_comment_added_above_code(self):
        assert _yes("x = 1\n", "# why x is one\nx = 1\n")

    def test_the_words_of_an_existing_comment_changed(self):
        assert _yes("x = 1  # old words\n", "x = 1  # better words\n")

    def test_a_comment_removed(self):
        assert _yes("x = 1  # no longer true\n", "x = 1\n")

    def test_blank_lines_added_around_code(self):
        assert _yes("a = 1\nb = 2\n", "a = 1\n\n\nb = 2\n")

    def test_an_indented_fragment_inside_a_function(self):
        old = "        if name in names:\n            return len(names)\n"
        new = "        if name in names:\n            # the length is the claim\n            return len(names)\n"
        assert _yes(old, new)


class TestACodeChangeIsNeverComment:
    """CONTROLS in the other direction. A check that says yes to everything
    passes every test above, so these are what make those mean something."""

    def test_a_changed_token(self):
        assert not _yes("x = 1\n", "x = 2\n")

    def test_a_comment_added_alongside_a_code_change(self):
        assert not _yes("x = 1\n", "x = 2  # was one\n")

    def test_a_new_statement(self):
        assert not _yes("x = 1\n", "x = 1\ny = 2\n")

    def test_a_renamed_name(self):
        assert not _yes("def f():\n    return 1\n", "def g():\n    return 1\n")

    def test_a_docstring_is_a_string_not_a_comment(self):
        old = 'def f():\n    """Old words."""\n    return 1\n'
        new = 'def f():\n    """New words."""\n    return 1\n'
        assert not _yes(old, new)

    def test_a_hash_inside_a_string_literal_is_not_a_comment(self):
        assert not _yes('x = "y"\n', 'x = "# y"\n')

    def test_code_commented_out_is_a_code_change(self):
        assert not _yes("x = 1\ny = 2\n", "x = 1\n# y = 2\n")


class TestACommentThatDoesSomethingStillOwesAWalk:
    """These comments are read by other machines in this house. Adding one is
    the act of silencing or satisfying a check, which is what a walk is for."""

    @pytest.mark.parametrize(
        "comment",
        [
            "# noqa: BLE001",
            "# fail-soft: swallowing a missing library runs toward strictness",
            "# both-empty: unreadable and not-a-literal mean the same",
            "# type: ignore[arg-type]",
            "# fmt: skip",
            "# AGENT_RUNTIME",
            "# pragma: no cover",
            "# nosec B101",
            "# RETIRED-RULE-OK",
            "# shellcheck disable=SC2034",
        ],
    )
    def test_a_directive_comment_is_refused(self, comment):
        assert not _yes("x = 1\n", f"x = 1  {comment}\n")

    def test_a_tag_then_colon_shape_is_refused_even_if_not_on_the_list(self):
        """The list is the weak direction: a new marker will appear. The shape
        of one (a tag, then a colon, at the start of a comment) is the guard."""
        assert not _yes("x = 1\n", "x = 1  # brand-new-switch: on\n")

    def test_a_directive_already_there_and_untouched_is_fine(self):
        old = "x = 1  # noqa: E501\ny = 2\n"
        new = "x = 1  # noqa: E501\n# explains y\ny = 2\n"
        assert _yes(old, new)

    def test_changing_a_directive_comment_is_refused(self):
        assert not _yes("x = 1  # noqa: E501\n", "x = 1  # noqa: BLE001\n")

    def test_moving_a_directive_to_another_line_is_refused(self):
        """Every token is identical, so only the position comparison sees it,
        and which line a noqa governs is the whole of what it does."""
        old = "a = long_call()  # noqa: E501\nb = 2\n"
        new = "a = long_call()\nb = 2  # noqa: E501\n"
        assert not _yes(old, new)

    def test_removing_a_directive_comment_is_refused(self):
        """Removing a silencer re-arms a check; nobody has walked that."""
        assert not _yes("x = 1  # noqa: E501\n", "x = 1\n")

    def test_prose_that_merely_mentions_the_word_is_a_known_cost(self):
        """Prose containing a directive word is refused. That is a false
        refusal, cheap and loud, and chosen over a quiet false pass."""
        assert not _yes("x = 1\n", "x = 1  # we do not use noqa here\n")


class TestOnlyTheEditShapesTheProofCovers:
    def test_write_is_never_exempt(self):
        assert not is_comment_only_edit(
            "Write", {"file_path": PATH, "content": "# a comment\nx = 1\n"}
        )

    def test_a_shell_hook_is_never_exempt(self):
        assert not _yes("echo a\n", "# note\necho a\n", ".claude/hooks/x.sh")

    def test_a_markdown_file_is_never_exempt(self):
        assert not _yes("text\n", "# heading\ntext\n", "docs/x.md")

    def test_no_file_path_is_never_exempt(self):
        assert not is_comment_only_edit("Edit", {"old_string": "x\n", "new_string": "# c\nx\n"})

    def test_an_unreadable_fragment_is_not_comment_only(self):
        assert not _yes("x = (1,\n", "x = (1,  # open paren\n")

    def test_a_missing_old_or_new_string_is_not_comment_only(self):
        assert not is_comment_only_edit("Edit", {"file_path": PATH, "old_string": "x = 1\n"})

    def test_non_string_input_is_not_comment_only(self):
        assert not is_comment_only_edit(
            "Edit", {"file_path": PATH, "old_string": 1, "new_string": 2}
        )

    def test_a_bash_call_is_never_exempt(self):
        assert not is_comment_only_edit("Bash", {"command": "echo hi"})


class TestMultiEdit:
    def test_every_edit_comment_only_passes(self):
        edits = [
            {"old_string": "a = 1\n", "new_string": "a = 1  # one\n"},
            {"old_string": "b = 2\n", "new_string": "# two\nb = 2\n"},
        ]
        assert is_comment_only_edit("MultiEdit", {"file_path": PATH, "edits": edits})

    def test_one_code_change_among_comments_fails_the_whole_call(self):
        edits = [
            {"old_string": "a = 1\n", "new_string": "a = 1  # one\n"},
            {"old_string": "b = 2\n", "new_string": "b = 3\n"},
        ]
        assert not is_comment_only_edit("MultiEdit", {"file_path": PATH, "edits": edits})

    def test_an_empty_edit_list_is_not_exempt(self):
        """all() of nothing is True; an empty call is not a comment-only call."""
        assert not is_comment_only_edit("MultiEdit", {"file_path": PATH, "edits": []})


BASH = bash_executable()


@pytest.mark.skipif(BASH is None, reason="needs a bash that runs, to run the hook itself")
class TestTheRealHookEndToEnd:
    """The plug fits. The function above can be right and the hook still never
    call it, which is the dark-mechanism failure this house keeps finding.

    A path that cannot have artifacts filed against it: no council record, no
    game-walk, so a refused edit is refused for exactly the reason under test.
    """

    PROBE = "scripts/check_zz_comment_probe_not_a_real_file.py"

    def _run(self, tool_input: dict, tmp_path: Path, tool_name: str = "Edit"):
        env = dict(os.environ, DIVINEOS_HOME=str(tmp_path))
        payload = json.dumps({"tool_name": tool_name, "tool_input": tool_input})
        return subprocess.run(
            [BASH, str(HOOK)],
            input=payload,
            capture_output=True,
            text=True,
            cwd=REPO_ROOT,
            env=env,
            timeout=120,
        )

    def test_a_code_edit_on_a_guardrail_path_is_still_refused(self, tmp_path):
        """CONTROL: proves this path really does owe artifacts, so the pass
        below is the exemption and not a gate that was never going to fire."""
        result = self._run(_edit("x = 1\n", "x = 2\n", self.PROBE), tmp_path)
        assert result.returncode == 2, result.stderr

    def test_a_comment_only_edit_on_the_same_path_passes(self, tmp_path):
        result = self._run(_edit("x = 1\n", "x = 1  # explains x\n", self.PROBE), tmp_path)
        assert result.returncode == 0, result.stderr
        assert "comment-only" in result.stderr

    def test_a_directive_comment_on_the_same_path_is_refused(self, tmp_path):
        result = self._run(_edit("x = 1\n", "x = 1  # noqa: E501\n", self.PROBE), tmp_path)
        assert result.returncode == 2, result.stderr

    def test_the_exemption_leaves_a_line_in_a_log(self, tmp_path):
        self._run(_edit("x = 1\n", "x = 1  # explains x\n", self.PROBE), tmp_path)
        log = tmp_path / "comment_only_edit_passthrough.log"
        assert log.exists() and self.PROBE in log.read_text(encoding="utf-8")
