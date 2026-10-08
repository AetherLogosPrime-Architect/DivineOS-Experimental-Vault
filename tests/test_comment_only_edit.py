"""A comment-only Python edit does not owe the council gate a fresh walk.

Tonight a one-line explanation beside one return, in a checker already walked,
filed, built and tested, was charged the same three per-lens walks, filed log and
game-walk as the rewrite before it. The gate scores WHERE an edit lands and
never WHAT it changes, and the scorer cannot be taught otherwise because it is
handed only paths. The content is in the tool input.

The rule: an edit to a Python file is comment-only when the tokens of the WHOLE
FILE, before and after the edit is applied, are identical once comments are set
aside. The tokenizer proves it; nothing a comment says changes what code does.

THE UNIT IS THE FILE, NOT THE EDIT (Aria, within the hour). The first version
tokenized the old and new strings as fragments, and a fragment cut from inside a
string literal tokenizes as if it were code, so a hash character inside a URL, a
hex colour or a docstring line looked like a comment and was set aside. Four
meaning-changing edits got through. Whether a hash starts a comment depends on
what surrounds it, so only the whole file can answer.

WHERE IT MUST NOT BECOME A HOLE, each pinned below:
  - comments that DO something (noqa, fail-soft, both-empty, AGENT_RUNTIME,
    type: ignore ...) silence or satisfy checks, so they keep owing a walk;
  - a docstring is a string, not a comment;
  - a hash inside a string literal is not a comment, however the edit is cut;
  - Write replaces a file whole, and non-Python files have no tokenizer here;
  - anything the file read cannot settle (missing file, old text absent or
    ambiguous, tokenizer error) is NOT comment-only: the unreadable side keeps
    the gate shut;
  - an exemption whose audit line cannot be written is not granted.

THE ORACLE IS A DIFFERENT INSTRUMENT. The decision is made by the tokenizer, so
the property tests judge it with ast.dump of the two whole files, which does not
share the tokenizer's assumptions. One method confirming itself is one
confirmation.
"""

from __future__ import annotations

import ast
import json
import os
import random
import subprocess
import tempfile
from pathlib import Path

import pytest

from divineos.core.council_required.comment_only_edit import (
    SOURCE_TEXT_IS_DATA,
    exempt_and_record,
    is_comment_only_edit,
)
from tests._bash_resolver import bash_executable

REPO_ROOT = Path(__file__).resolve().parents[1]

# The calls by which one program reads another's SOURCE as text. Narrow on
# purpose and said so: a consumer that reads a .py path and hashes or greps it
# directly is not found by this.
_TEXT_READERS = ("getsource", "getsourcelines", "getsourcefile", "co_firstlineno")


def _reads_source_as_text(path: Path) -> bool:
    """True when the file USES one of the calls, not when it merely mentions it.

    Read from the syntax tree so a docstring or comment that names the call (this
    module's own, for one) is not mistaken for a consumer.
    """
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, SyntaxError):
        return False
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and node.attr in _TEXT_READERS:
            return True
        if isinstance(node, ast.Name) and node.id in _TEXT_READERS:
            return True
    return False


HOOK = REPO_ROOT / ".claude" / "hooks" / "check-council-required.sh"
PATH = "scripts/check_example.py"


def _write(directory: Path, name: str, text: str, newline: str | None = None) -> str:
    target = directory / name
    target.parent.mkdir(parents=True, exist_ok=True)
    with open(target, "w", encoding="utf-8", newline=newline) as handle:
        handle.write(text)
    return str(target)


def _verdict(
    file_text: str,
    old: str,
    new: str,
    name: str = "example.py",
    replace_all: bool = False,
    newline: str | None = None,
) -> bool:
    """Put file_text on disk, offer the edit old -> new, ask the exemption."""
    with tempfile.TemporaryDirectory() as tmp:
        path = _write(Path(tmp), name, file_text, newline=newline)
        tool_input = {"file_path": path, "old_string": old, "new_string": new}
        if replace_all:
            tool_input["replace_all"] = True
        return is_comment_only_edit("Edit", tool_input)


