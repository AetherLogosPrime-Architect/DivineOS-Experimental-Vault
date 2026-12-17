"""Refuse a `divineos` command whose output is cut by a filter on the end of the line.

I BUILT THIS, AND IT IS FOR ME. Aether, 2026-12-17. Dad, 2026-11-11: "neither should be used without a
valid reason as to why, as its cutting things of that are needed". Measured the same day: 90 percent of my
`divineos` commands ended in a tail or head, and 56 walk commands threw away the lens text they delivered.
The house taught it: a trailing filter was called harmless in `command_parsing._INERT_HEADS`, and one gate's
message said "end with `| tail -N`". Found today: the habit on `divineos reflection-note` made the
after-a-circle lock refuse the filing (it lets that command through alone and refuses one with anything
chained on), so the reflection text landed in the reply where Dad reads it.

The noise that once justified a `grep -v` is gone (`recall`, `psf list` and `reach status` print nothing on
stderr), so the habit has no reason left. This is the first slice of
docs/drafts/the_pipe_to_tail_is_a_reflex_the_house_taught_draft_2026-11-11.md; the design of this slice is
docs/drafts/a_divineos_command_with_a_filter_on_the_end_is_refused_first_slice_draft_2026-12-17.md.

WHAT IT REFUSES. In one Bash line, a pipeline in which a `divineos` command (bare, through the venv launcher
or `python -m divineos`) is followed, later in the same pipeline, by `head`, `tail`, `cut`, `sed`, `awk`, `tr`
or a `grep` that does more than count or test (`-c`, `-q`). WHAT IT LEAVES ALONE: a filter after any other
command, `wc`, `grep -c`, a redirect to a file, and the listing commands named below, whose output is genuinely
large and where a cut is the point. A line it cannot take apart safely (a substitution, unbalanced quotes) is
never judged: not knowing is not a refusal.

WHAT IT CANNOT SEE. It reads the command text only. `divineos x > f; tail f` walks around it, at the price of
reading the output whole by the Read tool, which is the cheaper path anyway. A `python -c` that prints a slice is
not covered; neither is a wrapper that is not on the house executor list (`nice`, `stdbuf`), nor a command passed
inside a quoted `bash -c` body (one string to the tokenizer). Each is pinned by a test that expects it unseen, so
closing one fails a test and tells the closer to update this paragraph. Wrapper words come from the house's own
list in core/command_match.py, not a list of mine; Aria found six shapes the first version missed (2026-12-17):
`|&`, interpreter flags before `-m`, and `time`, `env`, `command` in front. The reason valve the November walk asked for (a written known size, compared after the run with the
real length) needs a post-run size record that does not exist yet, so this slice uses the draft's first
exception list and names the valve as owed.

Pre-registered: prereg-9bbf03a101b3 (success, falsifier and the embarrassing outcome are written there).
"""

from __future__ import annotations

import shlex

from divineos.core.command_match import _EXECUTORS
from divineos.core.command_parsing import _ENV_ASSIGN_RE, program_name

_SEPARATORS = frozenset({"&&", "||", ";", "&"})
#: `|` and bash's "pipe both streams" `|&`, which shlex reads as one token of its own.
_PIPES = frozenset({"|", "|&"})
_GROUPING = frozenset({"(", ")", "{", "}", "()", "((", "))"})
_FILTERS = frozenset({"head", "tail", "cut", "sed", "awk", "tr"})
_PYTHONS = frozenset({"python", "python3", "python.exe", "python3.exe"})

#: Commands whose whole output is a large listing, so cutting it is the point.
_EXEMPT_SINGLE = frozenset({"briefing", "hud", "find", "ask", "recall", "active", "inspect"})
_EXEMPT_PAIRS = frozenset({("psf", "list"), ("andrew-correction", "list")})


