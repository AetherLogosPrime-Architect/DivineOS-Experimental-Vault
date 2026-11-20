#!/bin/bash
# PreToolUse -- the build door: the three build-flow voices as ONE process.
#
# Replaces reach-check-doorman.sh, verify-before-build-signal.sh and work-item-doorman.sh (three shell starts and
# three Python starts per action, each refusing alone). Logic: src/divineos/core/build_door.py. Draft:
# docs/drafts/fold_three_build_voices_into_one_door_draft_2026-11-20.md and
# docs/drafts/wire_the_build_door_and_retire_the_three_old_hooks_draft_2026-11-20.md.
# Walks walk-ac107ce5697d, walk-e6d7ea81fee7, walk-d066c5d28d0e.
#
# Deliberately almost empty, like the work-item doorman before it: every decision is in Python where a test can reach
# it. One refusal names everything owed. Each voice keeps its own text and its own failure rule, and a voice that
# cannot run says so on stderr (never a quiet pass).
#
# FAIL-SOFT ON INFRASTRUCTURE, FAIL-CLOSED ON ANSWERS, AND LOUD EITHER WAY. If python or the library cannot be found,
# this stands aside and SAYS the three voices did not check this action; when the door RUNS and says hold, the hold
# stands. The shared library load below ends `|| true`, never `|| exit 0`: exit 0 is ALLOW, and a library that would
# not load must cost the footer and the timing record, never the hold (the same repair work-item-doorman.sh got
# 2026-09-23).

INPUT="$(cat 2>/dev/null || true)"
[ -z "$INPUT" ] && exit 0

REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null || echo ".")"
cd "$REPO_ROOT" || exit 0

# shellcheck disable=SC1091
source "$REPO_ROOT/.claude/hooks/_lib.sh" 2>/dev/null || true  # fail-soft: a missing library may cost the footer and the timing record, and must never cost the hold -- the decision is build_door's

PYTHON_BIN=""
command -v find_divineos_python >/dev/null 2>&1 && PYTHON_BIN="$(find_divineos_python 2>/dev/null)"
# THE LIBRARY DECIDES NOTHING, so a library that would not load must not cost the HOLD (the old work-item doorman held
# without it because it called `divineos` straight off PATH). Fall back to a python PROVEN to import the door: a bare
# `python3` on Windows can be the Store stub, which imports nothing, so each candidate is asked rather than trusted.
if [ -z "$PYTHON_BIN" ]; then
    for candidate in python python3; do
        if command -v "$candidate" >/dev/null 2>&1 && "$candidate" -c "import divineos.core.build_door" >/dev/null 2>&1; then
            PYTHON_BIN="$candidate"
            break
        fi
    done
fi
if [ -z "$PYTHON_BIN" ]; then
    echo "[build-door] NOT RUNNING: no python with divineos could be found, so none of the three build voices (reach, verify-before-build, work item) checked this action. Absent, not satisfied." >&2
    exit 0
fi

OUT="$(printf '%s' "$INPUT" | "$PYTHON_BIN" -m divineos.core.build_door)"
RC=$?

if [ "$RC" -eq 2 ]; then
    printf '%s\n' "$OUT" >&2
    # Only if the library loaded: undefined, it would print "command not found" into the refusal.
    command -v hook_say_nothing_ran_for >/dev/null 2>&1 && hook_say_nothing_ran_for "$INPUT"
    exit 2
fi

# Anything else -- a clean pass, or the door itself failing to run -- lets the call through. A non-zero that is not 2
# means the door could not form an opinion, and an opinion it could not form must not become a refusal; the voices
# themselves already said on stderr if one of them could not run.
[ -n "$OUT" ] && printf '%s\n' "$OUT" >&2
exit 0