def _yes(old: str, new: str, name: str = "example.py") -> bool:
    """The whole file IS the old text, so the edit replaces all of it."""
    return _verdict(old, old, new, name=name)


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

    def test_a_small_piece_of_a_larger_file(self):
        """The ordinary shape of an Edit: the smallest unique piece of text."""
        source = "def f(a, b):\n    total = a + b  # old note\n    return total\n"
        assert _verdict(source, "# old note", "# new note")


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

    def test_a_reindent_is_a_code_change(self):
        assert not _yes("if a:\n    b = 1\n", "if a:\n        b = 1\n")


class TestTheWholeFileIsTheUnit:
    """Aria's four finds, each of which the fragment reading let through.

    Every one changes what the program means. Each is a minimal Edit of the
    kind the tool makes constantly, because it replaces the smallest unique
    substring, and a hash in a URL, a colour, a regex or a docstring example is
    ordinary.
    """

    def test_a_hash_in_a_url_string(self):
        assert not _verdict('URL = "http://a.example/#top"\n', '/#top"', '/#bottom"')

    def test_a_hash_in_a_hex_colour(self):
        assert not _verdict('COLOR = "#ff0000"\n', "#ff00", "#00ff")

    def test_a_hash_line_inside_a_triple_quoted_string(self):
        source = 'MSG = """\n# usage\nrun it\n"""\n'
        assert not _verdict(source, "# usage", "# USAGE")

    def test_replace_all_over_one_comment_and_one_string(self):
        """The first occurrence is a comment, the second is data. The edit
        replaces both, and the data changes."""
        source = 'A = 1  # note\nB = "x # note"\n'
        assert not _verdict(source, "# note", "# changed", replace_all=True)

    def test_the_same_edit_without_replace_all_is_ambiguous(self):
        source = 'A = 1  # note\nB = "x # note"\n'
        assert not _verdict(source, "# note", "# changed")

    def test_controls_beside_them_a_real_comment_edit_is_exempt(self):
        assert _verdict('A = 1  # note\nB = "x"\n', "# note", "# changed")

    def test_controls_beside_them_a_real_code_edit_is_refused(self):
        assert not _verdict("x = 1\n", "x = 1", "x = 2")

    def test_replace_all_over_comments_alone_is_exempt(self):
        source = "a = 1  # n\nb = 2  # n\n"
        assert _verdict(source, "# n", "# m", replace_all=True)


class TestTheTokenizerIsJudgedByADifferentInstrument:
    """Property test with ast.dump of the two WHOLE files as the oracle.

    For each generated edit: if the exemption says comment-only, the program's
    syntax tree must be unchanged. The reverse is not required (a refusal of a
    harmless edit is the cheap direction). Strings are drawn to contain hash
    characters in every position, because that is where the fragment reading
    failed.
    """

    POOL = ["http://a.example/#top", "#ff0000", "a # b", "x#y", "# usage", "plain", "#", "##"]

    def _cases(self):
        rng = random.Random(20261007)
        for _ in range(400):
            parts = [rng.choice(self.POOL) for _ in range(rng.randint(1, 3))]
            body = " ".join(parts).replace('"', "'").replace("\\", "/")
            source = f'S = "{body}"  # trailing\nT = 1\n'
            start = rng.randrange(0, len(source))
            end = min(len(source), start + rng.randint(1, 8))
            old = source[start:end]
            new = rng.choice([old.replace("#", "!"), old + "#", "# x", "", old.upper()])
            yield source, old, new

    def test_exempt_implies_the_syntax_tree_is_unchanged(self):
        exempt_seen = 0
        for source, old, new in self._cases():
            if source.count(old) != 1:
                continue
            after = source.replace(old, new, 1)
            if _verdict(source, old, new):
                exempt_seen += 1
                try:
                    unchanged = ast.dump(ast.parse(source)) == ast.dump(ast.parse(after))
                except SyntaxError:
                    unchanged = False
                assert unchanged, (
                    f"exempt but the program changed: {old!r} -> {new!r} in {source!r}"
                )
        assert exempt_seen > 0, "no generated edit was ever exempt, so the loop proved nothing"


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