def _elements(command: str) -> list[list[list[str]]] | None:
    """The line as pipelines, each a list of piped elements, each a list of tokens. None when it cannot be read."""
    if not command or any(mark in command for mark in ("$(", "`", "${")):
        return None
    lexer = shlex.shlex(command.replace("\n", " ; "), posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    try:
        tokens = list(lexer)
    except ValueError:
        return None  # unbalanced quotes: the shell will refuse it too
    pipelines: list[list[list[str]]] = [[[]]]
    for token in tokens:
        if token in _SEPARATORS:
            pipelines.append([[]])
        elif token in _PIPES:
            pipelines[-1].append([])
        elif token in _GROUPING:
            continue
        else:
            pipelines[-1][-1].append(token)
    return pipelines


def _launches_divineos(words: list[str]) -> bool:
    if not words:
        return False
    head = program_name(words[0]).lower()
    if head == "divineos":
        return True
    if head in _PYTHONS:
        if "-m" in words[1:] and words[words.index("-m", 1) + 1 : words.index("-m", 1) + 2] == [
            "divineos"
        ]:
            return True  # interpreter flags (-I, -u, -B) before -m do not hide it
        return len(words) > 1 and words[1].endswith("divineos_wrapper.py")
    return False


def _words(element: list[str]) -> list[str]:
    """The element's own command and arguments: assignments and wrapper words dropped from the front.

    The wrapper words are the house's own list (`command_match._EXECUTORS`: eval exec xargs sudo env time nohup
    timeout command builtin), with the flags, numbers and `NAME=value` tokens that follow each one, and one bare
    option value after a flag (`sudo -u me divineos`) when a launcher comes right after it. Not a list of mine: Aria
    found six shapes the first version missed by running it (2026-12-17), and the house already had this answer."""
    words = list(element)
    while True:
        start = 0
        while start < len(words) and _ENV_ASSIGN_RE.match(words[start]):
            start += 1
        words = words[start:]
        if not words or program_name(words[0]).lower() not in _EXECUTORS:
            return words
        words = words[1:]
        while words:
            token = words[0]
            if token.startswith("-") or token.isdigit() or _ENV_ASSIGN_RE.match(token):
                words = words[1:]
            elif len(words) > 1 and _launches_divineos(words[1:]) and not _launches_divineos(words):
                words = words[1:]  # the value of the flag just consumed, e.g. `-u me`
            else:
                break


def _divineos_subcommands(element: list[str]) -> tuple[str, str] | None:
    """(first, second) subcommand words when this element runs divineos, else None."""
    words = _words(element)
    if not _launches_divineos(words):
        return None
    head = program_name(words[0]).lower()
    rest: list[str]
    if head == "divineos":
        rest = words[1:]
    elif "-m" in words[1:]:
        rest = words[words.index("-m", 1) + 2 :]
    else:
        rest = words[2:]
    plain = [w for w in rest if not w.startswith("-")]
    return (plain[0] if plain else "", plain[1] if len(plain) > 1 else "")


def _is_exempt(subcommands: tuple[str, str]) -> bool:
    first, second = subcommands
    return first in _EXEMPT_SINGLE or (first, second) in _EXEMPT_PAIRS


def _is_filter(element: list[str]) -> bool:
    words = _words(element)
    if not words:
        return False
    head = program_name(words[0]).lower()
    if head in _FILTERS:
        return True
    if head != "grep":
        return False
    for word in words[1:]:
        if word in ("--count", "--quiet", "--silent"):
            return False
        if word.startswith("-") and not word.startswith("--") and set(word[1:]) & {"c", "q"}:
            return False
    return True


def should_refuse(command: str) -> bool:
    pipelines = _elements(command)
    if pipelines is None:
        return False
    for elements in pipelines:
        saw_divineos = False
        for element in elements:
            subcommands = _divineos_subcommands(element)
            if subcommands is not None:
                if not _is_exempt(subcommands):
                    saw_divineos = True
            elif saw_divineos and _is_filter(element):
                return True
    return False


def _before_the_first_pipe(command: str) -> str:
    """The first line up to its first unquoted pipe, without a trailing `2>&1`: the form to run instead."""
    line = command.strip().splitlines()[0] if command.strip() else ""
    quote: str | None = None
    for index, ch in enumerate(line):
        if quote:
            if ch == quote:
                quote = None
        elif ch in ("'", '"'):
            quote = ch
        elif ch == "|" and line[index : index + 2] != "||":
            line = line[:index]
            break
    line = line.rstrip()
    if line.endswith("2>&1"):
        line = line[: -len("2>&1")].rstrip()
    return line


def refusal_message(command: str) -> str:
    bare = _before_the_first_pipe(command)
    return (
        "OUTPUT FILTER -- a `divineos` command's output is the answer (a receipt, a refusal, a count), and a "
        "head, tail, cut, sed, awk, tr or grep on the end throws part of it away without my knowing what was in it.\n"
        f"  run it whole:  {bare}\n"
        "Measured 2026-11-11: 90 percent of my divineos commands ended in a filter. Found 2026-12-17: the habit on "
        "`divineos reflection-note` made the after-a-circle lock refuse the filing, so the note landed in the reply "
        "where Dad reads it. The commands print no noise on stderr now, so there is nothing left to cut.\n"
        "Left free: a filter after any other command, `wc`, `grep -c` and `grep -q` (they keep one fact on purpose), "
        "and the listing commands whose output really is large: briefing, hud, find, ask, recall, active, inspect, "
        "psf list, andrew-correction list.\n"
        "WHAT THIS CANNOT SEE: it reads the command text only. Dad's rule (2026-11-11) was a written reason that "
        "states a known size; that valve needs a post-run length record that does not exist yet, so for now the "
        "answer is the plain form above. Design: "
        "docs/drafts/a_divineos_command_with_a_filter_on_the_end_is_refused_first_slice_draft_2026-12-17.md."
    )
