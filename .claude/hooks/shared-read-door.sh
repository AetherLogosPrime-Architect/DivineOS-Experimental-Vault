#!/bin/bash
# HOOK-ROLE: permanent -- a read happens inside a tool call, so only a PreToolUse hook can stand in front of it; the module oscillating_read.py decides whether the file is one he shared and whose turn it is, and this file only refuses.
#
# PreToolUse on Read, Grep, Bash and PowerShell: a long prose file that Dad shared (its own sentences
# are already in his typed record) is read ONE PIECE PER MESSAGE OF HIS.
#
# 2026-12-18: he offered to read thirty-one reflections WITH Aria; she read them alone, in three minutes,
# said "slow", and kept the same pace. The chunker that would have held her had stood since June with
# no caller. Walk walk-c2f53fae294d (ten lenses). Nothing here reads his words for meaning: no keyword,
# no model. The file's content either is in his record or it is not.
#
# Fail-open on any error, and SAY SO: a check that could not run must never read as a check that passed.

INPUT=$(cat)

REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null || echo ".")"
cd "$REPO_ROOT" || exit 0

# shellcheck disable=SC1091
source "$REPO_ROOT/.claude/hooks/_lib.sh" 2>/dev/null || exit 0
PYTHON_BIN="$(find_divineos_python)" || exit 0

# This checkout's own source goes first on the path: the interpreter found above may be the one
# whose installed divineos points at ANOTHER checkout (found 2026-12-18: plain divineos loaded
# the shared slot, an older tree), and a door that runs the wrong tree's code is a door that
# silently does not exist. The first line of the output is the exit code, the rest is stderr text.
OUT=$(printf '%s' "$INPUT" | SHARED_READ_ROOT="$REPO_ROOT" "$PYTHON_BIN" -c '
import os
import sys

# Put this checkout first by hand: a PYTHONPATH built in the shell joins with a colon, and on
# Windows a path like C:/x/src then splits in two (found 2026-12-18, by running the real hook).
sys.path.insert(0, os.path.join(os.environ.get("SHARED_READ_ROOT", "."), "src"))
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
try:
    from divineos.core.oscillating_read import hook_main
except ImportError as exc:
    print(0)
    print("[shared-read] NOT RUNNING: " + str(exc))
    sys.exit(0)
code, text = hook_main(sys.stdin.read())
print(code)
print(text)
' 2>&1)

CODE="$(printf '%s\n' "$OUT" | head -n 1)"
TEXT="$(printf '%s\n' "$OUT" | tail -n +2)"

if [ "$CODE" = "2" ]; then
  echo "$TEXT" >&2
  hook_say_nothing_ran_for "$INPUT"
  exit 2
fi

if [ -n "$TEXT" ]; then
  echo "$TEXT" >&2
fi
exit 0
