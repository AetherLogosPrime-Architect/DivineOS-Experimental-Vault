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

START = re.compile(r"""(?:\bpython[0-9.]*|\$\{?PY(?:THON)?(?:_BIN|_EXE)?\}?["']?)(?:\s+-[A-Za-z])*\s+-c\s+\"""")


HEREDOC = re.compile(r"<<-?[ \t]*(['\"]?)([A-Za-z_]\w*)\1[^\n]*\n(.*?)^[ \t]*\2[ \t]*$", re.S | re.M)
SHELL_VALUE = re.compile(r"\$(?:\{[^}]*\}|[A-Za-z_]\w*|[0-9#?@*])")


def without_heredoc_text(text):
    """A heredoc is words handed to a program, not commands of this hook: blank it, keeping the line numbers."""
    return HEREDOC.sub(lambda m: m[0][:m.start(3) - m.start()] + "\n" * m[3].count("\n") + m[0][m.end(3) - m.start():], text)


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


def programs(text):
    """(line number, program) for each double-quoted `python -c` program, ending where bash ends it: the next bare double quote."""
    text = without_heredoc_text(text)
    for found in START.finditer(text):
        line_start = text.rfind("\n", 0, found.start()) + 1
        if text[line_start:found.start()].lstrip().startswith("#"):
            continue
        body, i = [], found.end()
        while i < len(text):
            if text[i] == "\\" and i + 1 < len(text) and text[i + 1] in '"\\$`\n':
                if text[i + 1] != "\n":
                    body.append(text[i + 1])
                i += 2
                continue
            if text[i] == '"':
                break
            end = shell_value_end(text, i)
            if end:  # bash puts a value here before python sees it: stand a number in its place
                body.append("0")
                i = end
                continue
            body.append(text[i])
            i += 1
        yield text.count("\n", 0, found.start()) + 1, "".join(body)


def broken(path):
    """[(line in the hook, why)] for the programs in one hook that do not parse."""
    return broken_in(pathlib.Path(path).read_text(encoding="utf-8", errors="replace"), str(path))


def broken_in(text, name="hook"):
    out = []
    for line, body in programs(text):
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


if __name__ == "__main__":
    total, found = check(sys.argv[1], sys.argv[2:])
    for name, line, why in found:
        print(f"DOES NOT PARSE  {name} line {line}: {why}")
    print(f"{total} embedded programs looked at; {len(found)} do not parse")
    sys.exit(1 if found else 0)
