"""Does every program a shell hook hands to python still parse?

Why: on 2026-10-03 I passed a change (#586) whose new comment held double quotes inside a `python -c "..."` program. Bash cut the
program there, stderr was thrown away, the hook exited 0, and a whole guard did nothing for eleven weeks. Reading the diff could
not show it. So: cut each program out the way bash does, and compile it.

    python hook_programs.py TREE [file.sh ...]     (no files: every .sh under TREE/.claude/hooks and TREE/scripts)

Exit 1 if any program does not parse. A program that uses shell variables inside it may be reported wrongly: look before judging.
"""
import pathlib
import re
import sys

# a python call: python, python3, a path to it, or any shell variable whose name holds PY
INTERP = r"""(?:(?<![\w.-])python[0-9.]*(?:\.exe)?|\$\{?\w*[Pp][Yy]\w*\}?)["']?"""
FLAGS = r"(?:(?:\s|\\\n)+(?:-X\s+\S+|-W\s+\S+|--[A-Za-z-]+(?:(?:=|\s+)(?!-)[^\s\"\']+)?|-(?!c\b)[A-Za-z]+))*"
START = re.compile(INTERP + FLAGS + r"(?:\s|\\\n)+-c(?:\s|\\\n)+(?P<open>[\"'])")
ANY_CALL = re.compile(INTERP + r"(?=[\s\\])")
HEREDOC = re.compile(r"<<-?[ \t]*(?P<q>['\"]?)(?P<tag>[A-Za-z_]\w*)(?P=q)[^\n]*\n(?P<body>.*?)^[ \t]*(?P=tag)[ \t]*$", re.S | re.M)
FED_TO_PYTHON = re.compile(INTERP + FLAGS + r"[ \t]*(?:-[ \t]*)?(?:\S+[ \t]*)*$")
SHELL_VALUE = re.compile(r"\$(?:\{[^}]*\}|[A-Za-z_]\w*|[0-9#?@*])")


def shell_value_end(text, i):
    """If bash would replace something starting at text[i] ($name, ${...}, $(...)), where it ends; else None."""
    if text[i] != "$":
        return None
    if text.startswith("$(", i):
        depth = 0
        for j in range(i + 1, len(text)):
            depth += {"(": 1, ")": -1}.get(text[j], 0)
            if depth == 0:
                return j + 1
        return None
    found = SHELL_VALUE.match(text, i)
    return found.end() if found else None


def expanded(text, i, stop):
    """What bash hands on from text[i:] up to a bare `stop` (None: the whole text), with shell values as 0."""
    body = []
    while i < len(text):
        if text[i] == "\\" and i + 1 < len(text) and text[i + 1] in ('"\\$`\n' if stop else "\\$`\n"):
            if text[i + 1] != "\n":
                body.append(text[i + 1])
            i += 2
            continue
        if stop and text[i] == stop:
            break
        end = shell_value_end(text, i)
        if end:  # bash puts a value here before python sees it: stand a number in its place
            body.append("0")
            i = end
            continue
        body.append(text[i])
        i += 1
    return "".join(body)


def split_heredocs(text):
    """(the shell text with every heredoc body blanked, [(line, program)] for the heredocs python is fed)."""
    fed = []

    def blank(m):
        opening = text.rfind("\n", 0, m.start()) + 1
        if text[opening:m.start()].lstrip().startswith("#"):
            return m[0]  # a comment naming a heredoc opens nothing
        if FED_TO_PYTHON.search(text[opening:m.start()].rstrip()):
            body = m["body"] if m["q"] else expanded(m["body"], 0, None)
            fed.append((text.count("\n", 0, m.start("body")) + 1, body))
        whole = m[0]
        a, b = m.start("body") - m.start(), m.end("body") - m.start()
        return whole[:a] + "\n" * m["body"].count("\n") + whole[b:]

    at, out = 0, []
    while True:  # not re.sub: a match that begins in a comment must not swallow the real heredoc after it
        m = HEREDOC.search(text, at)
        if not m:
            return "".join(out) + text[at:], fed
        opening = text.rfind("\n", 0, m.start()) + 1
        if text[opening:m.start()].lstrip().startswith("#"):
            end = text.find("\n", m.start()) + 1
            out.append(text[at:end])
            at = end
            continue
        out.append(text[at:m.start()] + blank(m))
        at = m.end()


