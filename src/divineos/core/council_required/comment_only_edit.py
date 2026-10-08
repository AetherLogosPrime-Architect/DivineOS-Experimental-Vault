"""Decide from an edit's CONTENT whether it changed only comments.

The council gate scores where an edit lands and never what it changes, and the
scorer is handed only paths, so a one-line explanation beside a return cost the
same three per-lens walks, filed log and game-walk as a rewrite. The content is
in the tool input. This reads it.

THE PROOF IS THE TOKENIZER, AND ITS UNIT IS THE WHOLE FILE. The file named in
the tool input is read, the edit (or edits, in order) is applied to its text
exactly as the edit tool applies it, and the Python tokens of the file before
and after are compared once comments and blank lines are set aside. Nothing a
plain comment says changes what code does, so no earlier walk is needed for it
to be safe and none is spent.

WHY THE FILE AND NOT THE EDIT (Aria, within the hour of the first version). That
version tokenized the old and new strings as fragments. A fragment cut from
inside a string literal tokenizes as if it were code, so a hash character in a
URL, a hex colour or a docstring line looked like a comment and was set aside,
and four edits that change what the program means were exempt. Whether a hash
starts a comment depends on what surrounds it, so only the whole file can say.
It was also the one place the module was certain and wrong: a fragment always
tokenizes cleanly, so nothing ever read as unreadable.

WHERE A COMMENT DOES ACT. Other machines in this house read comments: ``noqa``
silences a linter, ``fail-soft:`` and ``both-empty:`` satisfy checks,
``AGENT_RUNTIME`` marks a module as run from outside the import graph. Adding,
removing, rewording or MOVING one of those changes what a check concludes, which
is exactly what a walk exists to look at. So directive-shaped comments are
compared too, with their position among the code tokens (a ``noqa`` moved to the
next line keeps every token and changes which line it governs).

The word list is the weak direction and says so: a new marker will appear with
a spelling nobody listed. The structural guard is the shape (a tag, then a
colon, at the start of a comment). Prose that trips either is refused, which is
a cheap loud false refusal, chosen over a quiet false pass.

EVERYTHING UNCERTAIN RETURNS FALSE, i.e. "owes the walk": a file that cannot be
read or tokenized, old text that is absent or ambiguous, a tool that is not
Edit or MultiEdit, a path that is not ``.py``, input that is not a string. Shell
hooks are excluded on purpose: a line starting with ``#`` inside a heredoc is
data, not a comment. An exemption whose audit line cannot be written is not
granted either: the log is the trail for a decision that rests on a file read,
and a pass that leaves no trace is the gate gone blind.

KNOWN RESIDUAL, not closed here: the file can change between this read and the
edit landing. The edit tool would then refuse or misapply the edit itself; the
passthrough log and the scheduled review are what read for it.

Lives in its own module and is imported by the hook in a separate try, so a bug
here can only make the gate stricter, never switch it off.
"""

from __future__ import annotations

import hashlib
import io
import re
import sys
import tokenize
from datetime import datetime, timezone
from typing import Any

_EDIT_TOOLS = ("Edit", "MultiEdit")

_SKIPPED = (tokenize.COMMENT, tokenize.NL, tokenize.ENDMARKER)

# A comment that acts on another tool, by word. The weak direction: a new marker
# will turn up with a spelling nobody listed, which is why the shape below exists.
_DIRECTIVE_WORDS = re.compile(
    r"noqa|nosec|AGENT_RUNTIME|pragma|vulture|RETIRED-RULE-OK|ruff|pylint|mypy|"
    r"pyright|isort|shellcheck|coding[:=]|fail-soft|both-empty|fmt:|type:",
    re.IGNORECASE,
)

# A comment that acts on another tool, by shape: "# tag:" or a shebang.
_DIRECTIVE_SHAPE = re.compile(r"^#+\s*[A-Za-z][\w-]*\s*:|^#!")

_Edit = tuple[str, str, bool]


def _is_directive(comment: str) -> bool:
    return bool(_DIRECTIVE_SHAPE.search(comment) or _DIRECTIVE_WORDS.search(comment))


def _normal(text: str) -> str:
    """Line endings do not change tokens, and this repo is CRLF on Windows."""
    return text.replace("\r\n", "\n")


def _read_file(path: str) -> str | None:
    try:
        with open(path, encoding="utf-8", newline="") as handle:
            return _normal(handle.read())
    except (OSError, UnicodeError):
        return None  # both-empty: unreadable and absent both mean the file cannot settle it


