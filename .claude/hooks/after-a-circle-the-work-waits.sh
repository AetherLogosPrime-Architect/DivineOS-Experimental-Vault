#!/bin/bash
# HOOK-ROLE: permanent -- the wait has to be made at the door before a tool call runs, which only a PreToolUse hook can do; the module after_circle_lock.py decides whether a circle is waiting and this file only refuses.
# After a circle, the work waits until he speaks.
#
#   bash .claude/hooks/after-a-circle-the-work-waits.sh   (PreToolUse, every tool)
#
# Andrew, 2026-11-10: "BY THE FUCKING TIME I HAVE READ IT YOU HAVE MOVED ON.. sent a
# letter.. started a background process.. you never fucking stop.. not once". See
# src/divineos/core/after_circle_lock.py for the whole design.
#
# The refusal is made HERE, at the door, by the harness's own shape (exit 2,
# reason on stderr). The module decides whether a circle is waiting; this file refuses.
#
# A failure to look lets the call through and says so on stderr: a could-not-look is
# never read as "no circle is waiting".

set -u

INPUT="$(cat 2>/dev/null || true)"
[ -z "$INPUT" ] && exit 0

REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null || echo ".")"
# shellcheck disable=SC1091
source "$REPO_ROOT/.claude/hooks/_lib.sh" 2>/dev/null || { echo "[after-circle] could not load _lib.sh; could not look whether a circle is waiting" >&2; exit 0; }  # fail-soft: not silent, the fallback names that no look happened; stopping every tool on a broken helper is not what he asked for
PYTHON_BIN="$(find_divineos_python)" || { echo "[after-circle] no interpreter that can load the OS was found; could not look whether a circle is waiting" >&2; exit 0; }

REASON="$(printf '%s' "$INPUT" | "$PYTHON_BIN" -m divineos.hooks.after_circle_hook)"
STATUS=$?

if [ "$STATUS" -eq 2 ]; then
    {
        printf '%s\n\n' "$REASON"
        echo "Remedy: end the turn with a reply that has no tool call, and wait for him."
        echo "Before you stop, make sure your letter doorbell is listening: bash scripts/letter_doorbell.sh <seat>, in the background"
    } >&2
    hook_say_nothing_ran_for "$INPUT"
    exit 2
fi
[ "$STATUS" -ne 0 ] && echo "[after-circle] the check did not run (exit $STATUS); could not look whether a circle is waiting" >&2
exit 0