def only_words(text):
    """The stretches of a shell text that are comments or single-quoted strings: a call named there is not a call."""
    spans, stack, i, n = [], [], 0, len(text)
    while i < n:
        c, inside = text[i], stack[-1] if stack else None
        if c == "\\":
            i += 2
            continue
        if text.startswith("$(", i):
            stack.append("(")
            i += 2
            continue
        if inside == '"':
            if c == '"':
                stack.pop()
        elif c == '"':
            stack.append('"')
        elif c == "'":
            end = text.find("'", i + 1)
            end = n if end < 0 else end
            spans.append((i + 1, end))
            i = end
        elif c == "#" and (i == 0 or text[i - 1] in " \t\n;("):
            end = text.find("\n", i)
            end = n if end < 0 else end
            spans.append((i, end))
            i = end
            continue
        elif c == "(":
            stack.append("(")
        elif c == ")" and inside == "(":
            stack.pop()
        i += 1
    return spans


def commented(text, at, spans=None):
    return any(a <= at < b for a, b in (only_words(text) if spans is None else spans))


def programs(text):
    """(line number, program) for every python program this hook hands over that I can read."""
    shell, fed = split_heredocs(text)
    yield from fed
    spans = only_words(shell)
    for found in START.finditer(shell):
        if commented(shell, found.start(), spans):
            continue
        quote, i = found["open"], found.end()
        if quote == "'":  # bash takes everything up to the next single quote, unchanged
            end = shell.find("'", i)
            end = end if end >= 0 else len(shell)
            body = shell[i:end]
        else:
            body = expanded(shell, i, '"')
            end = i
            while end < len(shell) and shell[end] != '"':
                end += 2 if shell[end] == "\\" else 1
        # A quote that closes a program and runs straight into a letter cut it in the middle of a word. What is left
        # may still compile (a cut inside a comment does), so this is asked first.
        if shell[end + 1:end + 2].isalnum() or shell[end + 1:end + 2] == "_":
            yield shell.count("\n", 0, found.start()) + 1, None
            continue
        if body.strip() not in ("", "0"):  # a program that is only a variable is not readable here
            yield shell.count("\n", 0, found.start()) + 1, body


def unread(text):
    """Lines that call python in a way I could not read a program from, so silence is not taken as clean."""
    shell, fed = split_heredocs(text)
    read = {line for line, _ in programs(text)} | {line - 1 for line, _ in fed}
    out, spans = [], only_words(shell)
    for found in ANY_CALL.finditer(shell):
        line = shell.count("\n", 0, found.start()) + 1
        rest = shell[found.end():shell.find("\n", found.end()) % (len(shell) + 1)]
        if not commented(shell, found.start(), spans) and line not in read and re.search(r"(\s-c\b|<<|\\\s*$)", rest):
            out.append(line)
    return out


def broken(path):
    """[(line in the hook, why)] for the programs in one hook that do not parse."""
    return broken_in(pathlib.Path(path).read_text(encoding="utf-8", errors="replace"), str(path))


def broken_in(text, name="hook"):
    out = []
    for line, body in programs(text):
        if body is None:
            out.append((line, "a quote inside the program ends it in the middle of a word; the rest never reaches python"))
            continue
        try:
            compile(body.strip() + "\n" if "\n" not in body else body, name, "exec")
        except SyntaxError as exc:
            out.append((line + (exc.lineno or 1) - 1, exc.msg))
    return out


def check(tree, files=()):
    tree = pathlib.Path(tree)
    paths = [tree / f for f in files] if files else sorted([*tree.glob(".claude/hooks/*.sh"), *tree.glob("scripts/*.sh")])
    count, bad = 0, []
    for p in paths:
        if not p.is_file():
            continue
        count += sum(1 for _ in programs(p.read_text(encoding="utf-8", errors="replace")))
        bad += [(p.relative_to(tree).as_posix(), line, why) for line, why in broken(p)]
    return count, bad


def could_not_look(tree, files=()):
    """Why nothing would be read, or "". "0 looked at, 0 do not parse" read as clean (2026-12-24: I passed a hook where
    the tree goes, and the dead guard I was checking came back fine)."""
    tree = pathlib.Path(tree)
    if not tree.is_dir():
        return f"{tree} is not a folder: the first argument is the tree, then the files inside it"
    missing = [f for f in files if not (tree / f).is_file()]
    if missing:
        return f"not in that tree: {', '.join(missing)}"
    if not files and not [*tree.glob(".claude/hooks/*.sh"), *tree.glob("scripts/*.sh")]:
        return f"no hooks under {tree}"
    return ""


if __name__ == "__main__":
    why_not = could_not_look(sys.argv[1], sys.argv[2:])
    if why_not:
        print(f"COULD NOT LOOK: {why_not}")
        sys.exit(2)
    total, found = check(sys.argv[1], sys.argv[2:])
    for name, line, why in found:
        print(f"DOES NOT PARSE  {name} line {line}: {why}")
    print(f"{total} embedded programs looked at; {len(found)} do not parse")
    sys.exit(1 if found else 0)