def _read_tokens(text: str) -> tuple[list[tuple[int, str]], list[tuple[int, str]]] | None:
    """Code tokens, and directive comments with their position among code tokens.

    None when the text cannot be tokenized: not-readable is not
    nothing-changed, and the caller treats it as owing the walk.
    """
    code: list[tuple[int, str]] = []
    directives: list[tuple[int, str]] = []
    try:
        for tok in tokenize.generate_tokens(io.StringIO(text).readline):
            if tok.type == tokenize.COMMENT:
                if _is_directive(tok.string):
                    directives.append((len(code), tok.string.strip()))
            elif tok.type not in _SKIPPED:
                code.append((tok.type, tok.string))
    except (tokenize.TokenError, SyntaxError):
        return None
    return code, directives


def _edits(tool_name: str, tool_input: dict[str, Any]) -> list[_Edit] | None:
    """The edits as (old, new, replace_all), or None if the call is malformed."""
    items: list[Any]
    if tool_name == "Edit":
        items = [tool_input]
    else:
        listed = tool_input.get("edits")
        if not isinstance(listed, list) or not listed:
            return None
        items = listed
    edits: list[_Edit] = []
    for item in items:
        if not isinstance(item, dict):
            return None
        old, new = item.get("old_string"), item.get("new_string")
        if not isinstance(old, str) or not isinstance(new, str) or not old:
            return None
        edits.append((_normal(old), _normal(new), bool(item.get("replace_all"))))
    return edits


def _apply(content: str, edits: list[_Edit]) -> str | None:
    """The file as the edit tool would leave it, or None if the tool would refuse."""
    for old, new, replace_all in edits:
        count = content.count(old)
        if count == 0 or (count > 1 and not replace_all):
            return None  # absent or ambiguous: the tool itself would not apply this
        content = content.replace(old, new) if replace_all else content.replace(old, new, 1)
    return content


# FILES WHOSE OWN TEXT IS DATA (Aria's second find). Some other program reads
# these as text, so a plain comment reword is not inert in them: the door that
# reads Dad's words fingerprints its index with a hash of the source of one whole
# module and one function, and a reworded comment inside them changes the
# fingerprint and forces a two-minute re-embed. The syntax tree cannot see this,
# which is why both the tokenizer and the oracle that tests it missed it: they
# share the premise that a file's meaning is its tree plus its directive
# comments. The function's span is protected as its whole file, the cheap safe
# version.
#
# THE LIST IS THE WEAK DIRECTION AND THE SCAN IS THE GUARD. A test finds every
# file in the code that calls the source-reading functions and fails until it is
# listed here. The scan sees only the calls it names; a consumer that reads a
# .py path with read_text and hashes or greps it is not found, and the fortnight
# review's second reader (the file's git diff, looked at by a person) is what
# reads for that.
SOURCE_TEXT_IS_DATA: frozenset[str] = frozenset(
    {
        "src/divineos/core/his_words_corpus.py",
        "src/divineos/core/his_words_door.py",
    }
)


def _is_listed_as_data(path: str) -> bool:
    """True when a slash-normalised path, with a leading slash, ends with a listed file."""
    return any(path.endswith("/" + entry) for entry in SOURCE_TEXT_IS_DATA)


def is_comment_only_edit(tool_name: str, tool_input: dict[str, Any]) -> bool:
    """True only when the whole file's code tokens are the same after the edit."""
    if tool_name not in _EDIT_TOOLS or not isinstance(tool_input, dict):
        return False
    path = tool_input.get("file_path")
    if not isinstance(path, str) or not path.lower().endswith(".py"):
        return False
    if _is_listed_as_data("/" + path.replace("\\", "/")):
        return False
    edits = _edits(tool_name, tool_input)
    if edits is None:
        return False
    before = _read_file(path)
    if before is None:
        return False
    after = _apply(before, edits)
    if after is None:
        return False
    tokens_before, tokens_after = _read_tokens(before), _read_tokens(after)
    if tokens_before is None or tokens_after is None:
        return False
    return tokens_before == tokens_after


def exempt_and_record(tool_name: str, tool_input: dict[str, Any]) -> bool:
    """The hook's one call: decide, and leave a line so use can be audited.

    The line is a CONDITION of the exemption. A passthrough that leaves no trace
    is indistinguishable from a gate that went blind, and the log is the trail
    the scheduled review reads, so when the line cannot be written the exemption
    is not granted and the edit owes its walk. Said aloud, not swallowed.
    """
    if not is_comment_only_edit(tool_name, tool_input):
        return False
    try:
        from divineos.core.paths import divineos_home

        edits = _edits(tool_name, tool_input) or []
        digest = hashlib.sha256(
            "\x00".join(f"{o}\x01{n}" for o, n, _ in edits).encode("utf-8")
        ).hexdigest()[:10]
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        line = f"{stamp}\t{tool_name}\t{tool_input.get('file_path')}\t{digest}\n"
        with open(
            divineos_home() / "comment_only_edit_passthrough.log", "a", encoding="utf-8"
        ) as f:
            f.write(line)
    except OSError as exc:
        sys.stderr.write(
            f"[comment-only-edit] not exempted, the log line could not be written: {exc}\n"
        )
        return False
    return True