class TestAFileWhoseTextIsDataIsNeverExempt:
    """Aria's second find. The tokenizer and the syntax-tree oracle share one
    premise: the program's meaning is its tree plus its directive comments. For a
    file that another tool reads AS TEXT, that is false. The door that reads Dad's
    words fingerprints its index with a hash of the source text of one module and
    one function, so rewording a plain comment there changes the fingerprint and
    forces a two-minute re-embed. The oracle could not see it by construction.
    """

    CORPUS = "src/divineos/core/his_words_corpus.py"
    DOOR = "src/divineos/core/his_words_door.py"

    def _comment_edit_at(self, tmp_path: Path, relative: str) -> bool:
        path = _write(tmp_path, relative, "x = 1  # note\n")
        edit = {"file_path": path, "old_string": "# note", "new_string": "# better note"}
        return is_comment_only_edit("Edit", edit)

    def test_the_hashed_corpus_module_is_refused(self, tmp_path):
        assert not self._comment_edit_at(tmp_path, self.CORPUS)

    def test_the_door_module_holding_the_hashed_function_is_refused(self, tmp_path):
        assert not self._comment_edit_at(tmp_path, self.DOOR)

    def test_the_same_comment_edit_in_an_ordinary_file_is_exempt(self, tmp_path):
        """CONTROL: the list is what refuses, not something about the content."""
        assert self._comment_edit_at(tmp_path, "src/divineos/core/ordinary_module.py")

    def test_a_windows_path_is_matched_too(self, tmp_path):
        path = _write(tmp_path, self.CORPUS, "x = 1  # note\n")
        edit = {
            "file_path": path.replace("/", "\\"),
            "old_string": "# note",
            "new_string": "# better note",
        }
        assert not is_comment_only_edit("Edit", edit)

    def test_every_listed_file_exists(self):
        """A ghost entry protects nothing and reads as if it did."""
        for entry in SOURCE_TEXT_IS_DATA:
            assert (REPO_ROOT / entry).is_file(), f"{entry} is listed but not on disk"

    def test_the_scan_can_find_a_consumer_it_should(self, tmp_path):
        """CONTROL for the scan below: an instrument that returns nothing must
        first be shown able to return something."""
        planted = tmp_path / "planted.py"
        planted.write_text("import inspect\nh = inspect.getsource(f)\n", encoding="utf-8")
        assert _reads_source_as_text(planted)

    def test_the_scan_does_not_flag_an_ordinary_file(self, tmp_path):
        ordinary = tmp_path / "ordinary.py"
        ordinary.write_text("x = 1\n", encoding="utf-8")
        assert not _reads_source_as_text(ordinary)

    def test_every_file_the_code_reads_as_text_is_on_the_list(self):
        """The structural guard. A new consumer shows up here the day it is
        written, and this fails until it is listed or shown not to matter."""
        found = {
            p.relative_to(REPO_ROOT).as_posix()
            for pattern in ("src/**/*.py", "scripts/*.py", ".claude/hooks/**/*.py")
            for p in REPO_ROOT.glob(pattern)
            if _reads_source_as_text(p)
        }
        assert self.DOOR in found, "the scan did not find the consumer it was built from"
        unlisted = found - set(SOURCE_TEXT_IS_DATA)
        assert not unlisted, (
            f"these files read source as text but are not on SOURCE_TEXT_IS_DATA: "
            f"{sorted(unlisted)}"
        )


