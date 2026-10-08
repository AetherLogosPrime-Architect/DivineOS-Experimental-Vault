"""Decide from an edit's CONTENT whether it changed only comments.

The council gate scores where an edit lands and never what it changes, and the
scorer is handed only paths, so a one-line explanation beside a return cost the
same three per-lens walks, filed log and game-walk as a rewrite. The content is
in the tool input. This reads it.

THE PROOF IS THE TOKENIZER, NOT AN ARGUMENT. An edit is comment-only when the
Python tokens of the old and new text are identical once comments and blank
lines are set aside. Nothing a plain comment says changes what code does, so no
earlier walk is needed for it to be safe and none is spent.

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

EVERYTHING UNCERTAIN RETURNS FALSE, i.e. "owes the walk": an unreadable
fragment, a tool that is not Edit or MultiEdit, a path that is not ``.py``,
input that is not a string. Shell hooks are excluded on purpose: a line
starting with ``#`` inside a heredoc is data, not a comment.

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


def _is_directive(comment: str) -> bool:
    return bool(_DIRECTIVE_SHAPE.search(comment) or _DIRECTIVE_WORDS.search(comment))


def _read(text: str) -> tuple[list[tuple[int, str]], list[tuple[int, str]]] | None:
    """Code tokens, and directive comments with their position among code tokens.

    None when the fragment cannot be tokenized: not-readable is not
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


def _pair_is_comment_only(old: Any, new: Any) -> bool:
    if not isinstance(old, str) or not isinstance(new, str):
        return False
    before, after = _read(old), _read(new)
    if before is None or after is None:
        return False
    return before == after


def _pairs(tool_name: str, tool_input: dict[str, Any]) -> list[tuple[Any, Any]] | None:
    if tool_name == "Edit":
        return [(tool_input.get("old_string"), tool_input.get("new_string"))]
    edits = tool_input.get("edits")
    if not isinstance(edits, list) or not edits:
        return None
    return [
        (e.get("old_string"), e.get("new_string")) if isinstance(e, dict) else (None, None)
        for e in edits
    ]


def is_comment_only_edit(tool_name: str, tool_input: dict[str, Any]) -> bool:
    """True only when every old/new pair differs by plain comments alone."""
    if tool_name not in _EDIT_TOOLS or not isinstance(tool_input, dict):
        return False
    path = tool_input.get("file_path")
    if not isinstance(path, str) or not path.lower().endswith(".py"):
        return False
    pairs = _pairs(tool_name, tool_input)
    if pairs is None:
        return False
    return all(_pair_is_comment_only(old, new) for old, new in pairs)


def exempt_and_record(tool_name: str, tool_input: dict[str, Any]) -> bool:
    """The hook's one call: decide, and leave a line so use can be audited.

    A passthrough that leaves no trace is indistinguishable from a gate that
    went blind. A failed log write is said aloud, not swallowed: the exemption
    itself is proven from content, so the edit is still allowed, but the missing
    line is reported.
    """
    if not is_comment_only_edit(tool_name, tool_input):
        return False
    try:
        from divineos.core.paths import divineos_home

        pairs = _pairs(tool_name, tool_input) or []
        digest = hashlib.sha256(
            "\x00".join(f"{o}\x01{n}" for o, n in pairs).encode("utf-8")
        ).hexdigest()[:10]
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        line = f"{stamp}\t{tool_name}\t{tool_input.get('file_path')}\t{digest}\n"
        with open(
            divineos_home() / "comment_only_edit_passthrough.log", "a", encoding="utf-8"
        ) as f:
            f.write(line)
    except OSError as exc:
        sys.stderr.write(f"[comment-only-edit] exempted, but the log line was not written: {exc}\n")
    return True
