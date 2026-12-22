"""#851: the engagement gate's "only looks" test, BEFORE (main's `_is_read_only_command`) and AFTER (the PR's shared `read_only_shell.is_read_only`, default arguments), on a REAL corpus:
every Bash command this seat ran today (read from the session transcript) plus hand-made edge cases. The PR says the base is 'unchanged'.
usage: python -X utf8 -B pr851_gate_same_before_and_after.py <main tree root> <PR's read_only_shell.py> <transcript.jsonl>"""
import sys, json, pathlib, importlib.util
main = pathlib.Path(sys.argv[1]).resolve(); sys.path.insert(0, str(main / "src")); sys.dont_write_bytecode = True
from divineos.hooks.post_tool_use_checkpoint import _is_read_only_command as before
spec = importlib.util.spec_from_file_location("ros", sys.argv[2]); ros = importlib.util.module_from_spec(spec); spec.loader.exec_module(ros)
after = ros.is_read_only
cmds = []
for line in open(sys.argv[3], encoding="utf-8", errors="replace"):
    try: o = json.loads(line)
    except ValueError: continue
    msg = o.get("message") or {}
    c = msg.get("content") if isinstance(msg, dict) else None
    if isinstance(c, list):
        for b in c:
            if isinstance(b, dict) and b.get("type") == "tool_use" and b.get("name") == "Bash":
                cmd = (b.get("input") or {}).get("command")
                if isinstance(cmd, str): cmds.append(cmd)
edge = ["", "   ", "ls", "ls -la && cat x", "grep a b | sort | uniq", "git status", "git branch -D old", "git branch newname", "git diff --output=/tmp/x", "find . -delete",
        "find . -exec rm {} \\;", "sort -o out in", "sed -n 1,5p f", "sed -i s/a/b/ f", "sed s/a/b/ f", "echo hi > f", "echo hi >> f", "cat <<EOF\nx\nEOF", "cd src && ls", "cd src",
        "true", "[ -f x ]", "test -f x", "git fetch", "date", "gh pr view 1", "ls;rm -rf x", "ls\nrm -rf x", "cat a |& tee b", "echo 'a > b'", "printf '%s' x | tee f", "x=1 ls"]
corpus = cmds + edge
diff = [c for c in corpus if before(c) != after(c)]
n_ro = sum(1 for c in corpus if after(c))
print(f"commands compared: {len(corpus)} ({len(cmds)} real from today, {len(edge)} edge); judged read-only by the gate: {n_ro}; DIFFERENT before vs after: {len(diff)}")
for c in diff[:10]: print("  DIFF:", repr(c[:140]), "before", before(c), "after", after(c))
print("--- shapes the shared base calls read-only that WRITE something (the gate has always done this; the bell now relies on it to decide what to hold):")
for c in ("git branch -D old", "git branch newname", "git diff --output=/tmp/x", "find . -delete", "find . -exec rm {} \\;", "sort -o out in"):
    print(f"  read-only={after(c)!s:5s} {c}")
print("--- the bell's own extras (read_only_shell.BELL_EXTRA_*):")
for c in ("git fetch", "git fetch origin main:main", "git fetch --prune", "date", "date -s '2026-01-01'", "gh pr view 5", "divineos linkage warm"):
    print(f"  bell-passes={ros.is_read_only(c, extra_commands=ros.BELL_EXTRA_COMMANDS, extra_prefixes=ros.BELL_EXTRA_PREFIXES)!s:5s} {c}")