class TestOnlyTheEditShapesTheProofCovers:
    def test_write_is_never_exempt(self):
        assert not is_comment_only_edit(
            "Write", {"file_path": PATH, "content": "# a comment\nx = 1\n"}
        )

    def test_a_shell_hook_is_never_exempt(self):
        assert not _yes("echo a\n", "# note\necho a\n", name="x.sh")

    def test_a_markdown_file_is_never_exempt(self):
        assert not _yes("text\n", "# heading\ntext\n", name="x.md")

    def test_no_file_path_is_never_exempt(self):
        assert not is_comment_only_edit("Edit", {"old_string": "x\n", "new_string": "# c\nx\n"})

    def test_a_file_that_does_not_exist_is_not_exempt(self):
        """The fragment alone cannot settle it, so the answer is no."""
        edit = {
            "file_path": "no/such/dir/missing.py",
            "old_string": "x = 1\n",
            "new_string": "x = 1  # c\n",
        }
        assert not is_comment_only_edit("Edit", edit)

    def test_old_text_absent_from_the_file_is_not_exempt(self):
        assert not _verdict("x = 1\n", "y = 2", "y = 2  # c")

    def test_a_file_the_tokenizer_cannot_read_is_not_exempt(self):
        assert not _verdict("x = (1,\n", "(1,", "(1,  # open")

    def test_a_missing_old_or_new_string_is_not_comment_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = _write(Path(tmp), "m.py", "x = 1\n")
            assert not is_comment_only_edit("Edit", {"file_path": path, "old_string": "x = 1\n"})

    def test_non_string_input_is_not_comment_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = _write(Path(tmp), "m.py", "x = 1\n")
            assert not is_comment_only_edit(
                "Edit", {"file_path": path, "old_string": 1, "new_string": 2}
            )

    def test_a_bash_call_is_never_exempt(self):
        assert not is_comment_only_edit("Bash", {"command": "echo hi"})


class TestLineEndings:
    """This repo's files are CRLF on Windows. An exemption that refused every
    real file here for being CRLF would be dark in the one place it is used."""

    def test_a_crlf_file_with_a_single_line_edit(self):
        source = "x = 1\ny = 2  # a\n"
        assert _verdict(source, "# a", "# b", newline="\r\n")

    def test_a_crlf_file_with_an_edit_spanning_a_line_break(self):
        source = "x = 1\ny = 2\n"
        assert _verdict(source, "x = 1\ny = 2", "x = 1  # one\ny = 2", newline="\r\n")

    def test_a_crlf_file_with_a_code_edit_is_still_refused(self):
        assert not _verdict("x = 1\ny = 2\n", "y = 2", "y = 3", newline="\r\n")


class TestMultiEdit:
    def _multi(self, source: str, edits: list[dict]) -> bool:
        with tempfile.TemporaryDirectory() as tmp:
            path = _write(Path(tmp), "m.py", source)
            return is_comment_only_edit("MultiEdit", {"file_path": path, "edits": edits})

    def test_every_edit_comment_only_passes(self):
        edits = [
            {"old_string": "a = 1", "new_string": "a = 1  # one"},
            {"old_string": "b = 2", "new_string": "# two\nb = 2"},
        ]
        assert self._multi("a = 1\nb = 2\n", edits)

    def test_one_code_change_among_comments_fails_the_whole_call(self):
        edits = [
            {"old_string": "a = 1", "new_string": "a = 1  # one"},
            {"old_string": "b = 2", "new_string": "b = 3"},
        ]
        assert not self._multi("a = 1\nb = 2\n", edits)

    def test_a_later_edit_is_applied_to_the_result_of_the_earlier_one(self):
        """The second old_string only exists after the first edit ran."""
        edits = [
            {"old_string": "a = 1", "new_string": "a = 1  # one"},
            {"old_string": "# one", "new_string": "# uno"},
        ]
        assert self._multi("a = 1\n", edits)

    def test_a_later_edit_whose_text_is_not_there_fails(self):
        edits = [
            {"old_string": "a = 1", "new_string": "a = 1  # one"},
            {"old_string": "# absent", "new_string": "# x"},
        ]
        assert not self._multi("a = 1\n", edits)

    def test_an_empty_edit_list_is_not_exempt(self):
        """all() of nothing is True; an empty call is not a comment-only call."""
        assert not self._multi("a = 1\n", [])


class TestTheAuditLineIsPartOfTheExemption:
    """Aria: the log is now the audit trail for a decision that rests on a file
    read, and a pass that leaves no trace is the gate gone blind."""

    def test_an_exemption_that_cannot_write_its_line_is_not_granted(
        self, tmp_path, monkeypatch, capsys
    ):
        not_a_directory = tmp_path / "a_file_not_a_folder"
        not_a_directory.write_text("x", encoding="utf-8")
        monkeypatch.setenv("DIVINEOS_HOME", str(not_a_directory))
        path = _write(tmp_path, "m.py", "x = 1\n")
        edit = {"file_path": path, "old_string": "x = 1", "new_string": "x = 1  # c"}
        assert is_comment_only_edit("Edit", edit)
        assert exempt_and_record("Edit", edit) is False
        assert "log line could not be written" in capsys.readouterr().err

    def test_an_exemption_that_can_write_its_line_is_granted_and_leaves_it(
        self, tmp_path, monkeypatch
    ):
        home = tmp_path / "home"
        home.mkdir()
        monkeypatch.setenv("DIVINEOS_HOME", str(home))
        path = _write(tmp_path, "m.py", "x = 1\n")
        edit = {"file_path": path, "old_string": "x = 1", "new_string": "x = 1  # c"}
        assert exempt_and_record("Edit", edit) is True
        assert path in (home / "comment_only_edit_passthrough.log").read_text(encoding="utf-8")

    def test_a_code_edit_is_not_exempt_and_writes_no_line(self, tmp_path, monkeypatch):
        home = tmp_path / "home"
        home.mkdir()
        monkeypatch.setenv("DIVINEOS_HOME", str(home))
        path = _write(tmp_path, "m.py", "x = 1\n")
        edit = {"file_path": path, "old_string": "x = 1", "new_string": "x = 2"}
        assert exempt_and_record("Edit", edit) is False
        assert not (home / "comment_only_edit_passthrough.log").exists()


BASH = bash_executable()


@pytest.mark.skipif(BASH is None, reason="needs a bash that runs, to run the hook itself")
class TestTheRealHookEndToEnd:
    """The plug fits. The function above can be right and the hook still never
    call it, which is the dark-mechanism failure this house keeps finding.

    The file lives in a scripts/ folder named check_*.py, which is what makes
    the gate score the path, and it cannot have artifacts filed against it: no
    council record, no game-walk, so a refused edit is refused for exactly the
    reason under test.
    """

    def _probe(self, tmp_path: Path, text: str = "x = 1\n") -> str:
        return _write(tmp_path, "scripts/check_zz_comment_probe.py", text)

    def _run(self, tool_input: dict, home: Path, tool_name: str = "Edit"):
        env = dict(os.environ, DIVINEOS_HOME=str(home))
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

    def _edit(self, path: str, old: str, new: str) -> dict:
        return {"file_path": path, "old_string": old, "new_string": new}

    def test_a_code_edit_on_a_guardrail_path_is_still_refused(self, tmp_path):
        """CONTROL: proves this path really does owe artifacts, so the pass
        below is the exemption and not a gate that was never going to fire."""
        path = self._probe(tmp_path)
        result = self._run(self._edit(path, "x = 1", "x = 2"), tmp_path)
        assert result.returncode == 2, result.stderr

    def test_a_comment_only_edit_on_the_same_path_passes(self, tmp_path):
        path = self._probe(tmp_path)
        result = self._run(self._edit(path, "x = 1", "x = 1  # explains x"), tmp_path)
        assert result.returncode == 0, result.stderr
        assert "comment-only" in result.stderr

    def test_a_directive_comment_on_the_same_path_is_refused(self, tmp_path):
        path = self._probe(tmp_path)
        result = self._run(self._edit(path, "x = 1", "x = 1  # noqa: E501"), tmp_path)
        assert result.returncode == 2, result.stderr

    def test_a_hash_inside_a_string_is_refused_by_the_real_hook(self, tmp_path):
        """Aria's find, through the real wiring and not only the function."""
        path = self._probe(tmp_path, 'COLOR = "#ff0000"\n')
        result = self._run(self._edit(path, "#ff00", "#00ff"), tmp_path)
        assert result.returncode == 2, result.stderr

    def test_the_exemption_leaves_a_line_in_a_log(self, tmp_path):
        path = self._probe(tmp_path)
        self._run(self._edit(path, "x = 1", "x = 1  # explains x"), tmp_path)
        log = tmp_path / "comment_only_edit_passthrough.log"
        assert log.exists() and path in log.read_text(encoding="utf-8")
